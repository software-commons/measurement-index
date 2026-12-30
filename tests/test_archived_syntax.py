"""Closed synthetic trust snapshots only. No current or historical real grants."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator
from commons_engine import DataError, digest, encode
from measurement.admission import admit
from research.admission_example import Clock, grant, request, stamp
from research.product_example import PROGRAM, entry, example


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "schemas/domain/rational.schema.json"
CITATION = dict(owner="software-commons/measurement-index", location=SCHEMA,
                edition="b41ef70e6d8151673064906930b6ec6e41892b85",
                sha256="73d5b75d79d9aaaa57eaa0865052bddc09e0971b4dc594e0ce2f188a5683f469")
FRAME = dict(origin="toy/enumeration/1", members=["a", "b", "c"])
RAW = encode(["c", "a"])
LOCAL = dict(owner="toy", dataset="enumeration", edition="1", target="frame",
             revision=1, digest=digest(encode(FRAME)))
SHARED = dict(LOCAL, owner="archive", dataset="shared-frame")
ANSWER = dict(numerator="2", denominator="3")


def definition(address):
    # The method consumes a roster whose derivation in turn requires an exact frame.
    return dict(owner="toy", profile="toy/share/1", revision=1, rule="distinct-members/1",
                implementation="toy/fraction/1", syntax=CITATION.copy(),
                dependencies={"share": ["roster"], "roster": [dict(address)]})


def scope(doc, raw):
    return digest(encode(dict(definition=doc, use="stipulated-share", input=digest(raw))))


def snapshot(address):
    # Host-side stipulations derived from fixed inputs, never from application declarations.
    return dict(mandate="toy", decision=scope(definition(address), RAW),
                verification=digest(encode(ANSWER)), conformance=CITATION["sha256"],
                local=deepcopy(FRAME) if address == LOCAL else None,
                imported=deepcopy(FRAME) if address == SHARED else None,
                external_receipt=None, external_science=None,
                start=100, until=200)


def native(doc, raw, host, at):
    # A bounded outside owner. No product/1 admission or claim of Commons approval.
    trace = dict(scope=scope(doc, raw), citation=doc["syntax"], edges=doc["dependencies"])

    def stop(reason):
        return dict(trace, withheld=reason)

    if doc not in (definition(LOCAL), definition(SHARED)):
        return stop("unreviewed definition")
    if (host["decision"] != trace["scope"] or host["mandate"] != doc["owner"]
            or not host["start"] <= at < host["until"]):
        return stop("no current local decision")
    schema = (ROOT / SCHEMA).read_bytes()
    if not host["conformance"] == sha256(schema).hexdigest() == CITATION["sha256"]:
        return stop("unverified syntax")
    address, = doc["dependencies"]["roster"]
    if address == SHARED:
        if host["external_receipt"] != SHARED:
            return stop("no current external receipt")
        if host["external_science"] != SHARED:
            return stop("stale external premise")
    frame = host["imported"] if address == SHARED else host["local"]
    if digest(encode(frame)) != address["digest"]:
        return stop("missing or changed evidence")
    members, selected = set(frame["members"]), set(json.loads(raw))
    if not selected <= members or not members:
        return stop("invalid frame")
    ratio = Fraction(len(selected), len(members))
    result = dict(numerator=str(ratio.numerator), denominator=str(ratio.denominator))
    Draft202012Validator(json.loads(schema)).validate(result)
    if digest(encode(result)) != host["verification"]:
        return stop("unverified result")
    return dict(trace, local_result=result, origin=frame["origin"])


class ArchivedSyntax(unittest.TestCase):
    def test_local_only(self):
        doc, trust = definition(LOCAL), snapshot(LOCAL)
        first = native(doc, RAW, trust, 100)
        self.assertEqual(first["local_result"], ANSWER)
        self.assertEqual(first["origin"], FRAME["origin"])
        self.assertEqual(first["citation"], CITATION)
        for instant in (99, 200):
            self.assertEqual(native(doc, RAW, trust, instant)["withheld"], "no current local decision")
        for key in ("decision", "local", "mandate", "verification", "conformance"):
            final = native(doc, RAW, dict(trust, **{key: None}), 199)
            self.assertIn("withheld", final)
            self.assertNotIn("local_result", final)
        self.assertIn("withheld", native(doc, RAW + b" ", trust, 101))
        for k in ("owner", "rule", "implementation", "revision", "profile", "syntax"):
            self.assertIn("withheld", native(dict(doc, **{k: "changed"}), RAW, trust, 101))

    def test_shared_origin(self):
        doc, trust = definition(SHARED), snapshot(SHARED)
        blocked = native(doc, RAW, trust, 100)
        self.assertEqual(blocked["withheld"], "no current external receipt")
        self.assertEqual(blocked["edges"]["roster"], [SHARED])
        self.assertEqual(SHARED["digest"], LOCAL["digest"])
        renewed = dict(trust, external_receipt=SHARED)
        self.assertEqual(native(doc, RAW, renewed, 100)["withheld"], "stale external premise")
        current = dict(renewed, external_science=SHARED)
        self.assertEqual(native(doc, RAW, current, 100)["local_result"], ANSWER)
        self.assertNotIn("local_result", native(doc, RAW, renewed, 101))
        for edges in ({}, {"share": ["roster"]}, {"association": [SHARED]},
                      {"share": ["wrapper"], "wrapper": [SHARED]}):
            self.assertIn("withheld", native(dict(doc, dependencies=edges), RAW, trust, 100))
        self.assertIn("withheld", native(definition(LOCAL), RAW, trust, 100))
        changed_origin = dict(snapshot(LOCAL), local=dict(FRAME, origin="undisclosed"))
        self.assertIn("withheld", native(definition(LOCAL), RAW, changed_origin, 100))

    def test_product_still_requires_foundation_receipt(self):
        def interface(parent, owner):
            profile, bodies = example(parent, owner)
            if parent:
                bodies[PROGRAM] = {"meaning": "local"}
                profile["records"][PROGRAM] = entry("formula", bodies[PROGRAM])
            return profile, bodies

        root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("commons_engine.package.datetime", Clock))
        self.enterContext(patch("measurement.admission.datetime", Clock))
        self.enterContext(patch.object(Clock, "instant", stamp("10:30:00")))
        with patch("research.admission_example.example", interface):
            args = request(root)
        args["inputs"][0] = replace(args["inputs"][0], approval=None)
        reviewed = grant(args)
        report = admit(**reviewed)
        self.assertEqual(report["inspection"]["capability"], "features-present")
        self.assertEqual([r["owner"] for r in report["inspection"]["dependencies"]], ["consumer"])
        self.assertEqual(report["issues"], [dict(document=args["inputs"][0].sha256,
                                                reason="no-receipt")])
        self.assertEqual(report["admission"], "withheld")
        with self.assertRaises(DataError):
            admit(**dict(reviewed, inputs=args["inputs"][1:]))
