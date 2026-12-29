from fractions import Fraction
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.exact import render
from measurement.replication import assess, binding, COMMON, MODES
from research.limits_example import pin, q
from research.replication_example import example
from research.sampling_example import weight


def approvals(doc):
    request = digest(encode(doc))
    return {binding(request, k): "supported" for k in (*COMMON, *MODES[doc["mode"]][2])}


def check(doc, host=None):
    raw = encode(doc)
    return assess(raw, digest(raw), decisions=approvals(doc) if host is None else host)


class RepeatDesign(unittest.TestCase):
    def test_no_automatic_agreement(self):
        for mode in MODES:
            doc = example(mode)
            result = check(doc)
            self.assertEqual(result["outcome"], "valid-comparison")
            self.assertEqual(result["agreement"], "not-assessed")
            self.assertEqual(check(doc, {})["outcome"], "insufficient-evidence")
            for k in approvals(doc):
                host = approvals(doc)
                del host[k]
                self.assertEqual(check(doc, host)["outcome"], "insufficient-evidence")
                for state, expected in (("conflicting", "insufficient-evidence"),
                                        ("excluded", "invalid-comparison"),
                                        ("unsupported", "unsupported-interpretation")):
                    host[k] = state
                    self.assertEqual(check(doc, host)["outcome"], expected)

    def test_replay_requires_every_analytical_factor(self):
        for k in ("inputs", "steps", "method", "code", "analysis_conditions"):
            doc = example("computational-replay")
            doc["right"][k] = pin("other")
            self.assertEqual(check(doc)["mismatch"], [k])
            self.assertEqual(check(doc)["outcome"], "invalid-comparison")
            self.assertEqual(check(doc, {})["outcome"], "insufficient-evidence")
            doc["right"][k] = None
            self.assertEqual(check(doc)["missing"], [k])
        doc = example("computational-replay")
        doc["right"]["events"] = list(reversed(doc["left"]["events"]))
        self.assertEqual(check(doc)["mismatch"], ["events"])

    def test_only_independent_design_needs_own_study(self):
        doc = example()
        for k in ("execution", "study", "inputs"):
            old = doc["right"][k]
            for copy in (doc["left"][k], dict(doc["left"][k], id="alias"),
                         dict(old, id=k, revision=2)):
                doc["right"][k] = copy
                self.assertEqual(check(doc)["outcome"], "invalid-comparison")
                self.assertIn(k, check(doc)["mismatch"])
            doc["right"][k] = old
        doc["right"]["study"] = None
        self.assertEqual(check(doc)["outcome"], "insufficient-evidence")
        doc["mode"] = "repeatability"
        self.assertEqual(check(doc)["outcome"], "valid-comparison")

    def test_shared_events_across_new_runs(self):
        for mode in ("independent-replication", "measurement-reproducibility", "repeatability"):
            for event in (pin("first"), dict(pin("first"), id="other"),
                          dict(pin("new"), id="first", revision=2)):
                doc = example(mode)
                doc["right"]["events"].append(event)
                result = check(doc)
                self.assertEqual(result["mismatch"], ["events"])
                self.assertEqual(result["outcome"], "invalid-comparison")
                self.assertTrue(result["shared_ids"] or result["shared_digests"])

    def test_apparatus_change_alone_is_insufficient(self):
        doc = example("repeatability")
        doc["right"]["system"] = pin("other-system")
        self.assertEqual(check(doc)["mismatch"], ["system"])
        doc["mode"] = "measurement-reproducibility"
        self.assertEqual(check(doc)["mismatch"], ["location", "operators"])
        doc["right"].update(location=pin("other-site"), operators=pin("other-team"))
        self.assertEqual(check(doc)["outcome"], "valid-comparison")
        doc["right"]["procedure"] = pin("new-procedure")
        self.assertEqual(check(doc)["outcome"], "valid-comparison")

    def test_binding_and_errors(self):
        doc = example()
        host = approvals(doc)
        doc["scope"]["criterion"] = pin("new-criterion")
        self.assertEqual(check(doc, host)["outcome"], "insufficient-evidence")
        with self.assertRaises(DataError):
            assess(encode(doc), digest(encode(example())), decisions=host)
        with self.assertRaises(UnsupportedOperation):
            check(dict(doc, mode="agreement"), {})
        doc["right"]["events"].append(pin("third"))
        with self.assertRaises(DataError):
            check(doc)
        doc["right"]["events"] = [dict(pin("third"), id="first")]
        with self.assertRaises(DataError):
            check(doc)

    def test_event_limit(self):
        for size in (4095, 4096, 4097):
            doc = example()
            doc["left"]["events"] = [pin(str(i)) for i in range(size)]
            if size > 4096:
                with self.assertRaises(UnsupportedOperation):
                    check(doc)
            else:
                self.assertEqual(check(doc)["outcome"], "valid-comparison")


class TwoStage(unittest.TestCase):
    def test_conditional_selection_and_adjustments(self):
        a, b = render(Fraction(1, 5)), render(Fraction(1, 10))
        self.assertEqual(weight(a, b, q(1), q(1))["value"], q(50))
        self.assertEqual(weight(a, b, render(Fraction(6, 5)), render(Fraction(5, 4)))["value"],
                         q(75))
        result = weight(a, b, dict(status="unknown", reason="not established"), q(1))
        self.assertEqual(result["status"], "unknown")
        self.assertNotIn("value", result)
        for i in range(4):
            for n in ((0, -1, 2) if i < 2 else (0, -1)):
                args = [q(1)] * 4
                args[i] = q(n)
                with self.assertRaises(DataError):
                    weight(*args)
