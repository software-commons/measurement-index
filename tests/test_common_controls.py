from copy import deepcopy
import unittest

from commons_engine import encode
from research.common_controls import grade, report
from research.review_basis import ReviewBasis


class CommonControls(unittest.TestCase):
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
