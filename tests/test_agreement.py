import unittest
from fractions import Fraction

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.agreement import assess
from measurement.exact import render
from research.agreement_example import SYSTEM, example, q


def run(doc):
    raw = encode(doc)
    return assess(raw, digest(raw), SYSTEM)


def couple(doc, x):
    for i, j in [(0, 1), (1, 0)]:
        doc["covariance"][f"reading-{i}"][f"reading-{j}"]["value"] = render(Fraction(x))


class Agreement(unittest.TestCase):
    def test_nontransitive(self):
        result = run(example())
        self.assertEqual(result["status"], "conditional")
        self.assertEqual(result["evidence_status"], "unverified")
        self.assertEqual([r["meets"] for r in result["pairs"]], [True, False, True])
        self.assertFalse(result["meets"])

    def test_correlation_and_boundary(self):
        doc = example((0, 1))
        for covariance, sign in [(0, -1), (Fraction(1, 2), 0), (Fraction(3, 4), 1)]:
            couple(doc, covariance)
            pair, = run(doc)["pairs"]
            self.assertEqual(pair["boundary"], sign == 0)
            self.assertEqual(pair["meets"], sign < 0)
        couple(doc, -1)
        self.assertEqual(run(doc)["pairs"][0]["variance"], q(4))
        doc["factor"] = render(Fraction(1, 2))
        self.assertFalse(run(doc)["meets"])
        couple(doc, 2)
        with self.assertRaises(DataError):
            run(doc)

    def test_zero_difference_variance(self):
        doc = example((4, 4))
        couple(doc, 1)
        pair, = run(doc)["pairs"]
        self.assertEqual(pair["variance"], q(0))
        self.assertTrue(pair["boundary"])
        self.assertFalse(pair["meets"])

    def test_missing_and_invalid(self):
        doc = example()
        doc["values"]["reading-0"] = dict(missing="no reading")
        result = run(doc)
        self.assertEqual(result["status"], "insufficient")
        self.assertNotIn("meets", result)
        doc["covariance"]["reading-2"]["reading-2"]["value"] = q(-1)
        with self.assertRaises(DataError):
            run(doc)
        for invalid in (example((1,)), dict(example(), factor=q(0)), dict(example(), factor=q(-1))):
            with self.assertRaises(DataError):
                run(invalid)
        with self.assertRaises(UnsupportedOperation):
            run(example(range(65)))
