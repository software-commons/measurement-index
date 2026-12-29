from copy import deepcopy
import unittest

from commons_engine import encode
from research.common_controls import grade, report
from research.review_basis import ReviewBasis, inventory
from research.ledger import ROOT


class CommonControls(unittest.TestCase):
    def test_all_claim_revisions(self):
        result = inventory()
        self.assertEqual(result["scope"], "inspection-only")
        self.assertEqual(result["claims"], len(list((ROOT.parent / "sces/records/claim").glob("*.json"))))
        for artifact in result["artifacts"].values():
            self.assertTrue(set(artifact["owners"]) <= result["records"].keys())

    @classmethod
    def setUpClass(cls):
        cls.receipt = report()

    def test_complete_replay(self):
        result = self.receipt
        self.assertEqual((result["operations"], result["branches"], result["tested"]), (7, 42, 49))
        self.assertEqual(result["failed"], 0)
        self.assertEqual(encode(result), encode(report()))
        self.assertIsNone(result["selection"])
        self.assertEqual(result["admission"], "inspection-only")
        self.assertTrue(result["artifacts"])
        for artifact in result["artifacts"].values():
            self.assertGreater(artifact["size"], 0)
            self.assertTrue(set(artifact["owners"]) <= result["evidence"].keys())
        for key, row in result["controls"].items():
            self.assertTrue(row["matched"], key)
            self.assertTrue(row["expected"]["reason"].strip())
            for ref in row["claims"]:
                record = result["evidence"][ReviewBasis.identity(ref)]["record"]
                self.assertEqual(record["category"], "normative")
                self.assertEqual(record["id"], ref["id"])
        self.assertEqual(result["controls"]["op/compare/supported"]["field_order"],
                         ["shared", "revision"])

    def test_wrong_results(self):
        for key, patch in [
            ("op/rule/supported", {"value": 1}),
            ("op/rule/counterexample", {"unknown": []}),
            ("op/filter/missing", {"status": "unqualified"}),
            ("op/traverse/unauthorized", {"trace": []}),
            ("op/get/malformed", {"diagnostic": "different error"}),
            ("op/search/unsupported", {"phase": "run"}),
            ("op/dependencies/supported", {"value": ["a", "c", "b"]}),
            ("op/compare/supported", {"explanation": "Scientifically equivalent"}),
        ]:
            row = self.receipt["controls"][key]
            self.assertFalse(grade(key, row["request"], row["expected"], dict(row["actual"], **patch)), key)
        key = "op/compare/supported"
        row = self.receipt["controls"][key]
        actual = deepcopy(row["actual"])
        actual["value"] = dict(reversed(list(actual["value"].items())))
        self.assertFalse(grade(key, row["request"], row["expected"], actual))

    def test_derived_inputs(self):
        root = dict(kind="claim", id="translation-quotient", revision=1)
        entries = ReviewBasis().collect([root])
        ids = {(item["record"]["kind"], item["record"]["id"]) for item in entries.values()}
        self.assertTrue({("source", "bipm-si-9-401"), ("claim", "si-celsius-level"),
                         ("verification", "translation-quotient-review"),
                         ("disposition", "si-celsius-level")} <= ids)
        manifest = ReviewBasis().artifacts(entries)
        self.assertIn(entries[ReviewBasis.identity(root)]["record"]["method"]["path"], manifest)
        review = "sces/records/verification/translation-quotient-review--1.json"
        self.assertIn(review, manifest[entries[review]["record"]["reproduction"]["artifact"]["path"]]["owners"])

    def test_stale_review_inputs(self):
        basis = ReviewBasis()
        owner = "sces/records/verification/guard-trace-research--1.json"
        for path, reason in [
            (["claim_sha256"], "claim changed"),
            (["run", "execution"], "event missing"),
            (["run", "trace", "sha256"], "artifact changed|inconsistent artifact"),
            (["acquisitions", 0, "locator"], "binding mismatch"),
            (["acquisitions", 0, "capture"], "event missing"),
        ]:
            entries = deepcopy(self.receipt["evidence"])
            record = entries[owner]["record"]
            for field in path[:-1]:
                record = record[field]
            record[path[-1]] = "0"*64
            with self.assertRaisesRegex(ValueError, reason):
                basis.artifacts(entries)
