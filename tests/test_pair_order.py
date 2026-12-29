import unittest

from research.matched_example import example, ref
from tests.test_matched import check, support


class Order(unittest.TestCase):
    def test_incomplete_pair_preserves_control_gaps(self):
        for arm in ("comparator", "treatment"):
            doc = example()
            del doc["rows"]["first-" + arm]
            for row in doc["rows"].values():
                if row["pair"] == "first":
                    row["controls"].update(site=None, task=None)
            missing = [["first", "mate"], ["first", "controls", "site"],
                       ["first", "controls", "task"]]
            for block, expected in (("one", "insufficient-evidence"),
                                    ("other", "invalid-comparison")):
                doc["rows"]["second-treatment"]["units"]["block"] = block
                result = check(doc)
                self.assertEqual(result["missing"], missing)
                self.assertEqual(result["outcome"], expected)
                self.assertFalse(result["contrasts"])

    def test_balanced_permutation(self):
        doc = example()
        rows = doc["rows"]
        for first, second in (("first", "second"), ("second", "first")):
            rows[first + "-comparator"]["pair"] = second
        result = check(doc)
        self.assertEqual(result["outcome"], "invalid-comparison")
        self.assertEqual(result["mismatch"], [[k, "controls", "task"] for k in ("first", "second")])
        self.assertFalse(result["contrasts"])

    def test_period_is_protocol_specific(self):
        doc = example()
        for key, row in doc["rows"].items():
            row["units"].update(period="early" if key in ("first-treatment", "second-comparator")
                                else "late", assignment=row["pair"], inference=row["pair"],
                                observation=row["pair"])
        host = support(doc)
        self.assertEqual(check(doc, host)["outcome"], "valid-comparison")
        for role in ("order", "washout", "carryover", "prior-interventions"):
            for state, outcome in (("unresolved", "insufficient-evidence"),
                                   ("excluded", "invalid-comparison")):
                decision = support(doc, **{role: state})
                self.assertEqual(check(doc, decision)["outcome"], outcome)
        doc["design"]["protocol"] = ref("require-same-period")
        doc["controls"]["period"] = ref("period-key")
        for row in doc["rows"].values():
            row["controls"]["period"] = row["units"]["period"]
        self.assertEqual(check(doc, host)["outcome"], "insufficient-evidence")
        self.assertEqual(check(doc)["outcome"], "invalid-comparison")
