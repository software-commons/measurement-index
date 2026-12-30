"""Verify the first edition's Git boundary without publishing or running a campaign."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research.release import first_edition as first


class SourceBoundary(unittest.TestCase):
    def test_only_three_additions(self):
        original = {"source": "initial"}
        expected = original | dict.fromkeys(first.Edition.OUTPUTS, "selected")
        first.transition(original, expected)
        for wrong in [expected | {"source": "changed"}, expected | {"another": "extra"},
                      {k: v for k, v in expected.items() if k != "source"},
                      *({k: v for k, v in expected.items() if k != name} for name in first.Edition.OUTPUTS)]:
            with self.assertRaisesRegex(ValueError, "only selection"):
                first.transition(original, wrong)

    def test_distinct_from_lab(self):
        for source in ("main", "c68f5f5", "f"*39, "a"*41):
            with self.assertRaisesRegex(ValueError, "full source"):
                first.Edition(source)
        target = first.Edition("1"*40)
        old = first.lab.choice([first.lab.CLAIM], first.lab.STRUCTURE_LIMIT)
        actual = target.choice([first.fifth.CLAIM], first.fifth.CUTOFF)
        self.assertEqual(actual["dataset_version"], "1.0.0")
        self.assertEqual(actual["source_commit"], target.SOURCE)
        self.assertGreater(actual["research_cutoff"], old["research_cutoff"])
        self.assertEqual(actual["claims"][0]["revision"], 2)
        self.assertIn(first.lab.EDITION_LIMIT, actual["limitations"][0])
        self.assertNotEqual(actual["release"], old["release"])
        old.update(synthetic=False, outcome="structure-and-recorded-review-qualified")
        with self.assertRaisesRegex(ValueError, "qualification report"):
            first.projection.project(None, None, None, old, target)

    def test_detached_transition_and_drift(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            def git(*args):
                return first.git(root, *args).decode().strip()

            def commit():
                git("add", "--all")
                git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                    "commit", "--quiet", "--no-gpg-sign", "-m", "Synthetic tree")
                return git("rev-parse", "HEAD")

            git("init", "--quiet")
            git("config", "core.autocrlf", "false")
            recipe = root / "research/release/first_edition.py"
            recipe.parent.mkdir(parents=True)
            recipe.write_bytes(b"example\n")
            source = commit()
            with self.assertRaisesRegex(ValueError, "detached"):
                first.custody(root, source, source)
            git("checkout", "--quiet", "--detach", source)
            first.custody(root, source, source)
            for name in first.Edition.OUTPUTS:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"{}\n")
            candidate = commit()
            first.custody(root, source, candidate)
            with patch.object(first, "REPO", root), patch.object(first, "validator") as validate:
                with self.assertRaisesRegex(ValueError, "unexpected report"):
                    first.build(first.Edition(source), candidate, "0"*64, None, None, None, None, None)
                validate.assert_not_called()
            recipe.write_bytes(b"other\n")
            with self.assertRaisesRegex(ValueError, "working files|checkout bytes"):
                first.custody(root, source, candidate)
            with self.assertRaisesRegex(ValueError, "only selection"):
                first.custody(root, source, commit())
