from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research import reader_replay as rr


class Replay(unittest.TestCase):
    def test_no_unpinned_executable(self):
        import measurement
        self.assertIsNotNone(measurement.__loader__)
        with TemporaryDirectory() as name:
            file = Path(name) / "kit.zip"
            file.write_bytes(b"another reader")
            with self.assertRaisesRegex(ValueError, "different input"):
                rr.verified(file, rr.READER)
            with self.assertRaisesRegex(ValueError, "outside kit"):
                rr.imports(file)

    def test_unmatched_and_alias(self):
        for group in [
            {"sample": {"controls": {"x": {"matched": False}}}},
            {"sample": {"controls": {"challenge/x": {"matched": True}}},
             "adverse": {"controls": {"x": {"matched": True}}}},
        ]:
            with self.assertRaisesRegex(ValueError, "unmatched case"):
                rr.receipts(group)

    def test_required_control(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            rr.controls({}, {}, {}, {})

    def test_transfer_requires_unchanged_method(self):
        claim = dict(id="example", revision=1)
        old = dict(method="recorded", revision=1, evidence=[dict(claim=claim, use="all")])
        new = dict(method="recorded", revision=2, evidence=[dict(claim=claim, use="limited")])
        path = "sces/records/claim/example--1.json"
        item = dict(decision="narrow", reason="limited", use="limited",
                    prior_definition=rr.pin(old), definition=rr.pin(new))
        result = rr.transition(old, new, {path: item})
        self.assertEqual(result["uses"][path]["decision"], "narrow")
        for change in (dict(method="modeled"), dict(revision=3), dict(extra=True)):
            variant = dict(new, **change)
            with self.assertRaisesRegex(ValueError, "changed method"):
                rr.transition(old, variant, {path: dict(item, definition=rr.pin(variant))})
        for change in (dict(decision="accept"), dict(reason="all"), dict(prior_definition="")):
            with self.assertRaisesRegex(ValueError, "different evidence use"):
                rr.transition(old, new, {path: dict(item, **change)})
        altered = deepcopy(new)
        altered["evidence"][0]["claim"]["revision"] += 1
        with self.assertRaisesRegex(ValueError, "different evidence identity"):
            rr.transition(old, altered, {path: item})

    def test_local_only_cases_never_supply_claims(self):
        bindings = {"path": {"uses": [{"control": "s01"}]}}
        with self.assertRaisesRegex(ValueError, "acquired a claim"):
            rr.transfers({"specification": {"bindings": bindings}}, ["s01"])
