"""Simulated host only. No Measurement release receipt."""

import unittest
from unittest.mock import patch

from commons_engine import Approval, DataError, Engine, digest, encode, parse
from measurement import recorded
from research.admission_example import Clock, stamp
from research.common_example import example


class Recorded(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch("commons_engine.package.datetime", Clock))
        self.enterContext(patch("measurement.recorded.datetime", Clock))
        self.enterContext(patch.object(Clock, "instant", stamp("10:30:00")))
        self.raw = encode(dict(id="b"))
        self.window = {"from": stamp("10:00:00"), "until": stamp("11:00:00")}

    def host(self, status="supported", at=None):
        doc = example()
        doc["evidence"]["fixture"]["status"] = status
        receipt = encode(dict(status="approved", engine="1.1.1", dataset=doc["dataset"],
                              edition=doc["edition"], document=digest(encode(doc)),
                              policy="1"*64, report="2"*64, review="3"*64,
                              evidence=digest(encode(doc["evidence"])), **self.window))
        engine = Engine(doc, approval=Approval(receipt, expected_sha256=digest(receipt), replay_at=at))
        state = engine, "5"*64, recorded.RECORDED, None, None
        start = self.read(state, at=at)["start"]
        self.assertEqual(start["reason"], "no-trusted-decision")
        decision = encode(dict(profile=recorded.PROFILE, scope=start["scope_sha256"],
                               decision="approved", review=dict(id="fixture/test", revision=1,
                                                               sha256="4"*64), **self.window))
        return engine, "5"*64, recorded.RECORDED, decision, digest(decision)

    def read(self, state, end=None, at=None, purpose="test"):
        states = iter([state, end or state])
        return recorded.read("read", self.raw, purpose=purpose, refresh=lambda: next(states), replay_at=at)

    def test_modes(self):
        for at, status in ((None, "qualified"), (stamp("10:15:00"), "historical")):
            state = self.host(at=at)
            report = self.read(state, at=at)
            self.assertEqual(report["admission"], status)
            self.assertEqual(report["result"]["value"]["id"], "b")
            self.assertEqual(self.read(state, at=stamp("10:20:00"))["start"]["reason"], "mode-or-instant")

    def test_choice_and_unknown_never_admitted(self):
        original = self.host()
        for basis in (None, "", False, "allocation-choice", "prerequisite-choice", "routing-choice"):
            changed = *original[:2], basis, *original[3:]
            for report in (self.read(changed), self.read(original, changed)):
                self.assertIsNone(report["result"])
                self.assertEqual(report["admission"], "withheld")
                failed = report.get("end", report["start"])
                self.assertEqual(failed["assessed_basis"], basis or "unknown")

    def test_evidence_and_revocation(self):
        for status in ("policy", "conflicting", "insufficient", "withdrawn", "provisional"):
            self.assertIsNone(self.read(self.host(status))["result"])
        original = self.host()
        self.assertIsNone(self.read(original, (*original[:4], None))["result"])
        self.assertIsNone(self.read(original, (original[0], "6"*64, *original[2:]))["result"])
        self.assertIsNone(self.read(original, self.host("policy"))["result"])
        self.assertEqual(self.read(original, purpose="different")["start"]["reason"], "different-scope")
        self.raw = encode(dict(id="a"))
        self.assertEqual(self.read(original)["start"]["reason"], "different-scope")

    def test_invalid_bytes(self):
        state = self.host()
        self.raw += b" "
        with self.assertRaises(DataError):
            self.read(state)

    def test_changed_decision_and_interval(self):
        state = self.host()
        for changes, reason in ((dict(decision="withdrawn"), "withdrawn"),
                                (dict(until=stamp("10:30:00")), "outside-validity"),
                                (dict(until=stamp("10:59:00")), "changed-during-use")):
            raw = encode(parse(state[3]) | changes)
            answer = self.read(state, (*state[:3], raw, digest(raw)))
            self.assertEqual(answer["reason"], reason)
            self.assertIsNone(answer["result"])

    def test_foreign_trace(self):
        state = self.host()
        original = Engine.run

        def extra(engine, name, **args):
            response = original(engine, name, **args)
            response["trace"].append(dict(identity={"dataset": "untrusted"}))
            return response

        with patch.object(Engine, "run", extra):
            answer = self.read(state)
        self.assertIsNone(answer["result"])
        self.assertEqual(answer["reason"], "outside-local-scope")
