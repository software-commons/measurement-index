from itertools import product
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.conformity import assess, binding, PREMISES
from research.conformity_example import example, link
from research.discrimination_example import band
from research.limits_example import exact, q, pin, endpoint


def decisions(doc):
    request = digest(encode(doc))
    nodes = ["node-" + str(i) for i in range(len(doc["network"]))]
    return {binding(request, k): "supported" for k in (*PREMISES, *nodes)}


def check(doc, host=None):
    raw = encode(doc)
    return assess(raw, digest(raw), decisions=decisions(doc) if host is None else host)


class ConformityTests(unittest.TestCase):
    def test_guard(self):
        doc = example()
        for guard, x, inclusive in product(range(4), range(96, 102), (False, True)):
            doc.update(guard=q(guard), estimate=exact(x), inclusive=inclusive)
            result = check(doc)
            self.assertEqual(result["acceptance_limit"], q(100 - guard))
            self.assertEqual(result["outcome"], "valid-comparison")
            self.assertIs(result["rule_met"], x + guard < 100 or
                          (inclusive and x + guard == 100))

    def test_overlap_and_open_endpoint(self):
        doc = example()
        doc["estimate"] = band(97, 99)
        self.assertEqual(check(doc)["reason"], "boundary")
        doc["estimate"] = dict(kind="lower", lower=endpoint(98, True))
        self.assertNotIn("rule_met", check(doc))
        doc["estimate"]["lower"]["included"] = False
        self.assertIs(check(doc)["rule_met"], False)
        doc["estimate"] = dict(kind="upper", upper=endpoint(98, True))
        self.assertIs(check(doc)["rule_met"], True)
        doc["inclusive"] = False
        self.assertEqual(check(doc)["reason"], "boundary")

    def test_uncertainty_independent_of_chain_and_guard(self):
        doc = example()
        doc.update(estimate=exact(0), uncertainty=q(2))
        self.assertEqual(check(doc)["reason"], "uncertainty")
        self.assertNotIn("rule_met", check(doc))
        for key in ("guard", "uncertainty", "ceiling"):
            with self.assertRaises(DataError):
                check(dict(doc, **{key: q(-1)}))

    def test_missing_or_adverse_review(self):
        doc = example()
        for key in decisions(doc):
            host = decisions(doc)
            del host[key]
            self.assertEqual(check(doc, host)["outcome"], "insufficient-evidence")
            for status, expected in (("excluded", "invalid-comparison"),
                                     ("unsupported", "unsupported-interpretation"),
                                     ("conflicting", "insufficient-evidence")):
                host[key] = status
                result = check(doc, host)
                self.assertEqual(result["outcome"], expected)
                self.assertNotIn("rule_met", result)

    def test_cannot_replay_after_drift_update(self):
        doc = example()
        old = decisions(doc)
        doc["network"][1]["drift"] = pin("later")
        self.assertEqual(check(doc, old)["outcome"], "insufficient-evidence")
        with self.assertRaises(DataError):
            assess(encode(doc), digest(encode(example())), decisions=old)

    def test_network_integrity(self):
        for inputs in ([1], [2, 1], [True, 2], [1, 1], [1, 3], [-1, 1, 2], []):
            doc = example()
            doc["network"][-1]["inputs"] = inputs
            with self.assertRaises(DataError):
                check(doc)
        for subject in (pin("first"), pin("elsewhere"), dict(pin("result"), sha256="1"*64)):
            doc = example()
            doc["network"][-1]["subject"] = subject
            with self.assertRaises(DataError):
                check(doc)
        doc = example()
        del doc["network"][1]["uncertainty"]
        with self.assertRaises(DataError):
            check(doc)

    def test_shared_reference_and_depth(self):
        doc = example()
        self.assertTrue(check(doc)["rule_met"])
        for depth in (31, 32, 33):
            doc["network"] = [doc["network"][0]] + [
                link("stage-" + str(i), i) for i in range(depth - 2)
            ] + [link("result", depth - 2)]
            if depth > 32:
                with self.assertRaises(UnsupportedOperation):
                    check(doc)
            else:
                self.assertTrue(check(doc)["rule_met"])

    def test_width(self):
        doc = example()
        for n in (63, 64, 65):
            doc["network"] = [
                dict(kind="reference", subject=pin("base-" + str(i))) for i in range(n - 1)
            ] + [link("result", *range(n - 1))]
            if n > 64:
                with self.assertRaises(UnsupportedOperation):
                    check(doc)
            else:
                self.assertTrue(check(doc)["rule_met"])
