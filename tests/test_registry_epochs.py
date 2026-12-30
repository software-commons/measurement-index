"""Keep the entire inspection suite mandatory alongside current registry checks."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import commons_engine
from research.release import registry_epochs as epochs, fifth


class RegistryEpochs(unittest.TestCase):
    def test_coverage(self):
        record = epochs.coverage()
        self.assertEqual((record["files"], record["claim_revisions"], record["disposition_events"]),
                         (1451, 246, 261))
        path = epochs.BASE / "registry/coverage/implementation.json"
        self.assertEqual(path.read_bytes(), epochs.pretty(record))

    def test_strict_partition(self):
        files = epochs.inventory(epochs.BASE)
        self.assertEqual(len(files), 1640)
        self.assertEqual(len(fifth.previous(files)), 1451)
        self.assertEqual(len(fifth.additions()), 178)
        self.assertEqual(len(fifth.SELECTED), 10)
        self.assertNotIn(fifth.SUPERSESSION, fifth.SELECTED)
        with self.assertRaises(ValueError):
            epochs.partition(fifth.previous(files))
        with self.assertRaises(ValueError):
            epochs.partition_four(files)
        self.assertEqual(len(epochs.partition(files)), 1441)
        for key in (epochs.MANIFEST, "sces/adoption.json", "sces/records/claim/unmapped--1.json"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                epochs.partition(dict(files, **{key: "0"*64}))
        for key in epochs.ADDITIONS | fifth.SELECTED | {fifth.SUPERSESSION, fifth.CLAIM_PATH,
                                                       "sces/records/claim/authority-gaps--2.json"}:
            with self.subTest(missing=key), self.assertRaises(ValueError):
                epochs.partition({k: v for k, v in files.items() if k != key})

    def test_inspection_modules(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve() / "inspection"
            epochs.materialize(root)
            modules = sorted(p.stem for p in (root / "tests/inspection").glob("test_*.py"))
            self.assertEqual(len(modules), 11)
            paths = [root / "tests", Path(commons_engine.__file__).resolve().parents[1]]
            subprocess.run([sys.executable, "-B", "-m", "unittest", *modules], cwd=root, check=True,
                           env=dict(os.environ, PYTHONPATH=os.pathsep.join(map(str, paths))))
