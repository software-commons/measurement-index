import unittest
from unittest.mock import patch

from research import path_audit as audit
from research import path_trials as trials


class HistoryTrials(unittest.TestCase):
    def test_sibling_ids(self):
        for mode, tree in trials.TREES.items():
            oid, raw = trials.sibling(mode)
            self.assertEqual(oid, audit.BASES[mode])
            self.assertEqual(raw.decode().splitlines()[:2],
                             ["tree " + tree, "parent " + trials.trials.EARLY])
            self.assertNotEqual(oid, audit.BASE)
        self.assertEqual(len(set(audit.BASES.values())), 3)

    def test_wrong_merge_base(self):
        with patch.object(trials.trials, "git", side_effect=[trials.TREES["sibling"], audit.BASE]), \
                patch.object(trials.subprocess, "check_output",
                             return_value=audit.BASES["sibling"].encode()):
            with self.assertRaisesRegex(ValueError, "history fixture"):
                trials.histories(None)

    def test_path_order(self):
        self.assertEqual(audit.digest((audit.ROOT / audit.MANIFEST).read_bytes()), audit.FROZEN)
        specs = list(audit.rows(audit.ROOT, audit.MANIFEST, "id edits mode expected hits"))
        self.assertEqual(len(specs), 13)
        self.assertEqual([s["edits"] for s in specs[:6]],
                         ["none", "unrelated", "unrelated extra", "none", "extra", "extra unrelated"])
        self.assertEqual([s["hits"] for s in specs[6:]], ["0", "0", "37", "0", "-", "0", "37"])

    def test_interrupt_after_completion(self):
        previous = dict(result=dict(time="old"), context={})
        clean = dict(ok=False, time="new", error=["ValueError", "changed investigation inputs"])
        row = dict(report=dict(full=clean, alternate=clean, full_trace={}, trace={}))
        pair = audit.interrupted(row, previous, {})
        self.assertEqual(pair["result"], clean)
        for bad in (dict(clean, ok=True), dict(clean, time="old"),
                    dict(clean, error=["ValueError", "other"])):
            with self.assertRaisesRegex(ValueError, "wrong interruption"):
                audit.interrupted(dict(report=dict(full=bad)), previous, {})
