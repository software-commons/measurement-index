from fractions import Fraction
from itertools import product
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.composite import compare, ROLES
from measurement.exact import render
from research.linear_sensitivity_example import SYSTEM, example, form
from research.composite_example import evaluate
from research.limits_example import pin


def run(doc, decisions=None):
    raw = encode(doc)
    return compare(raw, digest(raw), SYSTEM, decisions={} if decisions is None else decisions)


def warranted(doc):
    return dict.fromkeys(run(doc)["bindings"].values(), "supported")


class Sensitivity(unittest.TestCase):
    def test_normalized_quantity_method_agrees(self):
        doc = example()
        for side in ("left", "right"):
            for row in doc[side]["vector"].values():
                row["value"] = render(Fraction(int(row["value"]["numerator"]), 10))
        result = run(doc, warranted(doc))
        for key, weight in (("primary", Fraction(3, 4)), ("alternative", Fraction(1, 4))):
            for side, coordinates in (("left", (8, 2)), ("right", (2, 8))):
                self.assertEqual(result["values"][key + "/" + side]["value"],
                                 evaluate(*coordinates, weight)["value"])

    def test_reversals_and_ties(self):
        doc = example()
        for a, b in product(range(5), repeat=2):
            for key, n in (("primary", a), ("alternative", b)):
                doc[key] = form(Fraction(n, 4), Fraction(4-n, 4))
            result = run(doc, warranted(doc))
            self.assertEqual(result["outcome"], "valid-comparison")
            for key, n in (("primary", a), ("alternative", b)):
                for side, offset in (("left", n), ("right", 4-n)):
                    expected = render(Fraction(4 + 3*offset, 2))
                    self.assertEqual(result["values"][key + "/" + side]["value"], expected)
                self.assertEqual(result["signs"][key], (n > 2) - (n < 2))
            self.assertEqual(result["reversal"], (a-2)*(b-2) < 0)

    def test_duplicate_atoms(self):
        for other in (pin("a-x"), dict(pin("a-x"), id="alias"),
                      dict(pin("new"), id="a-x", revision=2)):
            doc = example()
            doc["left"]["sources"]["y"].append(other)
            self.assertEqual(run(doc)["outcome"], "insufficient-evidence")
            result = run(doc, warranted(doc))
            self.assertTrue(result["overlaps"])
            self.assertEqual(result["outcome"], "invalid-comparison")
            self.assertNotIn("values", result)
        doc = example()
        doc["left"]["sources"]["y"].append(dict(pin("other"), id="a-x"))
        with self.assertRaisesRegex(DataError, "conflicting"):
            run(doc)

    def test_all_warrants(self):
        doc = example()
        keys = run(doc)["bindings"]
        for role in ROLES:
            for status, outcome in (("conflicting", "insufficient-evidence"),
                                    ("excluded", "invalid-comparison"),
                                    ("unsupported", "unsupported-interpretation")):
                result = run(doc, dict.fromkeys(keys.values(), "supported") | {keys[role]: status})
                self.assertEqual(result["outcome"], outcome)
                self.assertNotIn("reversal", result)
        doc["primary"] = form(1, 0)
        self.assertEqual(run(doc, dict.fromkeys(keys.values(), "supported"))["outcome"],
                         "insufficient-evidence")

    def test_no_drop_even_at_zero(self):
        doc = example()
        doc["primary"] = doc["alternative"] = form(1, 0)
        doc["right"]["vector"]["y"] = dict(missing="not observed")
        result = run(doc, warranted(doc))
        self.assertEqual(result["outcome"], "insufficient-evidence")
        self.assertEqual(len(result["gaps"]), 2)
        self.assertNotIn("values", result)

    def test_limits_and_types(self):
        doc = example()
        doc["alternative"]["total"]["y"]["units"][0] = "other"
        with self.assertRaises(DataError):
            run(doc)
        doc = example()
        doc["left"]["sources"]["y"] = [pin("atom")] * 4094
        with self.assertRaises(UnsupportedOperation):
            run(doc)
        doc = example()
        del doc["right"]["sources"]["x"]
        with self.assertRaises(DataError):
            run(doc)
