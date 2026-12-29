import unittest
from fractions import Fraction

from tests.test_temporal import check, event, example, q
from tests.test_accounting import event as charge, example as ledger, run


class Refinement(unittest.TestCase):
    def test_constant_support(self):
        for cut in (Fraction(i, 3) for i in range(1, 30)):
            first = event("x", 0, cut)
            second = event("y", cut, 10)
            parallel = event("z", 2, 4, "B")
            report = check(example(first, second, parallel, first))
            self.assertEqual(report["known"]["effort"], q(12))
            self.assertEqual(report["known"]["occupied"], q(10))
            # Replace one ten-unit event by disjoint slices with identical weights.
            split = ledger()
            split.update(events={"x": charge("x", cut), "y": charge("y", 10-cut)},
                         groups=[dict(id="full", members=["x", "y"])], target="full",
                         parts=["x1", "y1", "x2", "y2"])
            self.assertEqual(run(split)["total"], q(10))
            split["parts"] = ["x1", "y1"]
            result = run(split)
            self.assertNotIn("total", result)
            self.assertEqual(result["known_subtotal"], q(6))

    def test_rate_needs_mass(self):
        # The same subgroup proportions 0 and 1 can have different pooled values.
        for a in range(1, 5):
            for b in range(1, 5):
                pooled = Fraction(b, a+b)
                self.assertEqual(pooled == Fraction(1, 2), a == b)
