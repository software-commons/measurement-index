from fractions import Fraction
import unittest

from research.composite_example import evaluate


class Composite(unittest.TestCase):
    def test_reversal(self):
        for weight, expected_a, expected_b in ((Fraction(3, 4), "13", "7"),
                                                (Fraction(1, 4), "7", "13")):
            # A = (8,2), B = (2,8), both ranges 0..10.
            for pair, numerator in (((8, 2), expected_a), ((2, 8), expected_b)):
                result = evaluate(*pair, weight)
                self.assertEqual(result["value"], {"numerator": numerator, "denominator": "20"})
                self.assertEqual(result["authority"], "conditional")
                self.assertEqual(result["evidence_status"], "unverified")
        a, b = evaluate(8, 2), evaluate(2, 8)
        self.assertEqual(a["value"], b["value"])
        self.assertNotEqual(a["definition"], evaluate(8, 2, Fraction(3, 4))["definition"])

    def test_reference_and_limits(self):
        a = evaluate(8, 2, x_high=20)
        self.assertEqual(a["value"], {"numerator": "3", "denominator": "10"})
        self.assertNotEqual(a["inputs"], evaluate(8, 2)["inputs"])
        self.assertEqual(evaluate(20, 10)["value"], {"numerator": "3", "denominator": "2"})
        self.assertEqual(evaluate(8, 2, x_high=0)["status"], "undefined")
        with self.assertRaises(ValueError):
            evaluate(8, 2, x_high=-1)
        with self.assertRaises(ValueError):
            evaluate(8, 2, Fraction(2))
