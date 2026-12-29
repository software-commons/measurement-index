from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research import trial_audit as audit
from research import shadow_trials as trials


class TrialAudit(unittest.TestCase):
    def test_frozen_transforms(self):
        self.assertEqual(audit.digest((audit.ROOT / audit.MANIFEST).read_bytes()), audit.FROZEN)
        specs = list(audit.rows(audit.ROOT, audit.MANIFEST, "id edits mode expected hits"))
        self.assertEqual(len(specs), 43)
        self.assertEqual({s["mode"] for s in specs}, trials.MODES)
        self.assertEqual(len(set(s["id"] for s in specs)), len(specs))
        for spec in specs:
            edits = trials.edits(spec["edits"].split(), audit.ROOT.parent)
            for name, data in edits.items():
                self.assertFalse(Path(name).is_absolute())
                self.assertNotIn("..", Path(name).parts)
                source = audit.ROOT.parent / name
                if source.exists():
                    self.assertNotEqual(data, source.read_bytes())
                else:
                    self.assertIsNotNone(data)

    def test_reversal(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            nested = root / "docs"
            nested.mkdir()
            source = audit.ROOT.parent / "docs/target.md"
            path = nested / "target.md"
            path.write_bytes(source.read_bytes())
            first = trials.edits(["target"], audit.ROOT.parent)
            trials.apply(root, {}, first)
            self.assertEqual(path.read_bytes(), source.read_bytes() + b"\n")
            trials.apply(root, first, {})
            self.assertEqual(path.read_bytes(), source.read_bytes())

    def test_absent_check_despite_agreement(self):
        spec = dict(id="add")
        result = dict(checks=["registry"], schema=[["adoption", "sces/adoption.json"]])
        report = dict(result=result, inputs={})
        audit.check_inventory(spec, report, {}, {})
        for key in ("checks", "schema"):
            changed = deepcopy(report)
            changed["result"][key].clear()
            with self.assertRaises(ValueError):
                audit.check_inventory(spec, changed, {}, {})

    def test_trial_disagrees_or_reused_without_baseline(self):
        pair = dict(result=dict(ok=False, checks=["registry"], error=["Invalid", "duplicate-claim: example"]),
                    inputs={}, context={}, shadow=dict(witnesses={}, ns=1), full=dict(witnesses={}, ns=1))
        pair["sha256"] = audit.digest(audit.canonical(pair["result"]))
        pair["alternate"] = deepcopy(pair["result"])
        spec = dict(id="add", hits="-")
        self.assertEqual(audit.audit_pair(pair, None, spec)["outcome"], "duplicate-claim")
        pair["alternate"]["error"][1] = "duplicate-claim: different"
        with self.assertRaisesRegex(ValueError, "different result bytes"):
            audit.audit_pair(pair, None, spec)
        pair["alternate"] = deepcopy(pair["result"])
        pair["shadow"]["witnesses"]["example"] = "old"
        with self.assertRaisesRegex(ValueError, "unseeded"):
            audit.audit_pair(pair, None, spec)

    def test_fault_requires_exact_difference(self):
        clean = dict(ok=False, checks=["investigation/02"], error=["ValueError", "bad"])
        trial = dict(ok=True, checks=clean["checks"])
        report = dict(details=dict(full=clean, shadow=trial))
        self.assertEqual(audit.audit_stop(report, "stale")["outcome"], "divergence")
        trial["extra"] = None
        with self.assertRaisesRegex(ValueError, "unexpected fault"):
            audit.audit_stop(report, "stale")
        with self.assertRaisesRegex(ValueError, "unidentified stop"):
            audit.audit_stop({}, "selection")
