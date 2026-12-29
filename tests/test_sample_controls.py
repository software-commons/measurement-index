from copy import deepcopy
import unittest

from research.sample_controls import grade, report


class SampleControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = report()

    def test_replay(self):
        self.assertEqual((self.result["tested"], self.result["failed"]), (60, 0))
        self.assertTrue(all(row["explanation"] for row in self.result["controls"].values()))

    def test_wrong_answers_and_unsafe_fallbacks(self):
        for key, changes in [
            ("c01", dict(listed=True)), ("s01", dict(evidence_status="verified")),
            ("w03", dict(gaps={})), ("w06", dict(value=None)),
            ("w08", dict(weight_kind="relative")), ("w12", dict(diagnostic="/scale: unrelated")),
            ("q01", dict(value=1)), ("q01", dict(probability={})),
            ("q07", dict(contributors=["c", "c"])), ("m06", dict(ranks=[2, 2])),
            ("q03", dict(upper_weight=dict(numerator="1", denominator="4"))),
            ("q15", dict(status="invalid")), ("q12", dict(status="conditional")),
        ]:
            row = deepcopy(self.result["controls"][key])
            row["actual"].update(changes)
            self.assertFalse(grade(row["request"], row["expected"], row["actual"]), key)
