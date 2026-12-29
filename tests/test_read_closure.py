from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from research import read_closure as rc
from research.shadow_graph import affected, graph


class ReadClosure(unittest.TestCase):
    def test_real_snapshots(self):
        # The irreversible audit hook lives only in the disposable child.
        report = json.loads(subprocess.check_output(
            [sys.executable, "-B", "-S", "-m", "research.read_closure"], cwd=rc.ROOT.parent))
        subjects = report["subjects"]
        queries = [tuple(x) for s in subjects.values() for x in s["queries"]]
        self.assertEqual(len(report["indexes"]["files"]), 547)
        self.assertEqual(len(subjects), 37)
        self.assertEqual(sum(len(s["files"]) for s in subjects.values()), 4124)
        self.assertEqual(Counter((role, hit) for role, _, hit in queries), {
            ("disposition", False): 1982, ("disposition", True): 469,
            ("conflict", False): 434, ("dependency", True): 868})
        raw = json.dumps(subjects, sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(sha256(raw).hexdigest(),
                         "05ed25fc1ff4b072dfd15c4632b48c459263a86643f47a42ac75d4157d9eef22")

    def test_missing_evidence_stays_missing(self):
        original = defaultdict(list)
        monitor = rc.Queries(original, "conflict")
        self.assertIs(monitor["a"], original["a"])
        self.assertIs(monitor["a"], original["a"])
        self.assertEqual(monitor.calls, [("conflict", "a", False)] * 2)

    def test_caught_missing_open_recorded(self):
        code = """
import sys
from pathlib import Path
from research.read_closure import Monitor
root = Path.cwd()
monitor = Monitor(root)
sys.addaudithook(monitor.observe)
def operation():
    try:
        (root / "unregistered-input").read_bytes()
    except FileNotFoundError:
        return "caught"
print(monitor.trace(operation))
"""
        result = subprocess.check_output([sys.executable, "-B", "-S", "-c", code],
                                         cwd=rc.ROOT.parent, text=True)
        self.assertEqual(result.strip(), "('caught', ['unregistered-input'], [], [])")

    def test_unrecorded_dependencies(self):
        key = "sces/records/source/a--1.json"
        snapshot = dict(files={}, records={key: "sha"}, artifacts={})
        node = dict(files={}, expected=rc.pin(snapshot))
        args = ("01", node, {key: "sha"}, {}, snapshot)
        calls = [("disposition", key, False)]
        rc.verify(*args, [key], [], [], calls)
        for files, patterns, scans, observed in (
            ([key, "missing"], [], [], calls), ([], [], [], calls),
            ([key], ["*.json"], [], calls), ([key], [], ["docs"], calls),
            ([key], [], [], []), ([key], [], [], calls * 2),
            ([key], [], [], [("disposition", key, True)]),
        ):
            with self.subTest(files=files, patterns=patterns, scans=scans, observed=observed):
                with self.assertRaises(ValueError):
                    rc.verify(*args, files, patterns, scans, observed)

    def test_namespace_membership(self):
        ledger = rc.coverage()
        manifest = rc.inventory(rc.ROOT.parent)
        old = graph(manifest, ledger, {})
        rc.verify_common(manifest, old)
        for key in ("sces/records/conflict/", "sces/records/conflict/new--1.json",
                    "sces/records/disposition/new--1.json", "sces/artifacts/late.jsonl"):
            with self.subTest(key=key):
                self.assertNotIn(key, manifest)
                changed = {**manifest, key: "directory" if key.endswith("/") else "new"}
                new = graph(changed, ledger, {})
                self.assertEqual(affected(old, new), set(rc.DECISIONS))
                self.assertEqual(affected(new, old), set(rc.DECISIONS))
                with self.assertRaisesRegex(ValueError, "shared dependency"):
                    rc.verify_common(changed, old)

    def test_absence_then_conflict_and_indirect_disposition(self):
        # A synthetic review graph only. No assertion of SCES eligibility.
        with TemporaryDirectory() as directory:
            root = Path(directory)

            def write(kind, **fields):
                ref = dict(kind=kind, id="sample", revision=1)
                path = root / rc.reference(ref)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(dict(ref, **fields)), encoding="utf-8")
                return ref

            claim = write("claim")
            source = write("source", upstream=[])
            edge = write("dependency", claim=claim, basis=source)
            first = rc.ReviewBasis(root).collect([claim])
            self.assertEqual(set(first), set(map(rc.reference, (claim, source, edge))))
            conflict = write("conflict", claim=claim, positions=[dict(dependency=edge)])
            state = write("disposition", target=source)
            changed = rc.ReviewBasis(root).collect([claim])
            self.assertEqual(changed.keys() - first.keys(), {rc.reference(conflict), rc.reference(state)})
            for ref in (conflict, state):
                (root / rc.reference(ref)).unlink()
            self.assertEqual(rc.ReviewBasis(root).collect([claim]), first)
            (root / rc.reference(edge)).unlink()
            with self.assertRaisesRegex(ValueError, "claim without dependencies"):
                rc.ReviewBasis(root).collect([claim])
