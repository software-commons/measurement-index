"""Keep the structural supplement distinct from the historical investigation ledger."""

from pathlib import Path
import unittest
from unittest.mock import patch

from research import edition_parity as parity
from research.shadow import Session


class Inspection(unittest.TestCase):
    def test_only_selected_investigations(self):
        for settings in ({}, {"selection_pin": "1"*64}, {"investigations": True}):
            with self.assertRaisesRegex(ValueError, "selected investigations"):
                Session(inspection=Path("view"), **settings)

    def test_require_supplement_in_both_evaluations(self):
        claim = parity.epochs.CLAIM
        ref = dict(zip(("kind", "id", "revision"), claim))
        correct = dict(claims=[ref] + [{}]*218)
        result = dict(eligible=[claim], builds=[correct, correct])
        self.assertEqual(parity.supplement(result)["claim"], ref)
        for delta in (dict(eligible=[]), dict(builds=[correct]),
                      dict(builds=[correct, dict(claims=[{}]*219)])):
            with self.assertRaises(ValueError):
                parity.supplement(result | delta)

    def test_exact_reconstruction(self):
        root = Path(__file__).resolve().parents[1]
        records = parity.epochs.inventory(root)
        files = records | dict.fromkeys(parity.Edition.OUTPUTS, "fixture")
        for name in parity.domain_reader.CURRENT:
            for path in (name, parity.domain_reader.historical(name)):
                files[path] = parity.digest((root / path).read_bytes())
        for test in (root / "tests/inspection").glob("test_*.py"):
            files[test.relative_to(root).as_posix()] = parity.digest(test.read_bytes())
        historical = parity.expected_view(files)
        for name, value in parity.domain_reader.LEGACY.items():
            self.assertEqual(historical[name], value)
            for path in (name, parity.domain_reader.historical(name)):
                with self.assertRaisesRegex(ValueError, "reader correction drift"):
                    parity.expected_view(files | {path: "drift"})
        self.assertFalse(parity.epochs.ADDITIONS.intersection(historical))
        self.assertTrue(parity.epochs.ADDITIONS <= records.keys())
        self.assertIn("tests/test_editions.py", historical)
        for key in (parity.epochs.MANIFEST, "tests/inspection/test_editions.py",
                    "sces/adoption.json", "tests/test_editions.py"):
            with self.assertRaises(ValueError):
                parity.expected_view(files | {key: "drift"})
        for extra in ("sces/records/claim/unknown--1.json", "tests/test_editions.py"):
            with patch.object(parity, "inventory", return_value=historical | {extra: "drift"}):
                with self.assertRaisesRegex(ValueError, "different inspection view"):
                    parity.reconcile(files, root)
