from copy import deepcopy
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.context import match, PROFILE


def rule_for(*keys):
    return {"profile": PROFILE, "operation": "compare", "use": "method consistency",
            "conditions": {k: {"meaning": "demo/v1/" + k, "relation": "same-label",
                               "requires": []} for k in keys}}


def check(rule, left, right, meanings=None, pin=None, **opts):
    data = encode(rule)
    request = {"operation": "compare", "use": "method consistency", "left": left, "right": right}
    capabilities = {"demo/v1/" + k for k in rule["conditions"]} if meanings is None else meanings
    return match(data, pin or digest(data), encode({**request, **opts}), understood=capabilities)


class Context(unittest.TestCase):
    def setUp(self):
        self.left = {"statistic": "p95", "population": "successes", "load": "peak"}
        self.rule = rule_for(*self.left)
        self.gap = {"status": "unknown", "reason": "unrecorded load"}

    def test_rule_is_independent_of_inputs(self):
        incomplete = {"population": "successes", "statistic": "p95"}
        with self.assertRaisesRegex(DataError, "/left"):
            check(self.rule, incomplete, incomplete)
        with self.assertRaisesRegex(DataError, "/right"):
            check(self.rule, self.left, incomplete)
        with self.assertRaisesRegex(DataError, "substituted"):
            check(rule_for(*incomplete), incomplete, incomplete, pin=digest(encode(self.rule)))
        with self.assertRaisesRegex(DataError, "outside"):
            check(self.rule, self.left, self.left, use="different question")

    def test_minimum_premises(self):
        result = check(self.rule, self.left, self.left)
        self.assertEqual((result["authority"], result["outcome"]), ("conditional", "valid-comparison"))
        other = dict(self.left, load=self.gap)
        self.assertEqual(check(self.rule, self.left, other)["outcome"], "insufficient-evidence")
        other["statistic"] = "mean"
        result = check(self.rule, self.left, other)
        self.assertEqual(result["outcome"], "invalid-comparison")
        self.assertEqual(result["exclusions"], ["statistic"])
        self.assertEqual(result["gaps"], [dict(self.gap, side="right", condition="load")])
        self.rule["conditions"]["statistic"]["requires"] = ["load"]
        for status in ("conflicting", "unknown", "inapplicable"):
            other["load"] = dict(self.gap, status=status)
            result = check(self.rule, self.left, other)
            self.assertEqual(result["outcome"], "insufficient-evidence")
            self.assertEqual(result["differences"], ["statistic"])
            self.assertEqual(result["exclusions"], [])
        other["load"] = "peak"
        self.assertEqual(check(self.rule, self.left, other)["outcome"], "invalid-comparison")

    def test_unknown_meaning(self):
        result = check(self.rule, self.left, dict(self.left, population="attempts"),
                       {"demo/v1/population"})
        self.assertEqual(result["outcome"], "unsupported-interpretation")
        self.assertEqual(len(result["unsupported"]), 2)
        self.rule["conditions"]["load"]["relation"] = "equated"
        self.assertEqual(check(self.rule, self.left, self.left)["outcome"],
                         "unsupported-interpretation")
        with self.assertRaises(UnsupportedOperation):
            check(dict(self.rule, profile="next"), self.left, self.left)

    def test_other_contexts(self):
        for key, value, alternative in (("denominator", "completed", "attempted"),
                                        ("rubric", "anchors-v1", "anchors-v2"),
                                        ("cohort", "novices", "experts")):
            result = check(rule_for(key), {key: value}, {key: alternative})
            self.assertEqual(result["outcome"], "invalid-comparison")
            self.assertEqual(result["differences"], [key])

    def test_invalid_conditions(self):
        for requires in (["load"], ["statistic", "statistic"], ["other"], None):
            rule = deepcopy(self.rule)
            rule["conditions"]["load"]["requires"] = requires
            with self.assertRaises(DataError):
                check(rule, self.left, self.left)
        for value in ("", " ", True, None, 0, {"status": "unknown"}):
            with self.assertRaises(DataError):
                check(self.rule, self.left, dict(self.left, load=value))

class TimingProcedures(unittest.TestCase):
    def setUp(self):
        self.a = dict(start="client-submit", stop="client-first-byte",
                      clock="monotone-a", model="exact-1-ms-per-tick")
        self.b = dict(self.a, start="server-receive", stop="server-last-byte")
        self.rule = rule_for(*self.a)

    def test_identical_results_different_events(self):
        # Synthetic ticks on one time base. The intervals partly overlap.
        events = dict(zip(("client-submit", "server-receive", "client-first-byte",
                           "server-last-byte"), (5, 45, 105, 145), strict=True))
        for p in (self.a, self.b):
            self.assertEqual(events[p["stop"]] - events[p["start"]], 100)
        result = check(self.rule, self.a, self.b)
        self.assertEqual(result["outcome"], "invalid-comparison")
        self.assertCountEqual(result["exclusions"], ["start", "stop"])

    def test_model_cannot_be_inferred_from_tick_count(self):
        for model, expected in (
            (self.a["model"], "valid-comparison"),
            ("exact-2-ms-per-tick", "invalid-comparison"),
            ({"status": "unknown", "reason": "scale lost"}, "insufficient-evidence"),
        ):
            with self.subTest(model=model):
                result = check(self.rule, self.a, dict(self.a, model=model))
                self.assertEqual(result["authority"], "conditional")
                self.assertEqual(result["outcome"], expected)

    def test_unrecognized_event_meanings(self):
        understood = {"demo/v1/clock", "demo/v1/model"}
        result = check(self.rule, self.a, self.a, understood)
        self.assertEqual(result["outcome"], "unsupported-interpretation")
