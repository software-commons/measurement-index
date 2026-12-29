import unittest

from research.coverage import coverage
from research.impact import project
from research.ledger import BRANCHES


class Impact(unittest.TestCase):
    def test_reverse_paths(self):
        ledger = coverage()
        report = project(ledger)
        self.assertEqual(len(report["open"]), 584)
        for name, row in report["obligations"].items():
            self.assertEqual(row["open_dependencies"], row["ancestors"])
            expected = {k for k, v in report["obligations"].items() if name in v["ancestors"]}
            self.assertEqual(report["affected"][name], sorted(expected))
        self.assertIn("op/get/missing", report["affected"]["21"])
        self.assertNotIn("op/count", report["affected"]["21"])
        self.assertIn("ref/proportion", report["affected"]["op/count/unauthorized"])
        self.assertNotIn("ref/duration", report["affected"]["op/count/missing"])

    def test_reference_closure(self):
        ledger = coverage()
        report = project(ledger)
        # Independent walk from each reference. Expand operations only once.
        for name, task in ledger.items():
            if task["owner"] != "reference":
                continue
            pending = task["premises"].copy()
            visited = set()
            while pending:
                p = pending.pop()
                if p in visited:
                    continue
                visited.add(p)
                if p.startswith("op/") and p.count("/") == 1:
                    pending.extend(p + "/" + b for b in BRANCHES)
                pending.extend(ledger[p]["premises"])
            self.assertEqual(sorted(visited), report["obligations"][name]["ancestors"])

    def test_mutations(self):
        for change in ("remove", "forward", "omit", "unbound", "duplicate"):
            with self.subTest(change=change):
                ledger = coverage()
                if change == "remove":
                    del ledger["op/count/malformed"]
                elif change == "forward":
                    ledger["op/count"] = ledger.pop("op/count")
                elif change == "omit":
                    ledger["ref/proportion"]["premises"].remove("op/count")
                elif change == "unbound":
                    ledger["op/count"]["review"] = "closed-within-scope"
                else:
                    links = ledger["op/get/supported"]["claim_links"]
                    links.append(links[0])
                with self.assertRaises(ValueError):
                    project(ledger)

    def test_retired_leads(self):
        rows = project(coverage())["obligations"]
        retired = {p for row in rows.values() for p in row["historical"]}
        leads = {p for row in rows.values() for p in row["leads"]}
        self.assertTrue(retired)
        self.assertFalse(retired & leads)
