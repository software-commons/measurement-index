from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch

from research.packet import assemble, check_artifact, read, require_premise_scope, write_new

ROOT = Path(__file__).resolve().parents[1]


class Packet(unittest.TestCase):
    def test_premise_scope(self):
        for label in ("pooling", "ties", "tail", "recoding"):
            claim = json.loads((ROOT / f"sces/records/claim/rank-{label}--1.json").read_bytes())
            for rule in (["inverse"] if label in ("pooling", "ties") else ["inverse", "jump", "linear"]):
                premise = json.loads((ROOT / f"sces/records/claim/hf-{rule}--1.json").read_bytes())
                with self.assertRaisesRegex(ValueError, "language, target"):
                    require_premise_scope(claim, premise)
                narrow = dict(claim, scope=dict(premise["scope"], calculation=label))
                require_premise_scope(narrow, premise)
                narrow["scope"]["edition"] = "other"
                with self.assertRaisesRegex(ValueError, "edition"):
                    require_premise_scope(narrow, premise)

    def test_current_rank_scopes(self):
        folder = ROOT / "sces/records"
        source = json.loads((folder / "source/hf-1996--1.json").read_bytes())
        for label in ("pooling", "ties", "recoding", "tail"):
            claim = json.loads((folder / f"claim/rank-{label}--2.json").read_bytes())
            edge = json.loads((folder / f"dependency/rank-{label}-premise-r2--1.json").read_bytes())
            rule = "inverse" if label in ("pooling", "ties") else "three"
            self.assertEqual(edge["basis"], dict(kind="claim", id="hf-" + rule, revision=1))
            premise = json.loads((folder / f"claim/hf-{rule}--1.json").read_bytes())
            require_premise_scope(claim, premise)
            require_premise_scope(premise, source)
            self.assertEqual(claim["scope"], dict(premise["scope"], calculation=label))

    def setUp(self):
        # Rebuild only in memory using already inspected inputs. Never mint receipts.
        self.files = sorted((ROOT / "sces/records/verification").glob("vim-*-research--1.json"))
        self.assertEqual(len(self.files), 4)
        decisions = [json.loads(f.read_bytes()) for f in self.files]
        run = decisions[0]["run"].copy()
        trace = run.pop("trace")
        receipts = [json.loads(line) for line in (ROOT / trace["path"]).read_bytes().splitlines()]
        for decision in decisions:
            decision.pop("kind")
            decision.pop("phase")
            decision.pop("run")
            acquisition, = decision.pop("acquisitions")
            decision["assessments"][0]["capture"] = acquisition["capture"]
        self.packet = dict(id="vim-research-1", run=run, phase="research",
                           receipts=receipts, decisions=decisions)

    def test_review_preflight(self):
        from research.pair_preflight import require_separate_runs
        research = dict(phase="research", id="a", receipts=[dict(capture="one")],
                        run=dict(execution="first", started="2026-01-01T01:00:00Z",
                                 completed="2026-01-01T01:15:00Z"))
        review = dict(phase="independent-review", id="b", receipts=[dict(capture="two")],
                      run=dict(execution="second", started="2026-01-01T02:15:00+01:00",
                               completed="2026-01-01T02:30:00+01:00"))
        require_separate_runs(research, review)
        with self.assertRaisesRegex(ValueError, "wrong assessment order"):
            require_separate_runs(review, research)
        for change in (dict(started="2026-01-01T02:14:59+01:00"),
                       dict(started="2026-01-01T01:16:00"), dict(execution="first")):
            with self.assertRaises(ValueError):
                require_separate_runs(research, dict(review, run=dict(review["run"], **change)))
        for change in (dict(id="a"), dict(receipts=research["receipts"])):
            with self.assertRaisesRegex(ValueError, "reused assessment"):
                require_separate_runs(research, dict(review, **change))

    def test_exact_replay(self):
        files = assemble(ROOT, self.packet)
        self.assertEqual(len(files), 5)
        for name, data in files.items():
            self.assertEqual(data, (ROOT / name).read_bytes())
        with TemporaryDirectory() as directory:
            root = Path(directory)
            write_new(root, files)
            with self.assertRaises(FileExistsError):
                write_new(root, files)

    def test_method_and_reproduction_require_local_exact_bytes(self):
        claim = ROOT / "sces/records/claim/translation-midpoint--1.json"
        method = json.loads(claim.read_bytes())["method"]
        check_artifact(ROOT, method)
        for patch in ({"sha256": "0"*64}, {"path": "sces/artifacts/../adoption.json"},
                      {"path": "/sces/artifacts/x"}, {"path": "sces/artifacts/C:/x"}):
            with self.assertRaises(ValueError):
                check_artifact(ROOT, dict(method, **patch))

    def test_premise_is_not_a_source_receipt(self):
        name = ROOT / "sces/records/verification/translation-midpoint-research--1.json"
        decision = json.loads(name.read_bytes())
        run = decision.pop("run")
        trace = run.pop("trace")
        receipt = json.loads((ROOT / trace["path"]).read_bytes())
        packet = dict(id="translation-research", run=run, phase=decision.pop("phase"),
                      receipts=[receipt], decisions=[decision])
        decision.pop("kind")
        acquisition, = decision.pop("acquisitions")
        premise, context = decision["assessments"]
        context["capture"] = acquisition["capture"]
        premise["premise_sha256"] = "15f1900149dd88d384e395339a13231d5fde906ed6adf955fc3b46d29d21fc0d"
        self.assertEqual(assemble(ROOT, packet)[name.relative_to(ROOT)], name.read_bytes())
        for change in ({"premise_sha256": "f"*64}, {"capture": receipt["capture"]}):
            edit = deepcopy(packet)
            edit["decisions"][0]["assessments"][0].update(change)
            with self.assertRaisesRegex(ValueError, "invalid premise binding"):
                assemble(ROOT, edit)
        decision["assessments"].remove(premise)
        with self.assertRaisesRegex(ValueError, "needs a premise"):
            assemble(ROOT, packet)

    def test_reject_changes(self):
        for item, change in [
            ("receipts", {"execution": "different"}),
            ("receipts", {"locator": "https://example.org/"}),
            ("receipts", {"retrieved_at": "2000-01-01T00:00:00Z"}),
            ("receipts", {"transcript": "extra field"}),
            ("decisions", {"claim_sha256": "0"*64}),
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                packet = deepcopy(self.packet)
                packet[item][0].update(change)
                assemble(ROOT, packet)
        with self.assertRaises(ValueError):
            assemble(ROOT, dict(self.packet, phase="independent-review"))
        with self.assertRaises(ValueError):
            assemble(ROOT, dict(self.packet, receipts=self.packet["receipts"] * 2))

    def test_reject_inapplicable_source_before_review(self):
        def narrowed(root, ref):
            record, pin = read(root, ref)
            if ref["kind"] == "source":
                record["scope"]["edition"] = "other-edition"
            return record, pin

        with patch("research.packet.read", side_effect=narrowed):
            with self.assertRaisesRegex(ValueError, "inapplicable premise .*edition"):
                assemble(ROOT, self.packet)
