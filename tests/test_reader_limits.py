"""Retain the exact measurements and exercise their rejection conditions."""

import json
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import unittest

from research.release import capacity_check as check


class ReaderLimits(unittest.TestCase):
    def test_rehearsal(self):
        directory = check.DRIVER.with_name("limits-observation")
        entries = {p.name: check.pin(p.read_bytes()) for p in directory.iterdir()}
        self.assertEqual(check.pin(json.dumps(entries, sort_keys=True).encode()),
                         "b95ddb62ec95dd08f3e7e409a8238b27811f3cac90cd03c4f4dcc555af959518")
        settings = json.loads((directory / "config.json").read_bytes())
        expected = settings["distribution"]
        self.assertEqual(settings, check.config(check.DRIVER.read_bytes(), expected))
        for name in ("lookup", *check.LIMITS):
            raw = (directory / (name + ".json")).read_bytes()
            check.confirm(raw, name, expected)
            if name != "lookup":
                record = json.loads(raw)
                record["trials"][-1]["error"] = "other"
                with self.assertRaisesRegex(ValueError, "wrong refusal"):
                    check.confirm(json.dumps(record), name, expected)

    def test_authenticate_before_launch(self):
        with TemporaryDirectory() as tmp, patch.object(check.subprocess, "run") as runner:
            path = Path(tmp) / "distribution.zip"
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "different distribution"):
                check.run(path, "a"*64, Path(tmp) / "logs")
            runner.assert_not_called()

    def test_work_envelope(self):
        # Multiply then accumulate for every term of every cell.
        self.assertEqual(2 * 64**3, 524288)
        # One fewer comparison per merge than its input length.
        maximum = sum(65536 - 65536 // (2**i) for i in range(1, 17))
        self.assertEqual(maximum, 983041)
        self.assertLess(maximum + 8, 1048576)
        # A full binary tree through dependency depth ten, with references.
        nodes = 2
        for _ in range(10):
            nodes = 2 + 2*nodes
        self.assertEqual(nodes, 4094)
