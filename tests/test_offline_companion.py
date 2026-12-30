"""Small adverse checks. Full pinned archive replay runs in the domain workflow."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research.release import companion_check as checks


class CompanionTests(unittest.TestCase):
    def test_pin_before_unpacking(self):
        with TemporaryDirectory() as name:
            root = Path(name)
            with self.assertRaisesRegex(ValueError, "different companion"):
                checks.replay(b"substitute", root)
            self.assertEqual(list(root.iterdir()), [])

    def test_changed_or_incomplete_tree(self):
        with TemporaryDirectory() as name:
            root = Path(name).resolve()
            guide = root / "guide.md"
            guide.write_bytes(b"[intro](intro.md)")
            intro = root / "intro.md"
            intro.write_bytes(b"Intro")
            expected = {p.name: checks.digest(p.read_bytes()) for p in root.iterdir()}
            checks.validate(root, expected)
            intro.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "inventory"):
                checks.validate(root, expected)
            with self.assertRaisesRegex(ValueError, "inventory"):
                checks.validate(root, {"guide.md": expected["guide.md"]})
            intro.unlink()
            with self.assertRaisesRegex(ValueError, "intro.md"):
                checks.validate(root, {"guide.md": expected["guide.md"]})

    def test_link_outside_archive(self):
        with TemporaryDirectory() as name:
            root = Path(name).resolve() / "kit"
            root.mkdir()
            (root.parent / "elsewhere.md").write_bytes(b"outside")
            page = root / "guide.md"
            page.write_bytes(b"[read](../elsewhere.md)")
            with self.assertRaisesRegex(ValueError, "elsewhere.md"):
                checks.validate(root, {page.name: checks.digest(page.read_bytes())})
