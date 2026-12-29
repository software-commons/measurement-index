from copy import deepcopy
import unittest
from unittest.mock import patch

from research.assignments import PENDING, apply_reviews, snapshot
from research.coverage import coverage
from research.decision_basis import DECISIONS
from research.ledger import ROOT


class Assignments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.initial = coverage()
        # Isolate table reconciliation. The integrated test checks all parents.
        for k, (_, pin) in DECISIONS.items():
            cls.initial[k].update(review="closed-within-scope", basis=pin)
            del cls.initial[k]["blocker"]

    def test_exact_coverage(self):
        ledger = deepcopy(self.initial)
        apply_reviews(ROOT, ledger)
        changed = {k for k in ledger if ledger[k] != self.initial[k]}
        self.assertEqual(changed, {k for k in ledger if k.startswith(("gap/", "search/"))} - PENDING)
        self.assertEqual(len(changed), 47)
        self.assertEqual(sum(len(ledger[k]["discovery_only"]) for k in changed), 5)
        for k in changed:
            self.assertNotIn("blocker", ledger[k])
        for k in PENDING:
            self.assertEqual(ledger[k]["review"], "open")

    def test_no_credit_on_late_failure(self):
        for case in ("open", "digest", "query", "premise", "retired", "extra", "log", "duplicate"):
            ledger = deepcopy(self.initial)
            row = ledger["search/censor"]
            if case == "open":
                ledger["19"]["review"] = "open"
            elif case == "digest":
                ledger["19"]["basis"] = "0"*64
            elif case == "query":
                row["query_mentions"] = []
            elif case == "premise":
                row["premises"].pop()
            elif case == "retired":
                old = next(link for link in row["claim_links"] if link["evidence"] == "superseded")
                old["evidence"] = "supported"
            elif case == "extra":
                ledger["search/stray"] = row
            elif case == "log":
                row["query_mentions"][0]["sha256"] = "0"*64
            else:
                row["claim_links"].append(row["claim_links"][0])
            before = deepcopy(ledger)
            with self.subTest(case=case), self.assertRaises(ValueError):
                apply_reviews(ROOT, ledger)
            self.assertEqual(ledger, before)

    def test_modified_attachment_or_missing_assignment(self):
        with patch("research.assignments._digest", return_value="0"*64):
            with self.assertRaisesRegex(ValueError, "changed review basis"):
                apply_reviews(ROOT, deepcopy(self.initial))
        with patch("research.assignments.rows", return_value=()):
            with self.assertRaisesRegex(ValueError, "incomplete assignment"):
                snapshot("gap", ROOT, self.initial)
