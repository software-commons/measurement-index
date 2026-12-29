import unittest

from commons_engine import DataError, UnsupportedOperation, encode, parse
from measurement.design import assess
from research.design_checks import exercise, fixture, pin, FAIL, UNKNOWN
from research.reference_conditions import rules
from research.reference_inventory import ROOT


class StrictDesign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rule = rules()["empirical-quantile"]
        cls.source = parse((ROOT / "registry/candidates/reference/empirical-quantile.json").read_bytes())

    def setUp(self):
        self.body = dict(allocation="example", definition=encode(self.source).decode(),
                         design=self.rule, kind="reference", prior={"design": "a" * 64},
                         selector="ref/empirical-quantile", sha256=pin(self.source), state="synthetic")
        self.row = fixture(self.body)
        self.known = {axis["meaning"] for axis in self.rule["rule"]["conditions"].values()}

    def run_pair(self, body=None, row=None, known=None):
        return assess(encode(body or self.body), encode(row or self.row), expected_body=pin(self.body),
                      expected_assessment=pin(self.row), understood=self.known if known is None else known,
                      resolve=lambda key, rev: encode(key))

    def test_challenges(self):
        self.assertEqual(len(exercise(self.body)), 46)
        self.row["admission"]["alignment"] = "violation"
        self.assertEqual(self.run_pair()["outcome"], FAIL)
        self.assertEqual(self.run_pair(known=set())["outcome"], UNKNOWN)
        self.row["admission"]["alignment"] = "unresolved"
        self.row["findings"]["ties"] = "different"
        self.assertEqual(self.run_pair()["outcome"], FAIL)

    def test_immutable_pair(self):
        for key in ("pair", "admission", "findings", "evidence"):
            with self.assertRaisesRegex(DataError, "substituted pair"):
                self.run_pair(row=self.row | {key: {}})
        with self.assertRaisesRegex(DataError, "different reference"):
            self.run_pair(body=self.body | {"allocation": "changed"})
        self.row["pair"]["right"]["id"] = self.row["pair"]["left"]["id"]
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            self.run_pair()

    def test_bad_evidence(self):
        self.row["evidence"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(DataError, "different supporting bytes"):
            self.run_pair()

    def test_malformed(self):
        for key, value in (("admission", {"left": "established", "right": "established"}),
                           ("findings", {}), ("design", "a" * 64)):
            old = self.row[key]
            self.row[key] = value
            with self.assertRaises(DataError):
                self.run_pair()
            self.row[key] = old
        for value in ("failed", {}, True, {"status": "conflicting", "reason": ""}):
            self.row["findings"]["ties"] = value
            with self.assertRaises(DataError):
                self.run_pair()
        self.row["profile"] = "unknown"
        with self.assertRaises(UnsupportedOperation):
            self.run_pair()
