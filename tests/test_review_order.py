"""Early independence check, including findings that never reach selection."""

from datetime import datetime
import json
from pathlib import Path
import unittest

from research.packet import read

ROOT = Path(__file__).resolve().parents[1]


def check_order(first, second, recorded):
    if first["phase"] != "research" or second["phase"] != "independent-review":
        raise ValueError("incorrect phase")
    a, b = first["run"], second["run"]
    if a["execution"] == b["execution"]:
        raise ValueError("shared execution")
    if datetime.fromisoformat(a["completed"]) > datetime.fromisoformat(b["started"]):
        raise ValueError("overlapping review")
    if datetime.fromisoformat(b["completed"]) > datetime.fromisoformat(recorded):
        raise ValueError("premature disposition")


class ReviewOrder(unittest.TestCase):
    def test_all_reviewed_claim_dispositions(self):
        for file in (ROOT / "sces/records/disposition").glob("*.json"):
            item = json.loads(file.read_bytes())
            if (item["target"]["kind"] != "claim" or
                    item["verification"] != "independently-reviewed"):
                continue
            with self.subTest(file=file.name):
                a, b = (read(ROOT, item[key])[0] for key in ("research", "review"))
                for record in (a, b):
                    self.assertEqual(record["claim"], item["target"])
                check_order(a, b, item["recorded"])

    def test_overlap_cannot_qualify(self):
        first = dict(phase="research", run=dict(execution="first", completed="2026-01-02T00:00:01Z"))
        second = dict(phase="independent-review", run=dict(execution="second",
                      started="2026-01-02T00:00:00Z", completed="2026-01-02T00:01:00Z"))
        with self.assertRaisesRegex(ValueError, "overlapping"):
            check_order(first, second, "2026-01-02T00:02:00Z")
