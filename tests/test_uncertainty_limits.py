"""Exact finite populations. Each tuple entry has equal probability."""

import unittest
from fractions import Fraction

from tests.test_covariance import case, run, value


def moments(xs):
    mean = Fraction(sum(xs), len(xs))
    return mean, sum((x - mean)**2 for x in xs) / len(xs)


class Limits(unittest.TestCase):
    def test_shared_time_error(self):
        # Both input clocks carry the same deviation, with variance 4 s².
        # Compare to two independent clocks with identical marginals.
        for cross, expected in [(4, (0, 16)), (0, (8, 8)), (-4, (16, 0))]:
            report = run(case([[4, cross], [cross, 4]], [[1, -1], [1, 1]]))
            self.assertEqual((value(report), value(report, 1, 1)), expected)

    def test_stationary_point(self):
        # A square law and a horizontal tangent at zero. Even the first
        # two input moments together cannot determine the output variance.
        for xs, expected in [((-1, 0, 0, 1), Fraction(1, 4)),
                             ((-2, 2) + (0,)*14, Fraction(7, 4))]:
            mu, variance = moments(xs)
            self.assertEqual((mu, variance), (0, Fraction(1, 2)))
            self.assertEqual(value(run(case([[variance]], [[2*mu]]))), 0)
            self.assertEqual(moments([x*x for x in xs]), (variance, expected))

    def test_factor_does_not_determine_coverage(self):
        for xs, count in [((-1, 1)*9, 18), ((-3, 3) + (0,)*16, 16)]:
            self.assertEqual(moments(xs), (0, 1))
            self.assertEqual(sum(abs(x) <= 2 for x in xs), count)

    def test_stable_displacement(self):
        reference = 10
        mean, variance = moments((12,)*8)
        self.assertEqual(variance, 0)
        self.assertEqual(mean - reference, 2)
