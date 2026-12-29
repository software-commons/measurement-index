from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research import shadow_graph as sg
from research.coverage import coverage
from research.ledger import ROOT
from research.packet import encode


class Invalidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = coverage()
        cls.records = {"research/" + k: "control" for k in sg.CONTROLS}
        for files, _ in sg.DECISIONS.values():
            cls.records.update(dict.fromkeys(files, "present"))
        cls.before = sg.graph(cls.records, cls.ledger, {})

    def test_independent_predictions(self):
        changes = {"docs/observation-limits.md": {"19", "22", "C", "D", "S", "L"},
                   "docs/linear.md": {"16", "15", "H", "P", "E", "A", "R"},
                   "docs/scales.md": {"03", "05", "A"},
                   "docs/target.md": {"02", "D", "L"},
                   "docs/definitions.md": set()}
        for path, expected in changes.items():
            with self.subTest(path=path):
                after = sg.graph({**self.records, path: "changed"}, self.ledger, {})
                self.assertEqual(sg.affected(self.before, after), expected)
                self.assertEqual(sg.affected(after, self.before), expected)

    def test_global_and_hidden_inputs(self):
        for path in ("sces/records/disposition/new.json", "research/claim-links.psv",
                     "research/packet.py", "research/operations.psv", "docs/governance.md"):
            after = sg.graph({**self.records, path: "changed"}, self.ledger, {})
            self.assertEqual(sg.affected(self.before, after), set(sg.DECISIONS))
        self.assertEqual(sg.affected(self.before, sg.graph(self.records, self.ledger, {"base": "new"})),
                         set(sg.DECISIONS))
        altered = deepcopy(self.ledger)
        altered["01"]["claim_links"][0]["use"] += "!"
        self.assertIn("V", sg.affected(self.before, sg.graph(self.records, altered, {})))
        altered = deepcopy(self.ledger)
        altered["01"]["premises"] = ["01"]
        with self.assertRaisesRegex(ValueError, "order"):
            sg.graph(self.records, altered, {})

    def test_names(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "docs").mkdir()
            first = root / "docs" / "a"
            first.write_bytes(b"one")
            old = sg.inventory(root)
            first.rename(root / "docs" / "b")
            new = sg.inventory(root)
            self.assertEqual(old["docs/a"], new["docs/b"])
            self.assertNotIn("docs/a", new)
            self.assertIn("docs/", new)


