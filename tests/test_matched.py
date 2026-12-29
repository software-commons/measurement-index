import json
import unittest
from pathlib import Path

from commons_engine import DataError, UnsupportedOperation, digest, encode
from jsonschema import Draft202012Validator
from measurement.matched import ARMS, DESIGN, PREMISES, PROFILE, ROLES, assess, binding


def ref(key):
    return dict(id=key, revision=1, sha256=digest(encode({"id": key})))


def example():
    rows = {}
    for i in ("first", "second"):
        for arm in ARMS:
            key = i + "-" + arm
            units = dict.fromkeys(ROLES, "one")
            units.update(repeat=i, assignment=arm, observation=arm, inference=arm)
            rows[key] = dict(source=ref(key), units=units, arm=arm, pair=i,
                             controls={"task": i, "site": "north"})
    return dict(profile=PROFILE, design={k: ref(k) for k in DESIGN},
                controls={"task": ref("task-key"), "site": ref("site-key")}, rows=rows)


def support(doc, **changes):
    pin = digest(encode(doc))
    states = dict.fromkeys(PREMISES, "supported")
    states.update(changes)
    return {binding(pin, k): v for k, v in states.items()}


def check(doc, decisions=None):
    raw = encode(doc)
    return assess(raw, digest(raw), decisions=support(doc) if decisions is None else decisions)


class Matched(unittest.TestCase):
    def test_repeats(self):
        d = example()
        schema = Path(__file__).resolve().parents[1] / "schemas/domain/matched.schema.json"
        Draft202012Validator(json.loads(schema.read_bytes())).validate(d)
        result = check(d)
        self.assertEqual(result["outcome"], "valid-comparison")
        self.assertEqual(result["contrasts"]["first"], ["first-treatment", "first-comparator"])
        self.assertEqual(result["rows"], 4)
        self.assertEqual(result["units"]["assignment"], 2)
        self.assertEqual(result["units"]["replication"], 1)
        self.assertIsNone(result["independent_replications"])
        self.assertEqual(check(d, support(d, independence="supported"))["independent_replications"], 1)

    def test_absent_mate(self):
        d = example()
        del d["rows"]["first-treatment"]
        result = check(d, support(d, independence="supported"))
        self.assertEqual(result["outcome"], "insufficient-evidence")
        self.assertEqual(result["missing"], [["first", "mate"]])
        self.assertFalse(result["contrasts"])
        self.assertIsNone(result["independent_replications"])

    def test_unknown_and_unequal(self):
        d = example()
        row = d["rows"]["first-treatment"]
        row["controls"]["task"] = None
        self.assertEqual(check(d)["outcome"], "insufficient-evidence")
        row["controls"]["site"] = "west"
        row["units"]["block"] = "b"
        row["units"]["replication"] = "c"
        result = check(d)
        self.assertEqual(result["outcome"], "invalid-comparison")
        self.assertEqual(len(result["mismatch"]), 3)
        self.assertFalse(result["contrasts"])

    def test_review(self):
        d = example()
        for premise in PREMISES:
            for status, expected in (("unresolved", "insufficient-evidence"),
                                     ("unsupported", "unsupported-interpretation"),
                                     ("conflicting", "insufficient-evidence"),
                                     ("excluded", "invalid-comparison")):
                result = check(d, support(d, **{premise: status}))
                self.assertEqual(result["outcome"], expected)
                self.assertFalse(result["contrasts"])

    def test_stale_approval(self):
        for key in DESIGN:
            d = example()
            old = support(d, independence="supported")
            d["design"][key]["revision"] += 1
            self.assertEqual(check(d, old)["outcome"], "insufficient-evidence")
        d = example()
        old = support(d)
        d["rows"]["first-treatment"]["units"]["period"] = "later"
        self.assertFalse(check(d, old)["contrasts"])

    def test_integrity(self):
        for mutation in ("digest", "alias", "identity", "arm", "key", "same"):
            d = example()
            row = d["rows"]["first-treatment"]
            other = d["rows"]["first-comparator"]["source"]
            if mutation == "digest":
                row["source"]["id"] = "protocol"
            elif mutation == "alias":
                row["source"]["sha256"] = other["sha256"]
            elif mutation == "identity":
                row["source"]["id"] = other["id"]
                row["source"]["revision"] += 1
            elif mutation == "arm":
                row["arm"] = "comparator"
            elif mutation == "key":
                del row["controls"]["site"]
            else:
                d["design"]["comparator"] = d["design"]["treatment"]
            with self.assertRaises(DataError):
                check(d)

    def test_unrecognized(self):
        d = example()
        d["profile"] += "/future"
        with self.assertRaises(UnsupportedOperation):
            check(d)
