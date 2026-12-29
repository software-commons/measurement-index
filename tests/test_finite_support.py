"""Development cross-checks for the finite calculation models."""

from fractions import Fraction as Q
from itertools import combinations, product
import unittest

from commons_engine import DataError
from research.exposure_example import service, event, span, subject, q
from research.reference_inputs import enrollment, readings
from research.reference_replay import execute


class FiniteSupport(unittest.TestCase):
    def test_closed_membership_grid(self):
        frame = "abc"
        subsets = [list(t) for size in range(4) for t in combinations(frame, size)]
        for eligible in subsets:
            doc = enrollment(frame, eligible)
            doc["observations"] = {k + suffix: dict(opportunity=k, repeat="one", event=k)
                                   for k in eligible for suffix in ("1", "2")}
            result = execute("c", doc)
            self.assertEqual(result["value"], q(len(eligible)))
            self.assertEqual(result["population"]["rows"], 2*len(eligible))
            for qualified in subsets:
                doc = enrollment(frame, eligible, qualified)
                if not set(qualified) <= set(eligible):
                    with self.assertRaisesRegex(DataError, "numerator outside denominator"):
                        execute("p", doc)
                    continue
                result = execute("p", doc)
                self.assertEqual(result["included_counts"], [len(qualified), len(eligible)])
                if eligible:
                    self.assertEqual(result["value"], q(len(qualified), len(eligible)))
                else:
                    self.assertEqual(result["status"], "undefined")
                    self.assertNotIn("value", result)

    def test_tagged_denominator(self):
        t = Q(3, 2)
        data = dict(service(), subjects={"A": subject((0, 2)), "B": subject((1, 3))},
                    events=[event("e1", "A", t), event("e2", "B", t)], exposure=q(4))
        result = execute("e", data)
        self.assertEqual(result["supported_count"], 2)
        self.assertEqual(result["value"], q(1, 2))
        with self.assertRaisesRegex(DataError, "inconsistent exposure"):
            execute("e", dict(data, exposure=q(3)))
        data["events"][0]["time"] = q(2)
        with self.assertRaisesRegex(DataError, "outside subject support"):
            execute("e", data)

    def test_cell_union_across_origins(self):
        # Rational subdivisions, nested cells, touching cells and repeated intervals.
        intervals = [(0, 3), (1, 2), (2, 4), (3, 4)]
        for triple in product(intervals, repeat=3):
            width = sum(any(a <= k < b for a, b in triple) for k in range(4))
            for origin in (0, -2):
                ticks = [origin + Q(i, 3) for i in range(5)]
                support = subject(*[(ticks[a], ticks[b]) for a, b in triple])
                data = dict(service(), window=span(ticks[0], ticks[-1]), subjects={"A": support},
                            events=[], exposure=None)
                self.assertEqual(execute("e", data)["known_exposure"], q(width, 3))

    def test_affine_mean(self):
        for values in product((-2, 0, 1, 7), repeat=3):
            for scale, shift in ((Q(1, 3), -2), (2, 5)):
                data = readings([scale*x + shift for x in values])
                data["request"]["scale"] = "interval"
                expected = scale*Q(sum(values), 3) + shift
                self.assertEqual(execute("m", data)["value"], q(expected))
