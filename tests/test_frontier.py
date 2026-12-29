"""One roster with a tie, a trade-off and an unresolved guard."""

import unittest

from research.discrimination_example import band
from research.limits_example import exact
from research.pareto_example import example, row
from tests.test_pareto import check, decisions


class Frontier(unittest.TestCase):
    def test_two_completions_of_one_roster(self):
        doc = example()
        roster = doc["alternatives"]
        roster["e"] = row("e", 5, 8, 7)
        delay = roster["d"]["values"]
        delay["delay"] = band(9, 11)
        old = decisions(doc)
        result = check(doc, old)
        self.assertEqual(result["outcome"], "insufficient-evidence")
        self.assertEqual(result["basis"], "complete-eligible-subset")
        self.assertEqual(result["frontier"], ["a", "b", "e"])
        self.assertEqual(result["omitted"]["d"]["unresolved"], ["delay"])
        pairs = {(p["left"], p["right"]): p["result"] for p in result["pairs"]}
        self.assertEqual(pairs, {("a", "b"): "trade-off", ("a", "c"): "left-dominates",
                                 ("a", "e"): "tie", ("b", "c"): "trade-off",
                                 ("b", "e"): "trade-off", ("c", "e"): "right-dominates"})
        self.assertNotIn("score", result)
        for value in (9, 10, 11):
            delay["delay"] = exact(value)
            self.assertNotIn("frontier", check(doc, old))
            complete = check(doc)
            self.assertEqual(complete["outcome"], "valid-comparison")
            self.assertEqual(complete["frontier"], ["d"] if value <= 10 else ["a", "b", "e"])
            self.assertNotIn("score", complete)
