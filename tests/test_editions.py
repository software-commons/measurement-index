from pathlib import Path
from types import SimpleNamespace
import unittest

from research.check_eligibility import EDITION_LIMIT, date_state, edition_report, require_editions


class Editions(unittest.TestCase):
    def test_precision_and_boundary(self):
        charter = (Path(__file__).resolve().parents[1] / "research/charter.md").read_text(encoding="utf-8")
        self.assertIn(f"Discovery frame through {EDITION_LIMIT}.", charter)
        for stamp in ("2024", "2024-02-29", "2026-06", "2026-12-27", EDITION_LIMIT):
            self.assertEqual(date_state(stamp), "within", stamp)
        for stamp in ("2026", "2026-12", "2026-12-28", "Undated section", "2025-02-29",
                      "2025-01-00", "2025-00", "0000", "2026-12-28T12:00:00", "2010\n"):
            self.assertEqual(date_state(stamp), "unresolved", stamp)
        for stamp in ("2026-12-28T23:36:42Z", "2026-12-29", "2027-01", "2027"):
            self.assertEqual(date_state(stamp), "later", stamp)

    def test_premises_and_ancestors(self):
        a, b, c = [("claim", name, 1) for name in ("a", "b", "c")]
        x, y, z = [("source", name, 1) for name in ("x", "y", "z")]
        records = {a: {}, b: {}, c: {}, x: {"published": "2019"}, y: {"published": "2018"},
                   z: {"published": "undated"}}
        graph = {a: {b, x}, b: {y, x}, x: {z}, y: {z}, c: set()}
        registry = SimpleNamespace(records=records, graph=graph)
        report = edition_report(registry, [a, b, c])
        self.assertEqual([item["source"] for item in report[0]["sources"]], [x, y, z])
        self.assertTrue(all(row["pending"] for row in report))
        with self.assertRaises(ValueError):
            require_editions(report, [a])
        records[z]["published"] = "2027"
        self.assertTrue(edition_report(registry, [a])[0]["pending"])
        records[z]["published"] = "2010"
        revised = edition_report(registry, [a, b, c])
        require_editions(revised, [a, b])
        for blocked in (c, ("claim", "a", 2), ("claim", "d", 1)):
            with self.assertRaises(ValueError):
                require_editions(revised, [a, blocked])
        self.assertTrue(report[0]["pending"])
