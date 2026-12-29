from copy import deepcopy
import unittest
from unittest.mock import patch

from research.decision_basis import (capture, check, fingerprint, REALIZATION, REALIZATION_PIN,
                                     DECISIONS, reconciled)
from research.ledger import build


class DecisionBasis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = capture("01", REALIZATION)
        cls.claims = [("claim", x["id"], x["revision"])
                      for x in cls.snapshot["question"]["claim_links"]]
        cls.editions = [dict(claim=x, pending=False) for x in cls.claims]

    def test_current_inputs(self):
        self.assertEqual(fingerprint(self.snapshot), REALIZATION_PIN)
        self.assertEqual(len(self.claims), 20)
        self.assertIn("sces/artifacts/reproductions/timing-1.md", self.snapshot["artifacts"])
        self.assertIn("sces/records/verification/operational-length-review--1.json",
                      self.snapshot["records"])
        self.assertEqual(check(self.snapshot, REALIZATION_PIN, self.claims, self.editions),
                         sorted(self.claims))

    def test_no_authority_from_bytes_alone(self):
        with self.assertRaisesRegex(ValueError, "eligible"):
            check(self.snapshot, REALIZATION_PIN, self.claims[:-1], self.editions)
        with self.assertRaisesRegex(ValueError, "editions"):
            check(self.snapshot, REALIZATION_PIN, self.claims,
                  [dict(self.editions[0], pending=True), *self.editions[1:]])

    def test_scoped_overlay_does_not_close_related_rows(self):
        eligible = set()
        for subject, (files, pin) in DECISIONS.items():
            snapshot = capture(subject, files)
            self.assertEqual(fingerprint(snapshot), pin)
            eligible.update(("claim", link["id"], link["revision"])
                            for link in snapshot["question"]["claim_links"])
        editions = [dict(claim=x, pending=False) for x in eligible]
        with patch("research.decision_basis.assess", return_value=(eligible, editions)) as assess:
            current = reconciled(None)
            assess.assert_called_once()
        initial = build()
        self.assertEqual(set(initial), set(current))
        for key, row in current.items():
            self.assertEqual(initial[key]["review"], "open")
            if key in DECISIONS:
                self.assertEqual(row["review"], "closed-within-scope")
                self.assertNotIn("blocker", row)
                self.assertEqual(row["basis"], DECISIONS[key][1])
            else:
                self.assertEqual(row["review"], "open")
                self.assertIn("blocker", row)

    def test_replaced_or_incomplete_material(self):
        for field in ("assignments", "records", "files", "artifacts"):
            stale = deepcopy(self.snapshot)
            stale[field].popitem()
            with self.assertRaisesRegex(ValueError, "changed"):
                check(stale, REALIZATION_PIN, self.claims, self.editions)
        stale = deepcopy(self.snapshot)
        stale["question"]["claim_links"][0]["use"] = "changed assumption"
        with self.assertRaisesRegex(ValueError, "changed"):
            check(stale, REALIZATION_PIN, self.claims, self.editions)
