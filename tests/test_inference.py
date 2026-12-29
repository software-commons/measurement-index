from fractions import Fraction as Q
from itertools import product
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.inference import assess, DESIGN, ROLES
from research.inference_example import example, pin


def evaluate(doc, states=None):
    raw = encode(doc)
    return assess(raw, digest(raw), decisions={} if states is None else states)


def decisions(doc):
    return dict.fromkeys(evaluate(doc)["bindings"].values(), "supported")


class Inference(unittest.TestCase):
    def test_clustered_variance(self):
        def variance(rows):
            means = [Q(sum(r), len(r)) for r in rows]
            center = sum(means) / len(means)
            return sum((m-center)**2 for m in means) / len(means)
        independent = variance(product((0, 1), repeat=4))
        paired = variance((a, a, b, b) for a, b in product((0, 1), repeat=2))
        self.assertEqual((independent, paired), (Q(1, 16), Q(1, 8)))
        self.assertEqual(4 / (paired / independent), 2)

    def test_selected_comparison(self):
        misses = [(a == 0, b == 0) for a, b in product(range(20), repeat=2)]
        self.assertEqual(sum(a for a, b in misses), 20)
        self.assertEqual(sum(b for a, b in misses), 20)
        self.assertEqual(sum(any(pair) for pair in misses), 39)

    def test_plan_substitution(self):
        doc = example()
        self.assertEqual(evaluate(doc, decisions(doc))["status"], "conditionally-applicable")
        for field, wrong in (("weights", "interview-instead-of-exam"),
                             ("variance", "independent-instead-of-clustered"),
                             ("family", "winner-only"), ("multiplicity", "unadjusted"),
                             ("selection-time", "post-hoc")):
            altered = example()
            altered["used"][field] = pin(wrong)
            result = evaluate(altered, decisions(altered))
            self.assertEqual(result["status"], "incompatible")
            self.assertEqual(result["mismatch"], [field])
            self.assertNotIn("value", result)

    def test_gaps_and_precedence(self):
        for k in DESIGN:
            doc = example()
            doc["used"][k] = dict(missing="not recorded")
            report = evaluate(doc, decisions(doc))
            self.assertEqual(report["status"], "insufficient-evidence")
            self.assertIn("/used/" + k, report["absent"])
        doc = example()
        doc["claims"]["robustness"] = dict(missing="not assessed")
        keys = evaluate(doc)["bindings"]
        states = decisions(doc)
        self.assertNotIn("robustness", keys)
        states[keys["precision"]] = "conflicting"
        states[keys["independence"]] = "excluded"
        self.assertEqual(evaluate(doc, states)["status"], "incompatible")
        states[keys["identification"]] = "unsupported"
        result = evaluate(doc, states)
        self.assertEqual(result["status"], "unsupported-interpretation")
        self.assertEqual(result["gaps"], ["precision", "robustness"])
        self.assertEqual(result["excluded"], ["independence"])

    def test_binding(self):
        doc = example()
        old = decisions(doc)
        doc["analysis"] = pin("other")
        self.assertEqual(evaluate(doc, old)["gaps"], list(ROLES))
        with self.assertRaises(UnsupportedOperation):
            evaluate(dict(doc, profile="future"))
        with self.assertRaises(DataError):
            evaluate(dict(doc, authority="granted"))
        doc["claims"]["precision"] = doc["claims"]["robustness"]
        with self.assertRaisesRegex(DataError, "separate"):
            evaluate(doc)
        doc = example()
        doc["used"]["frame"] = dict(doc["required"]["frame"], sha256="1"*64)
        with self.assertRaisesRegex(DataError, "conflicting"):
            evaluate(doc)