class Decisions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = ROOT.parent
        cls.ledger = coverage()
        # Stand-ins isolate the snapshot and assignment checks. The paired
        # command independently obtains real eligibility on each path.
        cls.keys = sorted({("claim", link["id"], link["revision"])
                           for row in cls.ledger.values() for link in row.get("claim_links", [])})
        names = {"research/" + k for k in sg.CONTROLS}
        for files, _ in sg.DECISIONS.values():
            names.update(files)
        names.update(p.relative_to(cls.root).as_posix() for p in (cls.root / "sces").rglob("*")
                     if p.is_file())
        cls.records = {k: sg.sha256((cls.root / k).read_bytes()).hexdigest() for k in names}
        cold = sg.Investigations(cls.records, {})
        cls.original = cls.result_data()
        cold.run(cls.root, cls.original)
        cls.previous = cold.baseline

    @classmethod
    def result_data(cls):
        return dict(coverage=deepcopy(cls.ledger), checks=[], eligible=cls.keys.copy(),
                    editions=[dict(claim=k, pending=False) for k in cls.keys])

    def test_warm_and_reversal(self):
        for inputs in (self.records, {**self.records, "docs/definitions.md": "new"}):
            trial = sg.Investigations(inputs, {}, self.previous)
            report = self.result_data()
            trial.run(self.root, report)
            self.assertEqual(encode(report), encode(self.original))
            self.assertEqual(set(trial.trace["reused"]), set(sg.DECISIONS))
            self.assertFalse(trial.trace["rebuilt"])

    def test_withdrawal_at_use(self):
        first = next(iter(sg.DECISIONS))
        report = self.result_data()
        report["eligible"].clear()
        trial = sg.Investigations(self.records, {}, self.previous)
        with self.assertRaisesRegex(ValueError, "eligible"):
            trial.run(self.root, report)
        self.assertIn(first, trial.trace["reused"])
        self.assertIsNone(trial.baseline)

    def test_omitted_input_and_corruption(self):
        for mode in ("corrupt", "removed", "edge"):
            old, cache = deepcopy(self.previous)
            if mode == "corrupt":
                cache["01"] += b" "
            elif mode == "removed":
                del cache["01"]
            else:
                old["01"]["files"].pop("research/charter.md")
            trial = sg.Investigations(self.records, {}, (old, cache))
            # Stop at the first rebuild. No incomplete pass can seed reuse.
            with patch.object(sg, "_snapshot", side_effect=InterruptedError):
                with self.assertRaises(InterruptedError):
                    trial.run(self.root, self.result_data())
            if mode != "edge":
                self.assertIn("fallback", trial.trace)
            else:
                self.assertIn("01", trial.trace["invalidated"])
            self.assertIsNone(trial.baseline)

    def test_changed_live_declaration_after_hits(self):
        resolve = sg._resolve
        subjects = list(self.original["snapshots"])
        target = subjects[4]

        def drift(root, eligibility, ledger, capture):
            def changed(subject, files, *args):
                if subject == target:
                    files = [*files, "research/charter.md"]
                return capture(subject, files, *args)
            return resolve(root, eligibility, ledger, changed)

        # Isolate cache admission. A real rebuild can reject the duplicate.
        def fresh(subject, *args):
            return deepcopy(self.original["snapshots"][subject])

        trial = sg.Investigations(self.records, {}, self.previous)
        with patch.object(sg, "_resolve", drift), patch.object(sg, "_snapshot", fresh):
            trial.run(self.root, self.result_data())
        self.assertEqual(list(trial.trace["reused"]), subjects[:4])
        self.assertEqual(trial.trace["fallback"], "different live read set at " + target)
        self.assertEqual(trial.trace["rebuilt"], subjects[4:])
        self.assertIsNone(trial.baseline)

    def test_assignment_rechecked(self):
        report = self.result_data()
        row = next(v for k, v in report["coverage"].items() if k.startswith("search/"))
        row["query_mentions"] *= 2
        trial = sg.Investigations(self.records, {}, self.previous)
        with self.assertRaisesRegex(ValueError, "ambiguous query"):
            trial.run(self.root, report)
        self.assertEqual(len(trial.trace["reused"]), len(sg.DECISIONS))

    def test_partial_reconstruction(self):
        old, cache = deepcopy(self.previous)
        # Omit a predecessor's recorded input. Rebuild it and all dependents.
        old["02"]["files"].pop("docs/target.md")
        trial = sg.Investigations(self.records, {}, (old, cache))
        report = self.result_data()
        trial.run(self.root, report)
        self.assertEqual(encode(report), encode(self.original))
        dirty = {"02", "D", "L"}
        self.assertEqual(set(trial.trace["rebuilt"]), dirty)
        self.assertEqual(set(trial.trace["reused"]), set(sg.DECISIONS) - dirty)

    def test_evidence_membership(self):
        extended = dict(self.records)
        extended["sces/records/dependency/new--1.json"] = "new edge"
        nodes = sg.graph(extended, self.ledger, {})
        self.assertEqual(sg.affected(self.previous[0], nodes), set(sg.DECISIONS))

    def test_real_edit_stops_at_expected_subject(self):
        path = self.root / "docs/target.md"
        original = Path.read_bytes
        replacement = original(path) + b"\n"
        changed = {**self.records, "docs/target.md": sg.sha256(replacement).hexdigest()}
        observed = []
        for cache in (None, self.previous):
            trial = sg.Investigations(changed, {}, cache)
            report = self.result_data()
            with patch.object(Path, "read_bytes", lambda p: replacement if p == path else original(p)):
                with self.assertRaisesRegex(ValueError, "changed investigation inputs"):
                    trial.run(self.root, report)
            self.assertEqual(report["checks"][-1], "investigation/02")
            self.assertIsNone(trial.baseline)
            observed.append(encode(report))
        self.assertEqual(observed[0], observed[1])
        self.assertEqual(len(trial.trace["reused"]), 4)
