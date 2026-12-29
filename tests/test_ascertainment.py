import unittest

from commons_engine import digest, encode
from measurement.grid import support
from research.grid_example import example as grid
from research.limits_example import endpoint, exact, example, missing, pin
from tests.test_limits import check, decisions


class Ascertainment(unittest.TestCase):
    def test_last_negative_inspection(self):
        # No event through inspection L. The host warrants T > L.
        for stage, threshold in (("floor-endpoints", 0), ("floor-duration", 10)):
            raw = encode(dict(grid(), stage=stage))
            report = support(raw, digest(raw))
            doc = example()
            doc.update(reason="Persistent event ruled out through last inspection",
                       receipt=pin(report["request"]))
            lower = report["support"]["lower"]
            self.assertEqual(lower["value"], exact(threshold)["value"])
            doc["support"] = dict(kind="lower", lower=endpoint(threshold, False))
            doc["reference"] = exact(threshold)
            self.assertIs(check(doc)["value"], False)
            doc["reference"] = exact(10)
            if threshold == 0:
                self.assertNotIn("value", check(doc))
            else:
                self.assertIs(check(doc)["value"], False)
            doc["reference"] = exact(20)
            self.assertNotIn("value", check(doc))

    def test_lost_trace_is_not_an_exclusion(self):
        lost = missing()
        lost["reason"] = "Recorder interrupted before endpoint confirmation"
        self.assertEqual(check(lost)["outcome"], "insufficient-evidence")
        rule = decisions(lost)
        lost["axes"]["eligibility"] = "excluded"
        lost["reason"] = "Predeclared out-of-frame subject"
        lost["scope"]["eligibility_rule"] = pin("out-of-frame")
        self.assertEqual(check(lost)["outcome"], "invalid-comparison")
        self.assertNotIn("value", check(lost, rule))
        blocked = missing()
        blocked["axes"].update(occurrence="blocked", outcome="inapplicable",
                               acceptance="inapplicable", availability="unobserved")
        blocked["reason"] = "Prerequisite failed"
        self.assertEqual(check(blocked)["outcome"], "insufficient-evidence")
