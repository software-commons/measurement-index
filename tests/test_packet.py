from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from research.packet import assemble, write_new

ROOT = Path(__file__).resolve().parents[1]


class Packet(unittest.TestCase):
    def setUp(self):
        # Rebuild only in memory using already inspected inputs. Never mint receipts.
        self.files = sorted((ROOT / "sces/records/verification").glob("vim-*-research--1.json"))
        self.assertEqual(len(self.files), 4)
        decisions = [json.loads(f.read_bytes()) for f in self.files]
        run = decisions[0]["run"].copy()
        trace = run.pop("trace")
        receipts = [json.loads(line) for line in (ROOT / trace["path"]).read_bytes().splitlines()]
        for decision in decisions:
            decision.pop("kind")
            decision.pop("phase")
            decision.pop("run")
            acquisition, = decision.pop("acquisitions")
            decision["assessments"][0]["capture"] = acquisition["capture"]
        self.packet = dict(id="vim-research-1", run=run, phase="research",
                           receipts=receipts, decisions=decisions)

    def test_exact_replay(self):
        files = assemble(ROOT, self.packet)
        self.assertEqual(len(files), 5)
        for name, data in files.items():
            self.assertEqual(data, (ROOT / name).read_bytes())
        with TemporaryDirectory() as directory:
            root = Path(directory)
            write_new(root, files)
            with self.assertRaises(FileExistsError):
                write_new(root, files)

    def test_reject_changes(self):
        for item, change in [
            ("receipts", {"execution": "different"}),
            ("receipts", {"locator": "https://example.org/"}),
            ("receipts", {"retrieved_at": "2000-01-01T00:00:00Z"}),
            ("receipts", {"transcript": "extra field"}),
            ("decisions", {"claim_sha256": "0"*64}),
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                packet = deepcopy(self.packet)
                packet[item][0].update(change)
                assemble(ROOT, packet)
        with self.assertRaises(ValueError):
            assemble(ROOT, dict(self.packet, phase="independent-review"))
        with self.assertRaises(ValueError):
            assemble(ROOT, dict(self.packet, receipts=self.packet["receipts"] * 2))
