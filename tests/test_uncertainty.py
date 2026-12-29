import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode

from measurement.uncertainty import assess
from research.uncertainty_example import example
from tests.test_covariance import REF, SYSTEM, case, q


class Budget(unittest.TestCase):
    def setUp(self):
        self.model = case([[4, 3], [3, 6]], [[1, -1]])
        self.doc = example(self.model)
        self.doc["standard"] = q(2)
        self.doc["expansion"] = dict(factor=q("3/2"), expanded=q(3), basis=REF)
        self.doc["coverage"] = dict(low=q(-2), high=q(5), probability=q("9/10"), basis=REF)
        self.keys = self.check({})["bindings"]
        self.host = dict.fromkeys(self.keys.values(), "supported")

    def check(self, decisions=None):
        raw = encode(self.doc)
        return assess(raw, digest(raw), encode(self.model), SYSTEM,
                      decisions=self.host if decisions is None else decisions)

    def test_distinct_roles_and_request_binding(self):
        self.assertEqual(len(set(self.keys.values())), 21)
        self.assertEqual(self.check()["outcome"], "conditionally-applicable")
        for field in ("coverage", "expansion"):
            self.doc[field] = None
            report = self.check()
            self.assertEqual(report["outcome"], "insufficient-evidence")
            self.assertFalse(report[field + "_supplied"])
            self.assertTrue(set(self.host).isdisjoint(report["bindings"].values()))
        self.doc["inputs"]["x0"]["estimate"] = q(3)
        self.assertTrue(set(self.host).isdisjoint(self.check()["bindings"].values()))

    def test_each_premise(self):
        for key in self.keys.values():
            for state, outcome in [("conflicting", "insufficient-evidence"),
                                   ("unresolved", "insufficient-evidence"),
                                   ("unsupported", "unsupported-interpretation"),
                                   ("excluded", "excluded")]:
                self.assertEqual(self.check(self.host | {key: state})["outcome"], outcome)
        self.doc["inputs"]["x0"]["correction"] = None
        keys = self.check()["bindings"]
        result = self.check(dict.fromkeys(keys.values(), "supported"))
        self.assertEqual(result["dispositions"]["/inputs/x0/correction"], "unresolved")
        self.assertEqual(result["outcome"], "insufficient-evidence")

    def test_malformed(self):
        for area, field, bad in [
                (self.doc, "unit", "s"), (self.doc, "standard", q(-2)),
                (self.doc, "standard", q(1)), (self.doc, "model", "0"*64),
                (self.doc, "conditions", REF | {"sha256": "0"*64}),
                (self.doc["inputs"]["x0"], "unit", "m"),
                (self.doc["expansion"], "factor", q(1)),
                (self.doc["expansion"], "expanded", q(4)),
                (self.doc["coverage"], "probability", q(2)),
                (self.doc["coverage"], "low", q(6))]:
            old = area[field]
            area[field] = bad
            with self.assertRaises(DataError, msg=field):
                self.check()
            area[field] = old
        self.doc["profile"] += "-future"
        with self.assertRaises(UnsupportedOperation):
            self.check()

    def test_partial_and_unavailable(self):
        self.doc.update(standard=None, expansion=None)
        self.assertFalse(self.check()["variance_checked"])
        self.doc["standard"] = q(2)
        cov = self.model["covariance"]
        cov["x0"]["x1"] = cov["x1"]["x0"] = {"missing": "unknown"}
        with self.assertRaises(DataError):
            self.check()
        self.doc["model"] = digest(encode(self.model))
        result = self.check(dict.fromkeys(self.check()["bindings"].values(), "supported"))
        self.assertEqual(result["outcome"], "insufficient-evidence")
        self.assertEqual(len(result["gaps"]), 2)
        self.assertFalse(result["variance_checked"])
