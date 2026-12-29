from fractions import Fraction
from itertools import product
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.exact import parse_rational, render
from measurement.levels import compare, PROFILE


def q(value):
    return render(Fraction(value))


def example(x=2, a=1, y=3, b=1, **changes):
    doc = dict(profile=PROFILE, kind="power", unit="dB", policy="same-reference",
               basis=dict(id="example/power/watt", revision=1, sha256="d"*64),
               inputs=dict(left=q(x), leftReference=q(a), right=q(y), rightReference=q(b)))
    return dict(doc, **changes)


def check(doc, understood=None, pin=None):
    raw = encode(doc)
    if understood is None:
        understood = {(doc["kind"], digest(encode(doc["basis"])))}
    return compare(raw, pin or digest(raw), understood=understood)


class Levels(unittest.TestCase):
    def test_symbolic_level(self):
        for kind, unit, base, coefficient in (
                ("power", "dB", "10", 10), ("power", "Np", "e", "1/2"),
                ("field", "dB", "10", 20), ("field", "Np", "e", 1)):
            doc = example(1, 10, 10, 10, kind=kind, unit=unit)
            doc["basis"]["id"] = "example/" + kind
            r = check(doc)
            self.assertEqual((r["left"], r["right"]), (q("1/10"), q(1)))
            self.assertEqual((r["base"], r["coefficient"]), (base, q(coefficient)))
            self.assertEqual(r["numerical_level"], "unsupported-computation")
            self.assertEqual((r["authority"], r["order"]), ("conditional", -1))

    def test_rebase(self):
        # 2/1 > 3/10 but 2/1 < 3/1.
        self.assertEqual(check(example(2, 1, 3, 10))["reason"], "different-references")
        for x, a, y, b in product((1, 2, 3, 10), repeat=4):
            r = check(example(x, a, y, b, policy="rebase-right-to-left"))
            self.assertEqual(r["outcome"], "valid-comparison")
            self.assertEqual(r["order"], (x > y) - (x < y))
            self.assertEqual(parse_rational(r["aligned_right"]), Fraction(y, a))
            self.assertEqual(parse_rational(r["factor"]), Fraction(b, a))

    def test_gaps_and_domain(self):
        for key in example()["inputs"]:
            doc = example()
            doc["inputs"][key] = dict(status="unknown", reason="no record")
            r = check(doc)
            self.assertEqual(r["outcome"], "insufficient-evidence")
            self.assertEqual(r["gaps"][0]["path"], "/inputs/" + key)
            self.assertNotIn("order", r)
            for v in (0, -1):
                doc["inputs"][key] = q(v)
                self.assertEqual(check(doc)["invalid"], [key])
        doc = example(a=1, b=2)
        doc["inputs"]["left"] = dict(status="failed", reason="failure")
        self.assertEqual(check(doc)["outcome"], "invalid-comparison")
        self.assertEqual(len(check(doc)["gaps"]), 1)

    def test_capability_and_integrity(self):
        for field, value in (("kind", "sound"), ("unit", "other"), ("policy", "infer")):
            self.assertEqual(check(example(**{field: value}))["outcome"],
                             "unsupported-interpretation")
        self.assertEqual(check(example(), set())["outcome"], "unsupported-interpretation")
        doc = example()
        with self.assertRaises(DataError):
            check(doc, pin="0"*64)
        del doc["inputs"]["rightReference"]
        with self.assertRaises(DataError):
            check(doc)
        with self.assertRaises(UnsupportedOperation):
            check(example(profile="future"))
        with self.assertRaises(UnsupportedOperation):
            check(example(2**4095, Fraction(1, 2), 1, Fraction(1, 2)))
