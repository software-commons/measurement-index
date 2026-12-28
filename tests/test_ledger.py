from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest

from research.ledger import build, ROOT, SUBJECTS


class Ledger(unittest.TestCase):
    def test_scope(self):
        ledger = build()
        self.assertEqual(len(SUBJECTS), 38)
        self.assertEqual(len(ledger), 584)
        self.assertEqual(ledger["H"]["premises"], ["06", "15", "16"])
        self.assertEqual(ledger["gap/12"]["premises"], ["11", "23"])
        self.assertIn("R", ledger["search/lineage"]["premises"])
        self.assertIn("E", ledger["search/cost"]["premises"])
        self.assertEqual(len({row["required"] for key, row in ledger.items()
                              if key.startswith("op/convert/")}), 6)
        operations = {k for k in ledger if k.startswith("op/") and k.count("/") == 1}
        self.assertEqual(len(operations), 70)
        self.assertEqual({k for k in ledger if k.startswith("ref/")}, {
            "ref/duration", "ref/eligible-count", "ref/proportion", "ref/exposure-rate",
            "ref/sample-mean", "ref/empirical-quantile", "ref/ordered-judgment"})
        self.assertTrue(all(row["review"] == "open" for row in ledger.values()))
        self.assertEqual({s for op in operations for s in ledger[op]["premises"]}, SUBJECTS)
        self.assertEqual(sha256((ROOT / "independent-scope.md").read_bytes()).hexdigest(),
                         "f0d97ef4717c61bf593ad3d4843155d69264f6374befde908346c230a44d25ae")

    def test_invalid_edges(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("charter.md", "operations.psv", "references.psv",
                         "reconciliation.md", "independent-scope.md", "search.psv"):
                copyfile(ROOT / name, root / name)
            path = root / "operations.psv"
            original = path.read_text(encoding="utf-8")
            for bad in ("get search mean", "get get", "get search|bogus"):
                path.write_text(original.replace("get search", bad), encoding="utf-8")
                with self.assertRaises(ValueError):
                    build(root)
