"""Exact counterexamples for descriptive interpretation. No fitted model."""

from collections import Counter
from fractions import Fraction as Q
import unittest

from commons_engine import DataError
from tests.test_sample import doc, quant, run, value


class Distribution(unittest.TestCase):
    def test_tied_tail(self):
        x = (0, 1, 1, 10)
        masses = {k: Q(n, len(x)) for k, n in Counter(x).items()}
        self.assertEqual(masses, {0: Q(1, 4), 1: Q(1, 2), 10: Q(1, 4)})
        self.assertEqual(sum(masses.values()), 1)
        mean = value(doc("mean", x))
        self.assertEqual(mean, 3)
        self.assertEqual(value(doc("median", x)), 1)
        self.assertEqual(sum(w * (k-mean)**2 for k, w in masses.items()), Q(33, 2))
        self.assertEqual(sum(w * (k-mean)**3 for k, w in masses.items()), 75)
        self.assertEqual(value(doc("max", x)) - value(doc("min", x)), 10)
        for estimator, expected in (("inverse-empirical", 1), ("jump-average", 5),
                                    ("linear-end-knots", Q(5, 2))):
            spread = value(quant(x, "3/4", estimator)) - value(quant(x, "1/4", estimator))
            self.assertEqual(spread, expected)
        self.assertEqual(value(doc("mean", x[:-1])), Q(2, 3))

    def test_equal_histograms_hide_order(self):
        rising, alternating = (1, 2, 3, 4), (2, 4, 1, 3)
        self.assertEqual(Counter(rising), Counter(alternating))
        for op in ("min", "max", "mean", "median"):
            self.assertEqual(value(doc(op, rising)), value(doc(op, alternating)))
        for x, trend in ((rising, 5), (alternating, 0)):
            center = value(doc("mean", x))
            self.assertEqual(sum((v-center)**2 for v in x), 5)
            self.assertEqual(sum((i-Q(5, 2))*(v-center) for i, v in enumerate(x, 1)), trend)

    def test_tail_not_identified_by_frame(self):
        self.assertEqual(value(quant([0] * 4, "99/100")), 0)
        # Hypothetical iid draws from a second law with mass 1/50 at 100.
        self.assertGreater(Q(49, 50)**4, Q(9, 10))
        self.assertLess(Q(49, 50), Q(99, 100))
        self.assertEqual(value(quant([0]*49 + [100], "99/100")), 100)

    def test_same_group_reports_different_pools(self):
        for a, b, pooled in [([0]*3, [0, 10, 10], 0), ([0, 0, 10], [10]*3, 10)]:
            reported = [value(quant(g, "1/2")) for g in (a, b)]
            self.assertEqual(sum(reported) / 2, 5)
            self.assertEqual(value(quant(a+b, "1/2")), pooled)
            with self.assertRaises(DataError):
                run(quant(reported, "1/2", grain="group-quantile"))
