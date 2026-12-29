from copy import deepcopy
import unittest

from research.release import coverage_snapshot as c


class CoverageSnapshot(unittest.TestCase):
    def test_observation(self):
        pointer = c.parse((c.FOLDER / "current.json").read_bytes())
        pin = "985acbb16f2a78351218ae1d9638c12d14b22b4e10b4359b8130b7a0e6f0d9ec"
        self.assertEqual(pointer, dict(contract="measurement/coverage-pointer/1",
                                       path="snapshots/" + pin + ".json", sha256=pin))
        raw = (c.FOLDER / pointer["path"]).read_bytes()
        self.assertEqual(c.digest(raw), pin)
        snapshot = c.parse(raw)
        self.assertIsNone(snapshot["selection"])
        self.assertIsNone(snapshot["predecessor"])
        self.assertEqual(snapshot["population"], dict(leads={"allocated": 116}, definition_drafts=7,
                         entities=dict(theory=38, operation=70, reference=7, specification=1),
                         allocation_claim_revisions=222, released=0))
        evidence = snapshot["evidence"]
        self.assertEqual(evidence["disposition_history"], dict(insufficient=8, superseded=15, supported=237))
        self.assertEqual(evidence["latest_by_revision"], dict(superseded=15, supported=230))
        self.assertEqual(evidence["inspection_claims"], 218)
        self.assertEqual(len(evidence["outside_inspection"]), 12)
        queries = snapshot["searches"]
        self.assertEqual((len(queries), len({r["authority"] for r in queries.values()}),
                          len(snapshot["logs"])), (36, 14, 57))
        self.assertEqual(snapshot["counts"], {"historical": 84, "conditional-investigation": 385, "pending": 115})
        ids = [k for group in snapshot["dimensions"].values() for members in group.values() for k in members]
        self.assertEqual(len(ids), 584)
        self.assertEqual(set(ids), c.coverage.build().keys())

    def test_identity_drift(self):
        records = c.identities.inventory()
        entries = {v["origin"]["selector"]: dict(id=k, allocation=v["lead"], kind=v["kind"])
                   for k, v in records.items() if v["record"] == "entities"}
        self.assertEqual(c.reconcile(records, entries)[0]["leads"], {"allocated": 116})
        for field, value in (("id", entries["02"]["id"]), ("allocation", entries["02"]["allocation"]),
                             ("kind", "operation")):
            altered = deepcopy(entries)
            altered["01"][field] = value
            with self.assertRaises(ValueError):
                c.reconcile(records, altered)
        with self.assertRaisesRegex(ValueError, "unaccounted"):
            c.reconcile({**records, "unpaired": {}}, entries)

    def test_depth_rejects_missing_or_promoted_rows(self):
        ledger = c.coverage.build()
        status = dict.fromkeys(ledger, {"status": "pending"})
        with self.assertRaisesRegex(ValueError, "wrong depth"):
            c.depth(ledger, status, {}, set(ledger) - {"21"})
        del status["21"]
        with self.assertRaisesRegex(ValueError, "universe"):
            c.depth(ledger, status, {}, set(ledger))
