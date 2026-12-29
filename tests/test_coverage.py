from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from research.coverage import coverage, ROOT


class Coverage(unittest.TestCase):
    def test_links_never_approve(self):
        inventory = coverage()
        links = inventory["03"]["claim_links"]
        self.assertIn("vim-ordinal-quantity", {item["id"] for item in links})
        self.assertTrue(all(item["review"] == "open" for item in inventory.values()))
        self.assertTrue(all(len(item["sha256"]) == 64 for item in links))

    def test_no_silent_removal_or_unknown_scope(self):
        with TemporaryDirectory() as directory:
            root = Path(directory) / "research"
            copytree(ROOT, root)
            copytree(ROOT.parent / "sces/records", root.parent / "sces/records")
            file = root / "claim-links.psv"
            lines = file.read_text(encoding="utf-8").splitlines()
            for changed in (lines[:-1], lines + [lines[-1]],
                            [line.replace("search/unit", "search/unlisted") for line in lines]):
                file.write_text("\n".join(changed), encoding="utf-8")
                with self.assertRaises(ValueError):
                    coverage(root)
