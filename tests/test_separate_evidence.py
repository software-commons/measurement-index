from copy import deepcopy
import unittest
from unittest.mock import patch

from commons_engine import Approval, DataError, Engine, encode
from research import separate_evidence as se
from research.admission_example import Clock, stamp


class SeparateEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = se.replay()

    def test_interventions(self):
        self.assertEqual(se.pin(self.cases), "e9a44d86d02a55568e3fc5ce1d172e9830207b28e50c91ea5dfeeadcc0d7428f")
        self.assertEqual(len(self.cases), 49)
        for name in se.CASES:
            baseline = self.cases[name + "/baseline"]
            original = baseline["request"]["document"]
            self.assertEqual(len(original["evidence"]), 23)
            for variant in se.VARIANTS:
                case = self.cases[name + "/" + variant]
                actual = case["result"]
                request = case["request"]
                doc = deepcopy(request["document"])
                self.assertEqual(actual["identity"]["sha256"], se.pin(doc))
                self.assertIsNone(actual["identity"]["approval"])
                trace, = actual["trace"]
                self.assertEqual(trace["identity"], actual["identity"])
                for label, entry in trace["evidence"].items():
                    self.assertEqual(entry, doc["evidence"][label])
                if variant == "reversed":
                    self.assertEqual(doc["source"], se.pin(doc["records"]))
                    doc["records"].reverse()
                    doc["source"] = se.pin(doc["records"])
                elif variant != "baseline":
                    key = request["target"]
                    expected = "conflicting" if variant == "conflicting" else "withdrawn"
                    self.assertEqual(doc["evidence"][key]["status"], expected)
                    doc["evidence"][key]["status"] = "supported"
                self.assertEqual(doc, original)
                if variant in ("conflicting", "withdrawn"):
                    self.assertEqual(set(trace["evidence"]), {"operation-" + name})
                    self.assertEqual(actual["status"], "conflicting" if variant == "conflicting" else "unresolved")
                    self.assertIsNone(actual["value"])

    def test_reordered_input(self):
        for name in se.CASES:
            a, b = [self.cases[name + "/" + v]["result"] for v in ("baseline", "reversed")]
            self.assertNotEqual(a["identity"]["sha256"], b["identity"]["sha256"])
            for key in ("status", "value", "unknown", "input_sha256", "operation_sha256", "explanation"):
                self.assertEqual(encode(a[key]), encode(b[key]))
            self.assertEqual(a["trace"][0]["evidence"], b["trace"][0]["evidence"])

    def test_record_and_fact_gating(self):
        for name in se.CASES:
            for variant in ("record", "fact", "link"):
                row = self.cases[name + "/" + variant]
                result = row["result"]
                used = row["request"]["target"] in result["trace"][0]["evidence"]
                expected = (variant == "record" or
                            variant == "fact" and name in ("read", "fields", "select", "check") or
                            variant == "link" and name in ("read", "direct", "closure"))
                self.assertEqual(used, expected)
                if used:
                    self.assertEqual(result["status"], "unresolved")
                else:
                    baseline = self.cases[name + "/baseline"]["result"]
                    for key in ("status", "unknown", "value"):
                        self.assertEqual(encode(result[key]), encode(baseline[key]))
        for variant in ("record", "fact"):
            self.assertIsNone(self.cases["check/" + variant]["result"]["value"])
            self.assertEqual(self.cases["select/" + variant]["result"]["value"],
                             dict(matched=["a"], excluded=["b"], unresolved=["c", "d"]))
        fields = self.cases["fields/fact"]
        self.assertEqual(fields["order"], ["shared", "revision"])
        self.assertIs(fields["result"]["value"]["shared"]["equal"], True)
        self.assertIsNone(fields["result"]["value"]["revision"]["equal"])

    def test_original_observations_are_not_authorization(self):
        r = self.cases["read/fact"]["result"]
        self.assertEqual(r["value"]["facts"]["revision"]["value"], 1)
        self.assertEqual(r["unknown"], [dict(id="b", field="revision")])
        self.assertEqual(r["status"], "unresolved")
        for name in ("direct", "closure"):
            result = self.cases[name + "/link"]["result"]
            self.assertEqual(result["value"], self.cases[name + "/baseline"]["result"]["value"])
            self.assertEqual(result["status"], "unresolved")
            self.assertEqual(result["unknown"], [])
            states = result["trace"][0]["evidence"].values()
            self.assertEqual(sum(entry["status"] == "withdrawn" for entry in states), 1)


class SyntheticReceipts(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch("commons_engine.package.datetime", Clock))
        self.enterContext(patch.object(Clock, "instant", stamp("10:00:00")))
        self.doc = se.document()
        self.receipt = dict(dataset=self.doc["dataset"], edition=self.doc["edition"],
                            status="approved", document=se.pin(self.doc), engine="1.1.1",
                            policy="1"*64, report="2"*64, review="3"*64,
                            evidence=se.pin(self.doc["evidence"]), until=stamp("11:00:00"))
        self.receipt["from"] = stamp("10:00:00")
        self.trusted = se.pin(self.receipt)

    def open(self, doc, replay_at=None):
        grant = Approval(encode(self.receipt), expected_sha256=self.trusted, replay_at=replay_at)
        return Engine(doc, sha256=se.pin(doc), approval=grant)

    def test_same_edition_substitution(self):
        for variant in ("reversed", "record", "fact", "link", "withdrawn"):
            with self.assertRaisesRegex(DataError, "does not cover"):
                self.open(se.request("read", variant)["document"])
        self.receipt["evidence"] = "f"*64
        self.trusted = se.pin(self.receipt)
        with self.assertRaisesRegex(DataError, "does not cover"):
            self.open(self.doc)

    def test_host_must_refresh_trust(self):
        # A cached engine does not consult a host's updated trust inventory.
        cached = self.open(self.doc)
        provisional = cached.run("check", id="a", minimum=2)
        self.assertEqual(provisional["status"], "qualified")
        self.trusted = None
        self.assertEqual(cached.run("check", id="a", minimum=2), provisional)
        with self.assertRaisesRegex(DataError, "untrusted release receipt"):
            self.open(self.doc)
        unapproved = Engine(self.doc, sha256=se.pin(self.doc)).run("check", id="a", minimum=2)
        self.assertEqual(unapproved["status"], "unqualified")
        self.assertIsNone(unapproved["identity"]["approval"])

    def test_half_open_interval_at_use(self):
        Clock.instant = stamp("09:59:59")
        with self.assertRaisesRegex(DataError, "validity interval"):
            self.open(self.doc)
        Clock.instant = stamp("10:00:00")
        current = self.open(self.doc)
        history = self.open(self.doc, replay_at=stamp("10:00:00"))
        Clock.instant = stamp("10:59:59")
        for name, (args, *_) in se.CASES.items():
            self.assertEqual(current.run(name, **args)["identity"]["approval"]["receipt"], self.trusted)
        Clock.instant = stamp("11:00:00")
        for name, (args, *_) in se.CASES.items():
            with self.assertRaisesRegex(DataError, "validity interval"):
                current.run(name, **args)
            historical = history.run(name, **args)
            self.assertEqual(historical["status"], "unresolved" if name == "select" else "historical")
            self.assertEqual(historical["identity"]["approval"]["replay_at"], "2026-01-01T10:00:00+00:00")
        with self.assertRaisesRegex(DataError, "validity interval"):
            self.open(self.doc, replay_at=stamp("11:00:00"))
