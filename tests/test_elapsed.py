import unittest

from commons_engine import DataError, UnsupportedOperation, encode, parse
from measurement import elapsed
from research.elapsed_challenges import challenge, exercise, pin, q, system
from research.ledger import ROOT, rows


def claim(key, revision):
    return (ROOT.parent / f"sces/records/claim/{key}--{revision}.json").read_bytes()


class DurationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = (ROOT.parent / "registry/candidates/reference/duration.json").read_bytes()
        doc = parse(raw)
        doc["revision"] += 1
        limits = {row["claim"]: row["reason"] for row in rows(
            ROOT, "reference-science.psv", "reference claim revision decision reason")
            if row["reference"] == "duration" and row["decision"] == "narrow"}
        for item in doc["evidence"]:
            item["use"] = limits.get(item["claim"]["id"], item["use"])
        if pin(doc) != elapsed.REFERENCE:
            raise ValueError("unexpected successor definition")
        cls.reference = encode(doc)

    def setUp(self):
        self.data, self.records = challenge("B")
        self.units = system()

    def evaluate(self, expected=None, lookup=claim):
        return elapsed.elapsed(self.reference, encode(self.data), expected or pin(self.data), encode(self.units),
                               resolve_support=lambda k, r: self.records.get((k, r)), resolve_claim=lookup)

    def test_independent_answers(self):
        runs = exercise(self.reference, claim)
        self.assertEqual(set(runs), set("ABCDEFGHIJKLMNOP"))
        self.assertEqual(runs["L"]["result"]["calculation"]["reason"], "no-conversion-path")
        self.assertEqual(runs["O"]["result"]["calculation"]["status"], "unobserved")
        self.assertEqual(runs["B"]["result"]["calculation"]["bindings"]["/result"]["id"], "timing-origin")

    def test_unavailable_records(self):
        for role, ref in self.data["support"].items():
            key = ref["id"], ref["revision"]
            raw = self.records.pop(key)
            result = self.evaluate()
            self.assertEqual(result["missing"], [role])
            self.assertEqual(result["status"], "insufficient")
            self.assertNotIn("calculation", result)
            self.records[key] = b"altered"
            with self.assertRaisesRegex(DataError, "support bytes"):
                self.evaluate()
            self.records[key] = raw
        result = self.evaluate(lookup=lambda *args: None)
        self.assertEqual(len(result["unresolved"]), 6)
        self.assertNotIn("calculation", result)
        with self.assertRaisesRegex(DataError, "claim digest"):
            self.evaluate(lookup=lambda *args: b"wrong")

    def test_unsupported_and_censor(self):
        self.data, self.records = challenge("I")
        checks = self.data["checks"]
        for condition, expected in (("unsupported", "unsupported-interpretation"),
                                    ("unresolved", "insufficient"), ("violation", "invalid")):
            checks["continued-risk"] = condition
            result = self.evaluate()
            self.assertEqual(result["status"], expected)
            self.assertNotIn("lower_bound", result)
            self.assertNotIn("calculation", result)
        del checks["continued-risk"]
        with self.assertRaisesRegex(DataError, "/checks"):
            self.evaluate()
        self.data["profile"] = "unknown"
        with self.assertRaises(UnsupportedOperation):
            self.evaluate()

    def test_invalid_even_with_missing_alignment(self):
        self.data["checks"]["alignment"] = "unresolved"
        self.data["stop"]["value"] = q(2) | {"extra": "invalid"}
        with self.assertRaises(DataError):
            self.evaluate()
        self.data["stop"]["value"] = q(1)
        self.data["stop"]["unit"] = "undefined"
        with self.assertRaises(DataError):
            self.evaluate()

    def test_pins(self):
        original = pin(self.data)
        self.data["start"]["value"] = q(12)
        with self.assertRaisesRegex(DataError, "substituted"):
            self.evaluate(expected=original)
        self.units["edges"][1]["offset"] = q(20)
        with self.assertRaisesRegex(DataError, "system digest"):
            self.evaluate()
        self.data["system"] = pin(self.units)
        self.data["time"]["axis"] = "length"
        with self.assertRaisesRegex(DataError, "time coordinate"):
            self.evaluate()
        self.data["definition"] = "f" * 64
        with self.assertRaisesRegex(DataError, "duration revision"):
            self.evaluate()
