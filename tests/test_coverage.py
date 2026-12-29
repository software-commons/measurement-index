from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from research.coverage import coverage, ROOT


class Coverage(unittest.TestCase):
    def test_handbook_history_keeps_both_editions(self):
        inventory = coverage()
        for key, names in (("M", ("design-pair", "design-block", "design-balance")),
                           ("C", ("limits-fixed", "limits-stopping", "limits-interval")),
                           ("S", ("limits-detectability",))):
            for name in names:
                revisions = {r["revision"]: r for r in inventory[key]["claim_links"]
                             if r["id"] == name}
                self.assertEqual(revisions[1]["evidence"], "superseded")
                self.assertEqual(revisions[2]["verification"], "independently-reviewed")
                self.assertNotEqual(revisions[1]["sha256"], revisions[2]["sha256"])

    def test_corrected_scales_are_separate_revisions(self):
        mapped = coverage()["03"]["claim_links"]
        for topic in ("interval", "ordinal"):
            links = {r["revision"]: r for r in mapped if r["id"] == "scale-" + topic}
            self.assertEqual(links[1]["evidence"], "superseded")
            self.assertNotEqual(links[1]["sha256"], links[2]["sha256"])
            self.assertEqual(links[2]["verification"], "independently-reviewed")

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
