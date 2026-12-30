"""Exercise retained-candidate refusals without requiring Docker."""

from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research.release import offline_candidate as driver


class Retained(unittest.TestCase):
    def test_recorded_reproduction(self):
        raw = driver.WORKER.with_name("offline-observation.json").read_bytes()
        self.assertEqual(driver.pin(raw), "768204e73421a94150cd5ffdf395ed653d2033077172e5708093ab2be888f204")
        report = json.loads(raw)
        identity = report["identity"]
        self.assertEqual(driver.pin(driver.canonical(identity)), report["retained"])
        self.assertEqual(identity["inputs"]["worker.py"], driver.pin(driver.WORKER.read_bytes()))
        self.assertEqual(identity["driver"], driver.pin(Path(driver.__file__).read_bytes()))
        self.assertEqual(identity["options"], driver.LIMITS)
        self.assertEqual(identity["image"], driver.IMAGE)
        self.assertEqual(report["outputs"].keys(), driver.BUILT)
        self.assertEqual(report["builds"], 2)
        self.assertIsNone(report["approval"])

    def test_wrong_retention_pin(self):
        with TemporaryDirectory() as name:
            root = Path(name)
            (root / "retained.json").write_bytes(b"different")
            with patch.object(driver, "invoke") as worker:
                with self.assertRaisesRegex(ValueError, "retention digest"):
                    driver.rebuild(root, "0"*64, root / "outputs")
                worker.assert_not_called()
            self.assertFalse((root / "outputs").exists())

    def test_changed_snapshot(self):
        expected = {"candidate.pack": b"example"}
        with TemporaryDirectory() as name:
            directory = Path(name) / "selection"
            driver.store(directory, expected)
            pins = driver.hashes(expected)
            self.assertEqual(driver.restore(directory, pins), expected)
            (directory / "candidate.pack").write_bytes(b"other")
            with self.assertRaisesRegex(ValueError, "input drift"):
                driver.restore(directory, pins)
            (directory / "another").write_bytes(b"extra")
            with self.assertRaisesRegex(ValueError, "input inventory"):
                driver.restore(directory, pins)

    def test_wrong_candidate(self):
        cfg = dict(index="a"*40, candidate="b"*40, report="c"*64)
        env = dict(candidate="d"*40)
        files = {"candidate.json": driver.canonical(cfg), "environment.json": driver.canonical(env)}
        with self.assertRaisesRegex(ValueError, "build identity"):
            driver.verify(files, cfg)

    def test_no_pull_mount_or_network(self):
        self.assertIn("--network=none", driver.LIMITS)
        self.assertIn("--pull=never", driver.LIMITS)
        self.assertIn("--read-only", driver.LIMITS)
        self.assertIn("--cpus=0.5", driver.LIMITS)
        self.assertIn("--memory=512m", driver.LIMITS)
        self.assertFalse(any(x.startswith(("--mount", "-v", "--volume", "--privileged"))
                             for x in driver.LIMITS))
