from itertools import product
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.orientation import describe
from research.limits_example import exact, endpoint, pin
from research.orientation_example import example


def check(doc, understood=None):
    raw = encode(doc)
    key = digest(raw)
    return describe(raw, key, understood={key} if understood is None else understood)


def band(lo, hi, left=True, right=True):
    return dict(kind="interval", lower=endpoint(lo, left), upper=endpoint(hi, right))


class Orientation(unittest.TestCase):
    def test_reflected_axis_with_shift_and_swapped_inclusions(self):
        for x, left, right in product(range(1, 10), (False, True), (False, True)):
            a = dict(example(), support=exact(x), band=band(3, 7, left, right))
            # y = 13 - 2x reverses the coordinate. Transform the anchor and both edges.
            b = dict(example(), support=exact(13-2*x), shape="decreasing", anchor=exact(3),
                     band=band(-1, 7, right, left))
            b["scope"].update(interpretation=pin("reflected"), region=pin("changed-band"))
            r, s = check(a), check(b)
            self.assertEqual((s["sign"], s["inside"]), (r["sign"], r["inside"]))
            self.assertEqual(r["inside"], 3 < x < 7 or x == 3 and left or x == 7 and right)
            self.assertEqual(r["sign"], (x > 5) - (x < 5))
            self.assertEqual(check(b, {r["request"]})["outcome"], "unsupported-interpretation")
        self.assertNotEqual(check(dict(example(), support=exact(3)))["inside"],
                            check(dict(example(), support=exact(7)))["inside"])

    def test_peak_and_trough(self):
        for shape, sign in (("peak", -1), ("trough", 1)):
            for x in (1, 4, 5, 6, 9):
                r = check(dict(example(), shape=shape, support=exact(x)))
                self.assertEqual(r["sign"], 0 if x == 5 else sign)
                self.assertEqual(r["preference"], "not-assessed")
                self.assertNotIn("winner", r)
            r = check(dict(example(), shape=shape, support=band(4, 6)))
            self.assertIsNone(r["sign"])
            self.assertTrue(r["inside"])
            self.assertEqual([v["sign"] for v in r["possible"]], [sign, 0, sign])

    def test_independent_uncertainties(self):
        for lo, hi in ((2, 4), (6, 8)):
            r = check(dict(example(), support=band(lo, hi)))
            self.assertIsNone(r["inside"])
            self.assertIn(r["sign"], (-1, 1))
            self.assertEqual(r["outcome"], "partial")
        r = check(dict(example(), support=band(3, 5, True, False)))
        self.assertEqual((r["inside"], r["sign"]), (True, -1))
        r = check(dict(example(), support=dict(kind="lower", lower=endpoint(7, True))))
        self.assertEqual((r["inside"], r["sign"]), (False, 1))
        self.assertEqual(r["outcome"], "determinate")

    def test_no_preference_or_guessed_semantics(self):
        for doc in (dict(example(), shape="better"), example()):
            self.assertEqual(check(doc, set())["outcome"], "unsupported-interpretation")
        self.assertEqual(check(dict(example(), shape="better"))["outcome"],
                         "unsupported-interpretation")
        for doc in (dict(example(), preference="maximize"), dict(example(), anchor=band(1, 2)),
                    dict(example(), band=band(7, 3))):
            with self.assertRaises(DataError):
                check(doc)
        with self.assertRaises(UnsupportedOperation):
            check(dict(example(), profile="other"))
        with self.assertRaises(DataError):
            describe(encode(example()), "0"*64, understood=set())
