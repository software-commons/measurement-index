from copy import deepcopy
import unittest
from unittest.mock import patch

from research import reference_replay as rr
from research.coverage import coverage
from research.exposure_example import q


class ReferenceReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_data = rr.replay()
        cls.cases = cls.run_data["cases"]

    def result(self, key):
        return self.cases[key]["result"]

    def test_scope(self):
        self.assertEqual(len(self.cases), 38)
        self.assertEqual(self.run_data["failed"], [])
        self.assertIsNone(self.run_data["qualification"])
        self.assertIsNone(self.run_data["selection"])
        self.assertEqual(self.run_data, rr.replay())
        for key, row in self.cases.items():
            definition = self.run_data["candidates"][row["reference"]]
            self.assertEqual(row["definition"], definition["sha256"])
            self.assertEqual(row["request_digest"], rr.fingerprints(row["request"]))
            self.assertEqual(definition["revision"], {"j": 1, "m": 3}.get(key[0], 2))
            self.assertEqual(definition["admission"], "inspection-only")
            if row["result"]["status"] != "conditional":
                self.assertNotIn("value", row["result"])

    def test_direct_leads(self):
        ledger = coverage()
        for name, definition in self.run_data["candidates"].items():
            links = ledger["ref/" + name].get("claim_links", [])
            bound = [item["claim"] for item in definition["evidence"]]
            for row in links:
                if row["evidence"] != "superseded":
                    self.assertIn({k: row[k] for k in ("id", "revision", "sha256")}, bound)

    def test_clock(self):
        self.assertEqual(self.result("d2")["conversions"]["start"]["factor"], q(1, 1000))
        self.assertEqual(self.result("d5")["lower_bound"], q(7))
        self.assertEqual(self.result("d6")["status"], "invalid")
        unknown = dict(self.cases["d6"]["request"], aligned=None)
        self.assertEqual(rr.duration(unknown)["status"], "insufficient")

    def test_membership(self):
        c2 = self.result("c2")
        self.assertEqual(c2["population"]["rows"], 2)
        self.assertEqual(c2["population"]["observed_opportunities"], 1)
        self.assertEqual(c2["count_request"]["eligible"], ["x"])
        for key, counts in (("p1", [2, 4]), ("p2", [1, 3]), ("p3", [0, 0])):
            self.assertEqual(self.result(key)["included_counts"], counts)
        self.assertEqual(self.result("p5")["pending_count"], 1)

    def test_support(self):
        for key, count, exposure in (("e1", 3, q(4)), ("e2", 2, q(7, 2)), ("e4", 0, q(0))):
            result = self.result(key)
            self.assertEqual((result["supported_count"], result["known_exposure"]), (count, exposure))
        self.assertEqual(self.result("e5")["capture_gap"], "lost records")

    def test_summary(self):
        for key, total, size in (("m1", 11, 3), ("m2", 5, 2)):
            result = self.result(key)
            self.assertEqual((result["numerator"], result["denominator"]), (q(total), q(size)))
        for key in ("m4", "q6"):
            self.assertIn("/values/b", self.result(key)["gaps"])
        for i, (rank, member) in enumerate(((3, "c"), (1, "b"), (1, "b"), (3, "a")), 1):
            result = self.result("q"+str(i))
            self.assertEqual(result["ranks"], [rank, rank])
            self.assertEqual(result["contributors"], [member, member])
            self.assertEqual(result["upper_weight"], q(0))

    def test_judgments(self):
        for key in ("j1", "j2", "j3", "j4"):
            left = self.result(key)["comparison"]["left"]
            self.assertEqual(left["ratings"], self.cases[key]["request"]["request"]["left"]["ratings"])
            self.assertEqual(left["conflict"], key == "j3")
            if key in ("j3", "j4"):
                self.assertEqual(left["gaps"]["C"]["status"], "unobserved")
                self.assertNotIn("category", left)

    def test_drift(self):
        items = list(rr.examples())
        items[0][1]["start"] = q(1)
        with patch.object(rr, "examples", return_value=items), self.assertRaisesRegex(ValueError, "fixture"):
            rr.replay()
        candidates = deepcopy(self.run_data["candidates"])
        candidates["duration"]["revision"] = 1
        with patch.object(rr, "inventory", return_value=candidates), self.assertRaisesRegex(ValueError, "candidate"):
            rr.replay()
        for key in rr.ERRORS:
            changed = dict(self.result(key), diagnostic="wrong field")
            self.assertFalse(rr.match(key, self.cases[key]["prediction"], changed))
