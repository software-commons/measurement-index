import unittest
from commons_engine import DataError
from fractions import Fraction
from itertools import product

from research.discrimination_example import band, example
from research.limits_example import q
from tests.test_discrimination import check, decisions


class RareFailures(unittest.TestCase):
    def test_detection_chance(self):
        # Exactly one of 100 equiprobable states fails in each independent trial.
        pairs = list(product(range(100), repeat=2))
        self.assertEqual(sum(0 in pair for pair in pairs), 199)
        self.assertEqual(sum(a == 0 for a, _ in pairs), 100)
        p = Fraction(99, 100)
        self.assertEqual(1 - p**2, Fraction(199, 10000))
        self.assertLess(1 - p**10, Fraction(1, 10))
        self.assertGreater(1 - p**300, Fraction(19, 20))

    def test_narrow_interval_cannot_supply_missing_power_evidence(self):
        for mean, share in ((99, "ceiling_share"), (1, "floor_share")):
            doc = example()
            for side in ("left", "right"):
                doc[side].update(mean=q(mean), **{share: dict(numerator="99", denominator="100")})
            doc["analysis"]["interval"] = band(-1, 1)
            with self.assertRaisesRegex(DataError, "interior mass"):
                check(doc)
            opposite = "floor_share" if mean == 99 else "ceiling_share"
            for side in ("left", "right"):
                doc[side][opposite] = dict(numerator="1", denominator="100")
            for status, expected in (("unresolved", "inconclusive"),
                                     ("excluded", "insufficient-sensitivity")):
                r = check(doc, decisions(doc, precision=status))
                self.assertTrue(r["observed_tie"])
                self.assertEqual(r["inference"], expected)
                self.assertNotIn("criterion", r)
