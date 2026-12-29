"""Replay the independently written receipt and operation-decision scenarios."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from commons_engine import DataError, digest, encode
from measurement.admission import admit, finish
from measurement.product import inspect
from research.admission_example import ALTERNATE, Clock, grant, request, stamp
from research.ledger import ROOT, rows
from research.limits_example import pin
from research.product_example import feature

H = stamp("10:15:00")


class Admission(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(TemporaryDirectory())
        self.root = Path(tmp)
        self.enterContext(patch("commons_engine.package.datetime", Clock))
        self.enterContext(patch("measurement.admission.datetime", Clock))
        self.enterContext(patch.object(Clock, "instant", stamp("10:30:00")))
        self.args = grant(request(self.root))

    def exercise(self, k):
        Clock.instant = stamp("10:30:00")
        args = dict(self.args, semantics=set(self.args["semantics"]), inputs=list(self.args["inputs"]))
        packages = args["inputs"]
        if k == "inspect":
            view = inspect([replace(p, approval=None) for p in packages], args["key"],
                           args["operation"], semantics=args["semantics"], computations=args["computations"])
            self.assertEqual(view["admission"], "inspection-only")
            self.assertEqual(view["capability"], "features-present")
            return "inspect-only"
        if k == "optional":
            args["semantics"] -= {feature("format-hint")}
        elif k == "meaning":
            args["semantics"] -= {feature("units-rule")}
        elif k in ("undeclared", "script", "gap", "other-receipt"):
            args.update(request(self.root, k))
        elif k in ("compute", "wrong-list"):
            if k == "wrong-list":
                args["semantics"] |= args["computations"]
            args["computations"] = set()
        elif k == "pin":
            packages[0] = replace(packages[0], sha256="0"*64)
        elif k in ("receipt", "association", "self", "stale"):
            # Host omits untrusted or stale receipts before inspection.
            for i in (range(3) if k == "self" else [int(k == "association")]):
                packages[i] = replace(packages[i], approval=None)
        elif k == "conflict":
            args = grant(request(self.root, k))
        elif k == "absent":
            args = request(self.root)
        elif k in ("uncertain", "untrusted"):
            args["trusted"] = None
        elif k == "malformed":
            args = grant(request(self.root), until="2026-02-30T01:00:00Z")
        elif k in ("withdrawn", "denied"):
            args = grant(request(self.root), decision=k)
        elif k == "other-op":
            args["operation"] = "estimate"
        elif k == "other-id":
            args["key"] = ALTERNATE
        elif k == "other-reader":
            args["installed"] = {"derive": dict(pin("local"), revision=2)}
        elif k == "other-use":
            args["use"] = "other"
        elif k == "other-input":
            args["raw"] += b" "
        elif k in ("start", "early", "end"):
            Clock.instant = stamp({"start": "10:00:00", "early": "09:59:59", "end": "11:00:00"}[k])
        elif k == "late":
            # Isolate receipt expiry with a separately extended scientific grant.
            args = grant(request(self.root), until=stamp("13:00:00"))
            start = admit(**args)
            self.assertEqual(start["admission"], "active")
            Clock.instant = stamp("12:00:00")
            done = finish(start, **args)
            self.assertIn("validity", done["issues"][0]["detail"])
            self.assertEqual(done["admission"], "withheld")
            return "withhold"
        elif k in ("past", "mixed", "skew", "past-end", "reuse"):
            args.update(request(self.root, k, stamp("11:00:00") if k == "past-end" else H))
            if k == "reuse":
                self.assertEqual(admit(**args)["admission"], "historical")
                args["replay_at"] = None
            if k == "past":
                self.assertEqual(admit(**grant(request(self.root), decision="withdrawn"))["admission"],
                                 "withheld")
        elif k != "ready":
            self.fail(k)
        try:
            report = admit(**args)
        except DataError:
            if k not in ("script", "pin", "malformed"):
                raise
            return "reject"
        if report["outcome"].startswith("unsupported"):
            self.assertEqual(report["admission"], "withheld")
            return report["outcome"]
        if report["admission"] == "withheld":
            reasons = {item["reason"] for item in report["issues"]}
            expected = {"conflict": "conflicting", "gap": "withheld-lookup",
                        "withdrawn": "withdrawn", "denied": "denied"}
            for cases, why in (("receipt association self stale", "no-receipt"),
                               ("absent uncertain untrusted", "no-trusted-decision"),
                               ("mixed skew reuse", "mode-or-instant"),
                               ("early end past-end", "outside-validity")):
                if k in cases.split():
                    expected[k] = why
            self.assertIn(expected.get(k, "different-scope"), reasons)
            if k == "gap":
                self.assertIsNone(report["lookup"]["value"])
            return "withhold"
        if k == "optional":
            for row in report["inspection"]["dependencies"]:
                spec = row["record"]["entry"]["operations"]["derive"]
                self.assertEqual(spec["optional"], [pin("format-hint")])
        self.assertEqual(finish(report, **args)["admission"], report["admission"])
        return report["admission"]

    def test_independent_scenarios(self):
        path = ROOT / "admission-oracle.psv"
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         "680cce48a5e4e36ea5fb5b4597ca8adea1295041c6af7f91909acd5615d6cac7")
        cases = list(rows(ROOT, path.name, "id change admission reason"))
        self.assertEqual(len({r["id"] for r in cases}), 36)
        for case in cases:
            with self.subTest(case=case["id"], reason=case["reason"]):
                self.assertEqual(self.exercise(case["id"]), case["admission"])

    def test_recheck_scope_and_authority(self):
        start = admit(**self.args)
        for new in (grant(dict(request(self.root), use="another")),
                    grant(request(self.root), review=pin("different")),
                    grant(request(self.root, replay=H))):
            self.assertEqual(admit(**new)["outcome"], "admitted")
            self.assertEqual(finish(start, **new)["issues"][0]["reason"], "changed-during-use")
        self.assertEqual(finish(start, **dict(self.args, trusted=None))["admission"], "withheld")
        with self.assertRaises(DataError):
            finish({"admission": "withheld"}, **self.args)

    def test_host_capability(self):
        self.assertEqual(admit(**dict(self.args, installed={}))["outcome"], "unsupported-interpretation")
        reader = dict(pin("formula-rule"), sha256="0"*64)
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            admit(**dict(self.args, installed={"derive": reader}))

    def test_late_decision_and_replay_shift(self):
        start = admit(**self.args)
        Clock.instant = stamp("11:00:00")
        result = finish(start, **self.args)
        self.assertEqual(result["issues"], [dict(reason="outside-validity")])
        archived = grant(request(self.root, replay=H))
        shifted = grant(request(self.root, replay=stamp("10:15:01")))
        self.assertEqual(finish(admit(**archived), **shifted)["admission"], "withheld")

    def test_receipt_expires_at_decision_instant(self):
        args = grant(request(self.root), until=stamp("13:00:00"))
        start = admit(**args)
        Clock.instant = stamp("11:59:59")

        def cross_boundary(tz):
            Clock.instant = stamp("12:00:00")
            return Clock.now(tz)

        with patch("measurement.admission.datetime") as clock:
            clock.now.side_effect = cross_boundary
            result = finish(start, **args)
        self.assertEqual(result["admission"], "withheld")
        self.assertIn("validity", result["issues"][0]["detail"])

    def test_reader_identity_snapshot(self):
        start = admit(**self.args)
        self.args["installed"]["derive"]["revision"] = 2
        self.assertEqual(digest(encode(start["scope"])), start["scope_sha256"])
        self.assertEqual(finish(start, **self.args)["admission"], "withheld")
