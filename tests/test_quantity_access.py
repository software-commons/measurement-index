from dataclasses import replace
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from commons_engine import Approval, DataError, digest, encode
from measurement.quantity_access import PROFILE, reviewed_derive
from research.limits_example import pin, q
from research.product_example import (SEMANTICS, COMPUTATIONS, PROGRAM, example,
                                      edge, external, project, write)

START = "2000-01-01T00:00:00Z"
END = "9999-01-01T00:00:00Z"


class Access(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.raw = encode({axis + "-" + label: dict(type=axis, unit=axis, value=q(value))
                           for axis, n in (("x", 8), ("y", 2))
                           for label, value in (("value", n), ("low", 0), ("high", 10))})

    def package(self, dataset, parent=None, status="supported", replay=None, lookup="supported",
                extra_basis=False):
        profile, bodies = example(parent, dataset)
        if extra_basis:
            profile["records"][PROGRAM]["links"].append(dict(edge(PROGRAM, "formula"), dependency=False))
        doc, files = project(dataset, profile, bodies)
        doc["evidence"]["fixture"]["status"] = status
        doc["evidence"]["operation"] = dict(doc["evidence"]["fixture"], status=lookup)
        doc["rules"]["operations"]["lookup"]["evidence"] = ["operation"]
        source = write(self.root, dataset, doc, files)
        receipt = dict(status="approved", engine="1.1.1", dataset=dataset, edition=doc["edition"],
                       document=source.sha256, policy="1"*64, report="2"*64, review="3"*64,
                       until=END, evidence=digest(encode(doc["evidence"])))
        raw = encode(dict(receipt, **{"from": START}))
        return replace(source, approval=Approval(raw, expected_sha256=digest(raw), replay_at=replay))

    def args(self, status="supported", replay=None, lookup="supported"):
        base = self.package("base", status=status, replay=replay, lookup=lookup)
        downstream = self.package("other", external(base, "base"), replay=replay)
        return dict(inputs=[base, downstream], key=PROGRAM, raw=self.raw, use="fixture",
                    reader=pin("installed"), semantics=SEMANTICS, computations=COMPUTATIONS,
                    replay_at=replay)

    def scoped(self, args, **changes):
        draft = reviewed_derive(**args)
        self.assertEqual(draft["outcome"], "unauthorized")
        self.assertNotIn("calculation", draft)
        doc = dict(profile=PROFILE, scope=draft["scope_sha256"], decision="approved",
                   review=pin("synthetic-review"), until=END)
        doc["from"] = START
        doc.update(changes)
        raw = encode(doc)
        return dict(args, decision=raw, trusted=digest(raw))

    def deny(self, args, reason):
        with patch("measurement.quantity_access.derive", side_effect=AssertionError):
            r = reviewed_derive(**args)
        self.assertEqual(r["outcome"], "unauthorized")
        self.assertIn(reason, [item["reason"] for item in r["issues"]])
        self.assertNotIn("calculation", r)

    def test_scope(self):
        args = self.scoped(self.args())
        r = reviewed_derive(**args)
        self.assertEqual(r["admission"], "reviewed-use")
        self.assertEqual(r["calculation"]["value"], dict(numerator="1", denominator="2"))
        self.assertEqual(r["calculation"]["authority"], "conditional")
        self.assertEqual(r["scope"]["bindings"], r["calculation"]["bindings"])
        for change in [dict(use="different"), dict(reader=pin("another")), dict(raw=self.raw+b" ")]:
            self.deny(dict(args, **change), "different-scope")
        for trust in [None, "0"*64]:
            self.deny(dict(args, trusted=trust), "no-trusted-decision")
        for status in ("withdrawn", "denied"):
            self.deny(self.scoped(self.args(), decision=status), status)

    def test_reader_identity_snapshot(self):
        args = self.scoped(self.args())
        result = reviewed_derive(**args)
        args["reader"]["revision"] = 2
        self.assertEqual(digest(encode(result["scope"])), result["scope_sha256"])
        self.deny(args, "different-scope")

    def test_receipt_expires_at_final_decision_instant(self):
        args = self.scoped(self.args(), until="9999-02-01T00:00:00Z")
        times = iter(("9998-12-31T23:59:59Z", END))
        with patch("commons_engine.package.datetime", wraps=datetime) as engine, \
                patch("measurement.quantity_access.datetime", wraps=datetime) as reader:
            engine.now.return_value = datetime.fromisoformat(START)

            def next_instant(tz):
                engine.now.return_value = datetime.fromisoformat(next(times))
                return engine.now.return_value

            reader.now.side_effect = next_instant
            with self.assertRaisesRegex(DataError, "validity"):
                reviewed_derive(**args)
            self.assertEqual(reader.now.call_count, 2)

    def test_evidence(self):
        for status in ("provisional", "withdrawn", "conflicting", "insufficient", "refuted"):
            expected = {"provisional": "unqualified", "conflicting": "conflicting"}
            self.deny(self.scoped(self.args(status)), expected.get(status, "unresolved"))
        args = self.args()
        args["inputs"][0] = replace(args["inputs"][0], approval=None)
        self.deny(self.scoped(args), "no-receipt")
        for status in ("withdrawn", "conflicting"):
            self.deny(self.args(lookup=status), "withheld-lookup")

    def test_mode(self):
        active = self.scoped(self.args())
        replay = dict(active, **self.args(replay=START))
        result = reviewed_derive(**replay)
        self.assertEqual(result["admission"], "historical")
        self.assertEqual(result["calculation"], reviewed_derive(**active)["calculation"])
        self.deny(dict(replay, replay_at=None), "mode-or-instant")
        self.deny(dict(active, replay_at=START), "mode-or-instant")
        self.deny(dict(replay, replay_at="2001-01-01T00:00:00Z"), "mode-or-instant")
        self.deny(self.scoped(self.args(replay="2001-01-01T00:00:00Z"),
                              until="2001-01-01T00:00:00Z"), "outside-validity")
        with self.assertRaises(DataError):
            reviewed_derive(**dict(active, replay_at="2000-02-30T00:00:00Z"))

    def test_expiry_during_calculation(self):
        end = "2030-01-01T00:00:00Z"
        args = self.scoped(self.args(), until=end)
        with patch("measurement.quantity_access.datetime", wraps=datetime) as clock:
            clock.now.side_effect = [datetime.fromisoformat(v) for v in (START, end)]
            result = reviewed_derive(**args)
        self.assertEqual(result["issues"], [dict(reason="outside-validity")])
        self.assertNotIn("calculation", result)

    def test_inconsistent_reader_identity(self):
        args = self.args()
        args["reader"] = dict(pin("formula-rule"), sha256="0"*64)
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            reviewed_derive(**args)

    def test_capabilities(self):
        args = self.args()
        args["inputs"][1] = self.package("other", external(args["inputs"][0], "base"), extra_basis=True)
        self.assertEqual(reviewed_derive(**args)["outcome"], "unsupported-interpretation")
        for key, expected in [("semantics", "unsupported-interpretation"),
                              ("computations", "unsupported-computation")]:
            args = self.scoped(self.args())
            args[key] = []
            r = reviewed_derive(**args)
            self.assertEqual(r["outcome"], expected)
            self.assertNotIn("calculation", r)
