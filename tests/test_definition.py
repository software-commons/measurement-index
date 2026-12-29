from copy import deepcopy
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode, parse

from measurement.definition import inspect
from research.reference_inventory import ROOT, inventory, check_premises


class Definitions(unittest.TestCase):
    def setUp(self):
        self.doc = parse((ROOT / "registry/candidates/reference/duration.json").read_bytes())
        self.claim = encode(dict(kind="claim", id="basis", revision=2, statement="test"))
        self.doc.update(owner="example.org", namespace="new", id="crossing",
                        operations=["unfamiliar"],
                        evidence=[dict(claim=dict(id="basis", revision=2, sha256=digest(self.claim)),
                                       use="hypothetical input")])

    def read(self, **options):
        raw = encode(self.doc)
        args = dict(owner="example.org", namespace="new", resolve=lambda k, r: self.claim)
        args.update(options)
        return inspect(raw, digest(raw), **args)

    def test_scoped_inventory(self):
        rows = inventory()
        self.assertEqual(len(rows), 7)
        self.assertEqual(len({r["sha256"] for r in rows.values()}), 7)
        self.assertEqual({r["admission"] for r in rows.values()}, {"inspection-only"})

    def test_new_owner_unknown_operation(self):
        report = self.read()
        self.assertEqual(report["definition"], self.doc)
        self.assertEqual(report["evidence"], "bytes-matched")
        self.assertEqual(report["admission"], "inspection-only")
        self.assertEqual(report["interpretation"], "not-assessed")
        self.assertEqual(report["execution"], "not-requested")
        with self.assertRaisesRegex(DataError, "authority"):
            self.read(namespace="reference")
        with self.assertRaisesRegex(DataError, "authority"):
            self.read(owner="other")

    def test_exact_reference_eligibility(self):
        refs = {"case": self.doc}
        exact = ("claim", "basis", 2)
        other = ("claim", "basis", 1)
        dates = [dict(claim=exact, pending=False)]
        self.assertEqual(check_premises(refs, [exact], dates), {"case": [exact]})
        with self.assertRaisesRegex(ValueError, "ineligible reference evidence"):
            check_premises(refs, [other], dates)
        for issue in [[], [dict(claim=other, pending=False)], [dict(claim=exact, pending=True)]]:
            with self.assertRaisesRegex(ValueError, "out-of-frame"):
                check_premises(refs, [exact], issue)
        with self.assertRaisesRegex(ValueError, "ineligible reference evidence"):
            check_premises({"case": dict(evidence=[])}, [exact], dates)

    def test_missing_and_mismatched_claim(self):
        report = self.read(resolve=lambda k, r: None)
        self.assertEqual(report["unresolved"], [self.doc["evidence"][0]["claim"]])
        self.assertEqual(report["evidence"], "unresolved")
        with self.assertRaisesRegex(DataError, "claim digest"):
            self.read(resolve=lambda k, r: self.claim + b" ")
        self.claim = encode(dict(kind="claim", id="other", revision=2))
        self.doc["evidence"][0]["claim"]["sha256"] = digest(self.claim)
        with self.assertRaisesRegex(DataError, "claim identity"):
            self.read()

    def test_invalid_and_unsupported(self):
        original = deepcopy(self.doc)
        for change in (dict(revision=True), dict(scope=" "), dict(parameters={}),
                       dict(operations=["a", "a"]), dict(evidence=original["evidence"]*2),
                       dict(execute="code"), dict(parameters={"clock": 3})):
            self.doc = dict(original, **change)
            with self.subTest(change=change), self.assertRaises(DataError) as raised:
                self.read()
            self.assertIs(type(raised.exception), DataError)
        for change in (dict(profile="other"), dict(operations=["x"]*65), dict(method="é"*513)):
            self.doc = dict(original, **change)
            with self.assertRaises(UnsupportedOperation):
                self.read()
        with self.assertRaisesRegex(DataError, "digest"):
            inspect(encode(original), "0"*64, owner="example.org", namespace="new", resolve=None)
