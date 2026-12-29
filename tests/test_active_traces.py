from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from commons_engine import digest, encode
from research import active_traces as trace


class ActiveTraces(unittest.TestCase):
    def test_same_revision_different_text(self):
        path = "sces/records/claim/a--2.json"
        claim = dict(id="a", revision=2, supported=True)
        raw = encode(claim)
        spec = dict(evidence={path: raw.decode()}, bindings={path: {}})
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / path).parent.mkdir(parents=True)
            (root / path).write_bytes(raw)
            self.assertEqual(trace.texts(root, spec, [dict(claim=claim)]), {path: digest(raw)})
            with self.assertRaisesRegex(ValueError, "claim text"):
                trace.texts(root, spec, [dict(claim=dict(claim, supported=1))])
            (root / path).write_bytes(raw + b" ")
            with self.assertRaisesRegex(ValueError, "registry drift"):
                trace.texts(root, spec, [dict(claim=claim)])

    def test_selection_receipts(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            choice = dict(release="mi-test", dataset="measurement-index")
            out = root / "sces/releases/mi-test"
            out.mkdir(parents=True)
            pointer = root / trace.SELECTION
            pointer.write_bytes(encode(choice))
            claims = out / "claims.json"
            claims.write_bytes(encode([]))
            report = dict(choice, repository=trace.REPOSITORY, policy_sha256=trace.BUNDLE,
                          selection_sha256=digest(pointer.read_bytes()), synthetic=False,
                          outcome="structure-and-recorded-review-qualified",
                          artifacts=[dict(path="sces/releases/mi-test/claims.json",
                                          sha256=digest(claims.read_bytes()))])
            raw = encode(report)
            (out / "qualification.json").write_bytes(raw)
            pin = digest(raw)
            self.assertEqual(trace.active(root, pin), (report, []))
            with self.assertRaisesRegex(ValueError, "report digest"):
                trace.active(root, "0" * 64)
            claims.write_bytes(encode([{}]))
            with self.assertRaisesRegex(ValueError, "claim artifact"):
                trace.active(root, pin)
            pointer.write_bytes(encode(dict(choice, dataset="other")))
            with self.assertRaisesRegex(ValueError, "selection mismatch"):
                trace.active(root, pin)
            pointer.write_bytes(encode(choice))
            advisory = root / "sces/advisories/mi-test.json"
            advisory.parent.mkdir()
            advisory.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "withdrawn"):
                trace.active(root, pin)

    def test_claim_and_field_identity(self):
        policy = trace.scoped.base.POLICY
        ref = dict(kind="claim", id="a", revision=2)
        report = dict(claims=[ref])
        rows = [dict(claim=ref)]
        evidence = {policy: dict(revision="3"),
                    "a": dict(status="supported", locator="sces:claim/a", revision="2")}
        mapping = {policy: "3", "a": "2"}
        profile = dict(records={"one": dict(evidence={"field": mapping})})
        self.assertEqual(trace.bindings(report, rows, profile, evidence), 2)
        for change in (dict(status="provisional"), dict(locator="sces:claim/b"), dict(revision="3")):
            altered = dict(evidence, a=evidence["a"] | change)
            with self.assertRaisesRegex(ValueError, "claim substitution"):
                trace.bindings(report, rows, profile, altered)
        with self.assertRaisesRegex(ValueError, "claim identity"):
            trace.bindings(report, rows * 2, profile, evidence)
        mapping["a"] = "1"
        with self.assertRaisesRegex(ValueError, "field revision"):
            trace.bindings(report, rows, profile, evidence)

    def test_changed_projection(self):
        doc = dict(dataset="measurement-index", edition="new", source="head",
                   rules=dict(edition="new"), schema=dict(edition="new"),
                   evidence=dict(a=dict(status="supported")), coverage=dict(limitations=["one"]))
        old = deepcopy(doc)
        old["source"] = trace.scoped.package.SOURCE
        old["edition"] = old["rules"]["edition"] = old["schema"]["edition"] = trace.scoped.package.EDITION
        old["evidence"]["a"]["status"] = "provisional"
        report = dict(dataset=doc["dataset"], dataset_version="new", source_commit="head")
        with patch.object(trace.scoped, "DOCUMENT", digest(encode(old))):
            trace.continuity(doc, report)
            with self.assertRaisesRegex(ValueError, "edition drift"):
                trace.continuity(dict(doc, schema=dict(edition="other")), report)
            with self.assertRaisesRegex(ValueError, "changed reviewed content"):
                trace.continuity(dict(doc, coverage=dict(limitations=[])), report)

    def test_missing_evidence_and_changed_population(self):
        class Reader:
            identity = dict(edition="new")

        source = dict(identity={"edition": "old"}, evidence={"a": {"status": "provisional"}})
        baseline = dict(response=dict(identity=source["identity"], trace=[source]),
                        case={}, independent_trace={}, population={"a": {"matches": True}})
        doc = dict(evidence={"a": {"status": "supported"}})
        current = dict(response=dict(identity=Reader.identity,
                                     trace=[dict(identity=Reader.identity, evidence=doc["evidence"])]),
                       population=baseline["population"])
        reviewed = dict(runs=[baseline] * 28)
        with patch.object(trace.scoped.prior, "replay", return_value=current):
            self.assertEqual(len(trace.replay(Reader(), doc, reviewed)), 28)
            for change in (dict(population={}), dict(response=dict(current["response"], trace=[]))):
                with patch.object(trace.scoped.prior, "replay", return_value=current | change):
                    with self.assertRaisesRegex(ValueError, "response drift"):
                        trace.replay(Reader(), doc, reviewed)
