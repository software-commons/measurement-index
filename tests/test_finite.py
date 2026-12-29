import json
import unittest

from commons_engine import DataError, UnsupportedOperation, encode, parse
from measurement import finite
from research.finite_checks import fixture, pin
from research.reference_inputs import examples
from research.ledger import ROOT, rows


def claim(label, revision):
    return (ROOT.parent / f"sces/records/claim/{label}--{revision}.json").read_bytes()


def successor(key):
    doc = parse((ROOT.parent / f"registry/candidates/reference/{key}.json").read_bytes())
    doc["revision"] += 1
    limits = {row["claim"]: row["reason"] for row in rows(
        ROOT, "reference-science.psv", "reference claim revision decision reason")
        if row["reference"] == key and row["decision"] == "narrow"}
    for link in doc["evidence"]:
        link["use"] = limits.get(link["claim"]["id"], link["use"])
    if pin(doc) != finite.DEFINITIONS[key]:
        raise ValueError("different reference")
    return encode(doc)


class FiniteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.references = {k: successor(k) for k in finite.DEFINITIONS}

    def select(self, name):
        self.data, self.record = fixture(name, dict(examples())[name])
        return self.data["input"]

    def evaluate(self, missing=None, corrupt=None, expected=None, resolve=claim):
        def support(key, revision):
            if key == missing:
                return None
            if key == corrupt:
                return b"wrong"
            return self.record if key == self.data["assessment"]["id"] else encode(dict(key=key))

        return finite.evaluate(self.references[self.data["reference"]], encode(self.data),
                               expected or pin(self.data), resolve_claim=resolve, resolve_support=support)

    def test_binding(self):
        for key in ("c1", "p1", "e1", "m1", "q1", "j1"):
            self.select(key)
            self.assertEqual(self.evaluate()["status"], "conditional")
            label = self.data["assessment"]["id"]
            self.assertNotIn("result", self.evaluate(missing=label))
            self.assertNotIn("result", self.evaluate(resolve=lambda *args: None))
            with self.assertRaises(DataError):
                self.evaluate(corrupt=label)
            check = next(iter(self.data["checks"]))
            for state, status in (("violation", "invalid"), ("unresolved", "insufficient"),
                                  ("unsupported", "unsupported-interpretation")):
                self.data["checks"][check] = state
                reply = self.evaluate()
                self.assertEqual(reply["status"], status)
                self.assertNotIn("result", reply)
            self.data["definition"] = "a"*64
            with self.assertRaisesRegex(DataError, "edition"):
                self.evaluate()

    def test_scope(self):
        for field, wrong in (("op", "mean"), ("grain", "group-mean"), ("scale", "ordinal-code"),
                             ("estimator", "jump-average")):
            doc = self.select("q1")["request"]
            doc[field] = wrong
            with self.assertRaises(DataError):
                self.evaluate()
        self.select("m1")
        self.assertNotIn("result", self.evaluate(missing="summary"))
        self.data["profile"] = "future"
        with self.assertRaises(UnsupportedOperation):
            self.evaluate()

    def test_missing_order(self):
        for key in ("j1", "e1"):
            data = self.select(key)
            mapping = data["row"]["panel"] if key == "j1" else data["basis"]
            outputs = []
            for _ in range(2):
                calls = []
                answer = finite.evaluate(self.references[self.data["reference"]],
                                         json.dumps(self.data).encode(), pin(self.data),
                                         resolve_claim=claim,
                                         resolve_support=lambda k, r: calls.append((k, r)))
                self.assertEqual(calls, sorted(set(calls)))
                self.assertEqual(len(answer["missing"]), len(calls))
                outputs.append(encode(answer))
                reverse = dict(reversed(list(mapping.items())))
                mapping.clear()
                mapping.update(reverse)
            self.assertEqual(outputs[0], outputs[1])

    def test_panel(self):
        data = self.select("j1")
        prior = pin(self.data)
        data["use"] = "other"
        with self.assertRaisesRegex(DataError, "different finite"):
            self.evaluate(expected=prior)
        report = self.evaluate()["result"]
        self.assertEqual(report["mismatches"], ["use"])
        self.assertNotIn("value", report)
        data = self.select("j2")
        data["row"]["population"] = data["manual"]["training"]
        self.assertEqual(self.evaluate()["status"], "insufficient")
        data["row"]["panel"]["A"] = data["row"]["panel"]["B"]
        with self.assertRaisesRegex(DataError, "rater identity"):
            self.evaluate()
        data = self.select("j3")
        result = self.evaluate()["result"]
        self.assertEqual(result["positions"], {"A": 0, "B": 2})
        self.assertEqual(result["gaps"]["C"]["status"], "unobserved")
        self.assertEqual(result["status"], "conflict")
        self.assertNotIn("result", self.evaluate(missing="C"))
        data["row"]["ratings"]["C"] = dict(status="unavailable", reason="lost")
        self.assertEqual(self.evaluate()["result"]["gaps"]["C"]["status"], "unavailable")

    def test_population(self):
        data = self.select("p5")
        result = self.evaluate()["result"]
        self.assertEqual(result["included_counts"], [1, 2])
        self.assertEqual(result["sets"]["success"]["pending"], ["b"])
        self.assertNotIn("value", result)
        data["select"] = "other"
        with self.assertRaisesRegex(DataError, "unknown proportion"):
            self.evaluate()
        self.select("c2")
        self.assertEqual(self.evaluate()["result"]["listed"], 1)
        self.select("c4")
        self.assertNotIn("value", self.evaluate()["result"])
        data = self.select("e1")
        events = data["events"]
        events.append(dict(events[0]))
        self.assertEqual(self.evaluate()["result"]["supported_count"], 3)
        events[-1]["time"] = events[1]["time"]
        with self.assertRaisesRegex(DataError, "conflicting event"):
            self.evaluate()
