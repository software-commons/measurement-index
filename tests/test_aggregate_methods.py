"""Reader-level falsification of four local finite models."""

from fractions import Fraction
from itertools import product
import unittest

from commons_engine import DataError
from tests.test_accounting import example, run as reconcile
from tests.test_pooling import replay
from tests.test_sample import doc, q, run, value


class AggregateMethods(unittest.TestCase):
    def test_fixed_weight_affine_and_mass(self):
        readings = [Fraction(-5, 3), Fraction(7, 8), Fraction(2)]
        for raw in product((0, Fraction(1, 3), 2), repeat=3):
            if not sum(raw):
                continue
            target = sum(x*w for x, w in zip(readings, raw)) / sum(raw)
            for slope, shift, factor in [(1, 0, 1), (Fraction(2, 7), -4, Fraction(3, 2))]:
                mapped = [slope*x + shift for x in readings]
                weights = {str(i): q(w*factor) for i, w in enumerate(raw)}
                request = doc("weighted-mean", mapped, scale="interval", weights=weights)
                request["eligible"].reverse()
                actual = run(request)
                self.assertEqual(actual["denominator"], q(sum(raw)*factor))
                self.assertEqual(actual["value"], q(slope*target + shift))
        self.assertEqual(value(doc("weighted-mean", [0, 6], weights={"0": q(2), "1": q(1)})), 2)
        self.assertEqual(value(doc("mean", [0, 6])), 3)

    def test_overlapping_strata_cannot_recover_individual_target(self):
        people = doc("mean", [0, 6, 0])
        groups = doc("weighted-mean", [3, 3], grain="group-mean", weight_kind="group-size",
                     weights={"0": q(2), "1": q(2)})
        self.assertEqual(value(people), 2)
        self.assertEqual(value(groups), 3)
        for middle in ("0", "1"):
            with self.assertRaises(DataError):
                replay(people, groups, {"0": "0", "1": middle, "2": "1"})

    def test_equal_totals_do_not_prove_a_valid_allocation(self):
        frame = example()
        frame["events"]["b"]["amount"] = q(0)
        frame["events"]["a"]["amount"] = q(12)
        shares = frame["events"]["a"]["shares"]
        shares["a1"]["fraction"] = q("1/3")
        shares["a2"]["fraction"] = q("2/3")
        self.assertEqual(reconcile(frame)["total"], q(12))
        for part in frame["events"]["b"]["shares"].values():
            part["fraction"] = q(1)
        with self.assertRaisesRegex(DataError, "unbalanced allocation"):
            reconcile(frame)

    def test_extrema_preserve_identity_under_strict_recoding(self):
        for data in product((-1, 0, 2), repeat=3):
            for op, choose in (("min", min), ("max", max)):
                expected = str(data.index(choose(data)))
                for values in (data, [x**3 + 2 for x in data]):
                    request = doc(op, values, scale="ordinal-code")
                    request["eligible"].reverse()
                    self.assertEqual(run(request)["contributor"], expected)
        for op, data in (("min", (2, 1)), ("max", (1, 2))):
            self.assertEqual(run(doc(op, data))["contributor"], "1")
            self.assertEqual(run(doc(op, (0, 0)))["contributor"], "0")
