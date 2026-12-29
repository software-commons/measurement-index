import unittest
from itertools import permutations

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.protocol import assess
from research.protocol_example import example, pin


def check(doc, **overrides):
    raw = encode(doc)
    empty = assess(raw, digest(raw), decisions={})
    states = {key: overrides.get(k, "supported") for k, key in empty["bindings"].items()}
    return assess(raw, digest(raw), decisions=states)


class Protocol(unittest.TestCase):
    def setUp(self):
        self.doc = example()
        self.rows = self.doc["actual"]["events"]

    def test_all_permutations(self):
        for index, order in enumerate(permutations(self.rows)):
            self.doc["actual"]["events"] = list(order)
            result = check(self.doc)
            self.assertEqual(result["reordered"], index != 0)
            self.assertEqual(result["outcome"], "excluded" if index else "conditionally-applicable")
            self.assertEqual(len(result["unit_stages"]), 2)
            self.assertEqual(sum(map(len, result["unit_stages"].values())), 4)
            self.assertEqual(check(self.doc, **{"/actual/chronology": "conflicting"})["outcome"],
                             "insufficient-evidence")

    def test_independent_checks(self):
        for role in check(self.doc)["bindings"]:
            for state, outcome in [("unresolved", "insufficient-evidence"),
                                   ("excluded", "excluded"),
                                   ("unsupported", "unsupported-interpretation")]:
                self.assertEqual(check(self.doc, **{role: state})["outcome"], outcome)
        self.doc["actual"]["confirmation"] = None
        self.assertEqual(check(self.doc)["outcome"], "insufficient-evidence")

    def test_known_and_unknown_changes(self):
        self.rows[0]["treatment"] = "B"
        self.rows[1]["period"] = None
        self.rows[-1]["source"] = None
        result = check(self.doc)
        self.assertEqual(result["differences"], [["firstearly", "treatment"]])
        self.assertEqual(result["gaps"], ["/actual/events/1/period"])
        self.assertEqual(result["outcome"], "excluded")
        for role in result["deviation_review"][0]["requires"]:
            self.assertEqual(check(self.doc, **{role: "conflicting"})["outcome"],
                             "insufficient-evidence")

    def test_membership(self):
        del self.rows[1]
        result = check(self.doc)
        self.assertEqual(result["missing"], ["secondearly"])
        self.assertFalse(result["reordered"])
        self.assertEqual(result["outcome"], "insufficient-evidence")
        self.rows.append(dict(self.rows[0], stage="unexpected", source=pin("new")))
        self.assertEqual(check(self.doc)["outcome"], "excluded")
        self.rows[-1]["source"] = None
        self.assertEqual(check(self.doc)["outcome"], "insufficient-evidence")

    def test_protocol_identity(self):
        self.doc["plan"]["stages"].reverse()
        with self.assertRaises(DataError):
            check(self.doc)
        self.doc["plan"]["stages"].reverse()
        self.rows[0]["source"] = self.rows[1]["source"]
        with self.assertRaises(DataError):
            check(self.doc)
        self.rows *= 1025
        with self.assertRaises(UnsupportedOperation):
            check(self.doc)
