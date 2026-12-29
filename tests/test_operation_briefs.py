from copy import deepcopy
import unittest
from unittest.mock import patch

from research.operation_briefs import checked_scalar, report
from research.scalar_controls import wire


class Briefs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = report()

    def test_reconciliation(self):
        r = self.receipt
        self.assertEqual((r["operation_count"], r["branch_count"]), (70, 420))
        self.assertEqual((r["tested"], r["independent_answers"], r["developer_answers"]), (217, 187, 30))
        self.assertEqual(r["failed"], [])
        self.assertEqual(len(r["ungraded"]), 288)
        self.assertIn("op/add/unauthorized", r["ungraded"])
        self.assertIn("op/add/counterexample", r["ungraded"])
        self.assertNotIn("op/divide/counterexample", r["ungraded"])
        self.assertIn("op/assess/supported", r["ungraded"])
        self.assertEqual(sum(bool(b["tested"]) for b in r["briefs"].values()), 30)
        for op, brief in r["briefs"].items():
            self.assertIsNone(brief["protected_decision"])
            self.assertIsNone(brief["independent_execution"])
            for branch, entry in brief["branches"].items():
                self.assertEqual(entry["requirement"]["review"], "open")
                self.assertEqual(entry["sample"] == "ungraded", op + "/" + branch in r["ungraded"])
        self.assertEqual(r["briefs"]["op/add"]["branches"]["malformed"]["controls"][0]["origin"],
                         "developer")
        self.assertEqual(r["briefs"]["op/get"]["independent_answers"], 7)

    def test_oracle_identity(self):
        changed = deepcopy(self.receipt["scalar"])
        changed["sources"]["research/scalar-oracle.psv"] = "0"*64
        with self.assertRaisesRegex(ValueError, "answer sheet changed"):
            list(checked_scalar(changed))
        repeated = deepcopy(self.receipt["scalar"])
        repeated["controls"].append(repeated["controls"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            list(checked_scalar(repeated))

    def test_partial_and_failed_runs(self):
        scalar = deepcopy(self.receipt["scalar"])
        common = self.receipt["common"]
        with (patch("research.operation_briefs.scalar.report", return_value=scalar),
              patch("research.operation_briefs.common.report", return_value=common),
              patch("research.operation_briefs.inventory", return_value=self.receipt["inventory"])):
            self.assertEqual(wire(report()), wire(self.receipt))
            scalar["controls"][0]["matched"] = False
            scalar["failed"] = 1
            r = report()
            self.assertEqual(r["failed"], ["add-mixed"])
            self.assertEqual(r["briefs"]["op/add"]["branches"]["supported"]["sample"], "failed")
            scalar["controls"].pop()
            with self.assertRaisesRegex(ValueError, "unreconciled"):
                report()
