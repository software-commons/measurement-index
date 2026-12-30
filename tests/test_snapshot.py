from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research.release import snapshot as subject


def pin(raw):
    return sha256(raw).hexdigest()


def fixture(root):
    checkout, products = root / "checkout", root / "artifacts"
    (checkout / ".git").mkdir(parents=True)
    products.mkdir()
    event = dict(source="a" * 40, candidate="b" * 40, selection={}, files={})
    (checkout / ".git/HEAD").write_bytes(b"b" * 40 + b"\n")
    for name in subject.SELECTION:
        path = checkout / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(b"test\n")
        event["selection"][name] = pin(path.read_bytes())
    # Git object ID from git hash-object --stdin on the five bytes test LF.
    blobs = dict.fromkeys(subject.SELECTION, "9daeafb9864cf43055ae93beb0afd6c7d144bfa4")
    event["tracked_blobs"] = pin(subject.canonical(blobs))
    for name in subject.PRODUCTS:
        (products / name).write_bytes(name.encode())
        event["files"][name] = pin(name.encode())
    (products / "consumer.zip").write_bytes(b"kit")
    (products / "distribution.zip").write_bytes(b"distribution")
    raw = subject.canonical(event)
    (products / "candidate.json").write_bytes(raw)
    return pin(raw), pin(b"distribution"), pin(b"kit")


class Snapshot(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.pins = fixture(self.root)

    def test_live_workspace_refused(self):
        with self.assertRaisesRegex(ValueError, "read-only"):
            subject.inventory(self.root, *self.pins)

    def inspect(self):
        with patch.object(subject, "readonly"):
            return subject.inventory(self.root, *self.pins)

    def test_round_trip(self):
        before = self.inspect()
        self.assertEqual(subject.compare(self.inspect(), pin(before)), pin(before))
        data = json.loads(before)
        self.assertIsNone(data["approval"])
        self.assertEqual(data["entries"]["checkout/.git/HEAD"]["size"], 41)
        self.assertEqual(data["entries"]["."]["kind"], "directory")
        with self.assertRaises(ValueError):
            subject.compare(before, "0" * 64)

    def test_metadata_and_empty_directory(self):
        folder = self.root / "checkout/.git/empty"
        hidden = self.root / "checkout/.git/.extra"
        before = pin(self.inspect())
        folder.mkdir()
        with self.assertRaises(ValueError):
            subject.compare(self.inspect(), before)
        hidden.write_bytes(b"old")
        current = pin(self.inspect())
        hidden.write_bytes(b"new")
        with self.assertRaises(ValueError):
            subject.compare(self.inspect(), current)
        hidden.unlink()
        with self.assertRaises(ValueError):
            subject.compare(self.inspect(), current)

    def test_manifest_and_checkout(self):
        for key in ("checkout/.git/HEAD", "checkout/sces/publication.json",
                    "artifacts/candidate.json", "artifacts/distribution.zip",
                    "artifacts/consumer.zip", "artifacts/library.zip"):
            with self.subTest(key=key):
                path = self.root / key
                original = path.read_bytes()
                path.write_bytes(original + b"!")
                with self.assertRaises(ValueError):
                    self.inspect()
                path.write_bytes(original)
        (self.root / "checkout/.ignored").write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "candidate tree"):
            self.inspect()

    @unittest.skipUnless(os.name == "posix", "POSIX snapshot restrictions")
    def test_aliases_special_files_and_modes(self):
        path = self.root / "artifacts/extra"
        path.symlink_to("consumer.zip")
        with self.assertRaisesRegex(ValueError, "filesystem"):
            self.inspect()
        path.unlink()
        os.mkfifo(path)
        with self.assertRaisesRegex(ValueError, "filesystem"):
            self.inspect()
        path.unlink()
        os.link(self.root / "artifacts/consumer.zip", path)
        with self.assertRaisesRegex(ValueError, "shared"):
            self.inspect()
        path.unlink()
        original = pin(self.inspect())
        target = self.root / "artifacts/consumer.zip"
        target.chmod(target.stat().st_mode ^ 0o100)
        with self.assertRaises(ValueError):
            subject.compare(self.inspect(), original)
