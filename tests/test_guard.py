import unittest

from commons_engine import DataError, UnsupportedOperation
from research.conformity_example import example
from research.limits_example import exact, q
from tests.test_conformity import check, decisions


class RiskDirection(unittest.TestCase):
    def test_changed_rule_changes_error_allocation(self):
        doc = example()
        original = decisions(doc)
        doc["estimate"] = exact(99)
        for truth in (99, 101):
            outcomes = []
            for width in (0, 2):
                doc["guard"] = q(width)
                self.assertNotIn("rule_met", check(doc, original))
                accepted = check(doc)["rule_met"]
                outcomes.append("correct" if accepted == (truth <= 100)
                                else "false-accept" if accepted else "false-reject")
            self.assertEqual(outcomes, ["correct", "false-reject"] if truth == 99
                             else ["false-accept", "correct"])

    def test_guard_change_alone_breaks_warrants(self):
        doc = example()
        host = decisions(doc)
        doc["guard"] = q(0)
        self.assertEqual(check(doc, host)["outcome"], "insufficient-evidence")

    def test_opposite_direction(self):
        doc = example()
        doc["guard"] = q(-2)
        with self.assertRaisesRegex(DataError, "negative"):
            check(doc)
        doc["profile"] = "example/guarded-rejection/1"
        with self.assertRaises(UnsupportedOperation):
            check(doc)
