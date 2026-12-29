from copy import deepcopy
import unittest

from research import trial_audit as audit
from research import shadow_trials as trials
from research import warm_trials as warm


class WarmTrials(unittest.TestCase):
    def test_manifest_and_repeated_case(self):
        self.assertEqual(audit.digest((audit.ROOT / warm.MANIFEST).read_bytes()), audit.WARM)
        specs = list(audit.rows(audit.ROOT, warm.MANIFEST, "id edits mode expected hits"))
        self.assertEqual(len(specs), 38)
        self.assertEqual(len({row["id"] for row in specs}), 38)
        self.assertEqual([row["id"] for row in specs if row["mode"] == "seed"], ["seed"])
        self.assertEqual(specs[0]["id"], "seed")
        self.assertEqual(specs[-1]["mode"], "blind")
        changes = {row["id"]: trials.edits(row["edits"].split(), audit.ROOT.parent) for row in specs}
        self.assertEqual(changes["denominator-compound"], changes["related-compound"])
        self.assertEqual(audit.warm_prefix(dict(id="related-compound"))["id"], "denominator")
        self.assertEqual(audit.warm_prefix(dict(id="related"))["id"], "related")

    def test_exact_warm_prefix(self):
        seed = dict(result=dict(inputs=dict(a="1", b="2", c="3")))
        report = dict(result=dict(inputs=dict(a="1", b="4", d="5")),
                      shadow=dict(witnesses=dict(a="1")))
        audit.warm_witnesses(seed, report, "rename")
        for records in ({}, dict(a="2"), dict(a="1", b="4"), dict(a="1", c="3"),
                        dict(a="1", d="5")):
            changed = deepcopy(report)
            changed["shadow"]["witnesses"] = records
            with self.assertRaisesRegex(ValueError, "schema prefix"):
                audit.warm_witnesses(seed, changed, "rename")
        with self.assertRaisesRegex(ValueError, "snapshot count"):
            audit.warm_witnesses(seed, report, "scope")
        report["result"]["snapshots"] = {"01": {}}
        with self.assertRaisesRegex(ValueError, "rebuild prefix"):
            audit.warm_witnesses(seed, report, "inverse")

    def test_blind_fault_requires_real_disagreement(self):
        failure = dict(ok=False, error=["ValueError", "changed investigation inputs"], time="t")
        for clean, trial, reason in ((failure, failure, "wrong blind"),
                                     (dict(ok=True), dict(ok=True), "wrong blind"),
                                     (failure, dict(ok=True, time="u"), "different fault clocks")):
            with self.assertRaisesRegex(ValueError, reason):
                audit.audit_blind(dict(full=clean, shadow=trial), {}, {}, {})
