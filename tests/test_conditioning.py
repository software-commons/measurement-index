"""Bounded counterexamples for conditional model interpretation."""

from fractions import Fraction as Q
from itertools import product
import unittest

from measurement.exact import Arithmetic, Undefined
from measurement.intervals import Endpoint, Interval, relation


def span(a, b):
    return Interval(Endpoint(a, True), Endpoint(b, True))


class Conditioning(unittest.TestCase):
    def test_positive_denominator_envelope(self):
        math = Arithmetic()
        for n in (1, 10, 10**6, 10**20):
            d, e = Q(1, n), Q(1, 2*n)
            lo = math.apply("divide", Q(1), math.apply("add", d, e))
            hi = math.apply("divide", Q(1), math.apply("subtract", d, e))
            self.assertEqual((lo, hi), (Q(2*n, 3), Q(2*n)))
            center = math.apply("divide", Q(1), d)
            self.assertEqual(max(center-lo, hi-center), e/(d*(d-e)))
            self.assertIsNone(relation("gt", span(lo, hi), span(center, center)))
            self.assertTrue(relation("gt", span(lo, hi), span(Q(0), Q(0))))
            self.assertIsNone(relation("gt", span(d-d, d+d), span(Q(0), Q(0))))
            with self.assertRaises(Undefined):
                math.apply("divide", Q(1), d-d)

    def test_aliasing_changes_predictions(self):
        def first(a, b, c):
            return c

        def second(a, b, c):
            return a*b

        for a, b in product((-1, 1), repeat=2):
            self.assertEqual(first(a, b, a*b), second(a, b, a*b))
        left, right = (1, -1, 1), (1, 1, -1)
        self.assertGreater(first(*left), first(*right))
        self.assertLess(second(*left), second(*right))

    def test_prior_and_likelihood_are_separate(self):
        def probability(prior_odds, likelihood_ratio):
            odds = prior_odds * likelihood_ratio
            return Q(odds, 1 + odds)
        self.assertLess(probability(1000, 4)-probability(1000, 2), Q(1, 1000))
        self.assertGreater(probability(1000, 2)-probability(1, 2), Q(3, 10))
        self.assertGreater(probability(1, 2), Q(1, 2))
        self.assertLess(probability(Q(1, 4), 2), Q(1, 2))

    def test_joint_law_not_recovered(self):
        equal = [(0, 0), (1, 1)]
        opposite = [(0, 1), (1, 0)]
        for i in (0, 1):
            self.assertEqual(sorted(x[i] for x in equal), sorted(x[i] for x in opposite))
        self.assertEqual([sum(a > b for a, b in pairs) for pairs in (equal, opposite)], [0, 1])
