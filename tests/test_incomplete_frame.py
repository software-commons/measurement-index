import unittest
from fractions import Fraction
from itertools import product

from research.limits_example import exact, missing, pin
from tests.test_limits import check, decisions


class IncompleteFrame(unittest.TestCase):
    def test_binary_population_completions(self):
        # Four known eligible members. Two responses. Keep the denominator fixed.
        for a, b in product((0, 1), repeat=2):
            rates = {Fraction(a+b+x+y, 4) for x, y in product((0, 1), repeat=2)}
            self.assertEqual(min(rates), Fraction(a+b, 4))
            self.assertEqual(max(rates), Fraction(a+b+2, 4))
            self.assertIn(Fraction(a+b, 2), rates)
            self.assertEqual(len(rates), 3)

    def test_unresolved_membership_and_absence(self):
        row = missing()
        row.update(operation="eq", reference=exact(0))
        row["axes"].update(occurrence="not-attempted", outcome="unknown",
                           acceptance="unknown", eligibility="unresolved")
        for state in ("absent", "disproven", "conflicting", "unknown", "untested"):
            row["axes"]["availability"] = state
            row["reason"] = "Source assessment " + state
            result = check(row)
            self.assertEqual(result["outcome"], "insufficient-evidence")
            self.assertNotIn("value", result)
        row["axes"].update(availability="observed", limit="exact")
        row.update(support=exact(0), receipt=pin("counter"), reason="No attempts counted")
        row["scope"]["quantity"] = pin("attempt-count")
        self.assertNotIn("value", check(row))
        row["axes"]["eligibility"] = "eligible"
        self.assertTrue(check(row)["value"])
        prior = decisions(row)
        row["scope"]["mechanism"] = pin("changed-selection")
        self.assertNotIn("value", check(row, prior))
