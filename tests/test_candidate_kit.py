"""Keep release-specific examples and selection pins distinct from historical replay."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from commons_engine import digest, encode
from research.release import candidate_kit as kit, companion_check, first_edition

ROOT = Path(__file__).resolve().parents[1]


class CandidateKit(unittest.TestCase):
    def test_exact_template_only(self):
        for name in kit.SCRIPTS:
            raw = (ROOT / name).read_bytes()
            bound = kit.specialize(name, raw, "1"*64, "2"*64)
            self.assertEqual(bound.count(b"1"*64), 1)
            self.assertEqual(bound.count(b"2"*64), 1)
            self.assertNotIn(kit.combined_lab.EDITION.encode(), bound)
            self.assertIn(b'edition="1.0.0"', bound)
            if name.endswith("/owner_upgrade.py"):
                for rev in (3, 4):
                    self.assertIn(f'reject(bad, issue(bad, {rev}), "wrong target")'.encode(), bound)
                self.assertEqual(bound.count(b"pin = issue(path, 5)"), 1)
            with self.assertRaisesRegex(ValueError, "publisher template"):
                kit.specialize(name, raw + b"\n", "1"*64, "2"*64)
            for first, second in ((kit.ARCHIVE, "2"*64), ("1"*64, kit.DOC), ("1"*64, "not-a-digest")):
                with self.assertRaisesRegex(ValueError, "new digest"):
                    kit.specialize(name, raw, first, second)

    def test_wrong_candidate(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            target = first_edition.Edition("1"*40)
            raw = encode(dict(source=target.SOURCE, candidate="2"*40, approval=None))
            (root / "candidate.json").write_bytes(raw)
            with self.assertRaisesRegex(ValueError, "changed candidate"):
                kit.assemble(root, root, target, "2"*40, raw + b" ", "1"*64)
            with self.assertRaisesRegex(ValueError, "candidate identity"):
                kit.assemble(root, root, target, "3"*40, raw, "1"*64)
            with self.assertRaisesRegex(ValueError, "manifest mismatch"):
                companion_check.candidate_inputs(root, {"manifest": digest(raw)}, "2"*64)

    def test_substituted_selection(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            manifest = dict(source="a"*40, candidate="b"*40, approval=None, document="c"*64)
            raw = encode(dict(manifest, files={}, selection={"sces/publication.json": "d"*64}))
            (root / "candidate.json").write_bytes(raw)
            manifest.update(manifest=digest(raw), files={"selection/publication.json": "e"*64})
            with self.assertRaisesRegex(ValueError, "wrong selection"):
                companion_check.candidate_inputs(root, manifest, digest(raw))

    def test_historical_cannot_stand_in_for_candidate(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaisesRegex(ValueError, "different companion"):
                companion_check.replay(b"other", root, "1"*64, "2"*64)
            self.assertFalse(list(root.iterdir()))
