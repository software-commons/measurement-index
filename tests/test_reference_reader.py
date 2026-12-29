"""Boundary tests with stipulated admission reports. Real receipt checks live in test_admission."""

from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from commons_engine import DataError, UnsupportedOperation, digest, encode, parse
from measurement import reference_reader as reader
from research.finite_checks import fixture
from research.reference_inputs import examples
from test_finite import claim, successor


class Reader(unittest.TestCase):
    def setUp(self):
        packet, self.record = fixture("c1", dict(examples())["c1"])
        self.raw = encode(packet)
        definition = successor("eligible-count")
        self.body = dict(kind="reference", definition=definition.decode(),
                         selector="ref/eligible-count", sha256=digest(definition))
        evidence = {}
        for link in parse(definition)["evidence"]:
            ref = link["claim"]
            name, revision = ref["id"], ref["revision"]
            evidence[f"sces/records/claim/{name}--{revision}.json"] = claim(name, revision).decode()
        rows = [dict(id=key, record=dict(entry=dict(kind=kind), body=body))
                for key, kind, body in (("target", "reference", self.body),
                                        ("spec", "specification", dict(evidence=evidence)))]
        self.report = dict(outcome="admitted", admission="active", scope_sha256="scope",
                           replay_at=None, decision="decision",
                           scope=dict(inputs=digest(self.raw)), inspection=dict(dependencies=rows))
        self.source = SimpleNamespace(owner=reader.OWNER)
        self.refresh = Mock(return_value=(self.source, {}))
        self.support = Mock(return_value=self.record)
        self.admit = self.enterContext(patch.object(reader.admission, "admit", return_value=self.report))

    def read(self, operation=reader.CALCULATE):
        return reader.read("target", operation, self.raw, refresh=self.refresh, resolve_support=self.support)

    def test_valid(self):
        answer = self.read()
        self.assertEqual(answer["result"]["status"], "conditional")
        self.assertEqual(self.refresh.call_count, 2)
        self.assertEqual(self.admit.call_count, 2)

    def test_stop_before_support(self):
        self.admit.return_value = dict(outcome="unauthorized")
        self.assertIsNone(self.read()["result"])
        self.support.assert_not_called()
        self.refresh.assert_called_once()

    def test_no_provisional_leak(self):
        for end in (dict(outcome="unauthorized"), dict(self.report, scope_sha256="other"),
                    DataError("stale")):
            self.admit.side_effect = [self.report, end]
            answer = self.read()
            self.assertIsNone(answer["result"])
            self.assertEqual(answer["end"]["outcome"], "unauthorized")
        self.assertEqual(self.support.call_count, 3)

    def test_wrong_route(self):
        with self.assertRaises(UnsupportedOperation):
            self.read("inspect")
        self.source.owner = "example"
        with self.assertRaises(DataError):
            self.read()
        self.admit.assert_not_called()

    def test_substitution(self):
        original = self.raw
        self.raw += b" "
        with self.assertRaises(DataError):
            self.read()
        self.raw = original
        self.body["selector"] = "ref/proportion"
        with self.assertRaisesRegex(DataError, "wrong method"):
            self.read()
