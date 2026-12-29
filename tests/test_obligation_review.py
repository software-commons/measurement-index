from copy import deepcopy
import unittest

from research import obligation_review as audit


def check_obligations(test, ledger, reports, raw):
    report = audit.reconcile(ledger, reports, raw)
    rows = report["rows"]
    test.assertEqual(audit.pin(report), "e963c4ff53fc4e725c4ef73778d5146348300558d6f57e4bd53383b0dcf143ba")
    test.assertEqual(len(rows), 584)
    test.assertEqual(len(report["original_open"]), 500)
    test.assertEqual(len(report["revisit"]), 22)
    stale = deepcopy(rows)
    stale["I"]["direct"].remove("08")
    with test.assertRaisesRegex(ValueError, "different review parents"):
        audit.amendments(stale, report["revisit"])
    stale = deepcopy(rows)
    stale["search/power"]["excluded_leads"].clear()
    with test.assertRaisesRegex(ValueError, "unresolved search exclusion"):
        audit.amendments(stale, report["revisit"])
    test.assertEqual(report["reserved"], ["21", "search/governance", "search/process"])
    for name, expected in {
        "holdout": "49d22a2864518149ddea78049851f16e61af9e991b9fc6923610f711dca8d178",
        "amendments": "40732fc07d9e1e41c60eab111320e2f1b5794000db00567e5cb7a92d9794f104",
        "uses": "6ea03c9ce77b2d1399ccece1a0f126c8ced08e021394b240a72d9b8f6c8094de",
        "diagnostic": "95d5e4d2000f289e71f3ebaf9fbccb4c3b68a40bb0fe88ea387ebb2535aba65b",
    }.items():
        test.assertEqual(audit.pin(report["affected"][name]), expected)
    test.assertEqual(audit.pin(report["direct"]["uses"]),
                     "a202e924121b609b49eb5b0e2e2f7b81e51531b739b57ad85c36ac3907a9f199")
    controls = [c for row in rows.values() for c in row["controls"].values()]
    test.assertEqual(len(controls), 573)
    test.assertEqual(sum(not c["roles"] for c in controls), 41)
    test.assertEqual(sum(bool(row["supplemental_conflict"]) for row in rows.values()), 14)
    test.assertEqual(sum(len(row["cases"]) for row in rows.values()), 38)
    test.assertFalse(rows["ref/duration"]["cases"]["d6"]["match"])
    test.assertTrue(all(row["decision"] is None for row in rows.values()))
    test.assertEqual(set(rows["search/power"]["excluded_leads"].values()),
                     {"discovery-only", "removed-from-successor"})
    for key, count in (("retained_leads", 87), ("excluded_leads", 5), ("superseded", 9)):
        test.assertEqual(sum(len(rows[k][key]) for k in report["revisit"]), count)
    for name in ("I", "D", "M", "S"):
        test.assertEqual(rows[name]["premises"]["08"], rows["08"]["scope"])
        test.assertNotEqual(rows[name]["premises"]["08"], rows["08"]["previous_basis"])
    with test.assertRaisesRegex(ValueError, "different inspection archive"):
        audit.reconcile(ledger, reports, raw + b" ")
    inputs, resolution, branches, references = reports
    with test.assertRaisesRegex(ValueError, "different review chain"):
        audit.reconcile(ledger, (inputs, resolution, branches, dict(references, approval=True)), raw)
    bodies = audit.read_bodies(raw)
    revised = deepcopy(resolution)
    revised["withheld"].pop()
    with test.assertRaisesRegex(ValueError, "unaccounted use"):
        audit.occurrences(inputs, revised, bodies)
    bodies["08"]["basis"] = rows["08"]["previous_basis"]
    with test.assertRaisesRegex(ValueError, "different effective binding"):
        audit.occurrences(inputs, resolution, bodies)


class Premises(unittest.TestCase):
    def test_modified_ancestor(self):
        rows = {"a": dict(direct=[], basis="first"), "b": dict(direct=["a"]),
                "c": dict(direct=["b"]), "d": dict(direct=[])}
        changed = deepcopy(rows)
        changed["a"]["basis"] = "second"
        audit.bind(rows)
        audit.bind(changed)
        self.assertEqual({k for k in rows if rows[k]["scope"] != changed[k]["scope"]}, {"a", "b", "c"})

    def test_separate_conflict_and_opening(self):
        for use in (dict(operation="op/rule"), dict(operation="op/rule", branch="conflict")):
            self.assertEqual(audit.owners(use), ["op/rule"])
        with self.assertRaises(ValueError):
            audit.owners(dict(operation="op/rule", branch="unknown"))
