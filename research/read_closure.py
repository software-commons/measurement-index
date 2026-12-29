"""Observe investigation dependencies in a disposable CPython process only."""

from collections import Counter
import json
from pathlib import Path
import sys

from .coverage import coverage
from .decision_basis import DECISIONS, ReviewBasis, _snapshot
from .ledger import ROOT
from .shadow_graph import graph, inventory, pin


class Monitor:
    """Record open attempts and directory searches, including absent directories."""

    def __init__(self, root):
        self.root = root
        self.events = None

    def observe(self, name, args):
        if self.events is not None and name in ("open", "os.scandir", "pathlib.Path.glob"):
            self.events.append((name, args))

    def trace(self, operation):
        events = self.events = []
        try:
            result = operation()
        finally:
            self.events = None
        files, patterns, scans = [], [], []
        for name, args in events:
            if not isinstance(args[0], (str, Path)):
                raise ValueError("unidentified input")
            path = Path(args[0]).relative_to(self.root).as_posix()
            if name == "open":
                if args[1] != "r":
                    raise ValueError("unexpected access mode")
                files.append(path)
            elif name == "os.scandir":
                scans.append(path)
            else:
                patterns.append(path + "/" + args[1])
        return result, sorted(files), sorted(patterns), sorted(scans)


class Queries:
    """Delegate even empty-list insertion. Measure existence of actual evidence."""

    def __init__(self, source, role):
        self.source = source
        self.present = frozenset(source)
        self.role = role
        self.calls = []

    def get(self, key, default=None):
        self.calls.append((self.role, key, key in self.present))
        return self.source.get(key, default)

    def __getitem__(self, key):
        self.calls.append((self.role, key, key in self.present))
        return self.source[key]


def reference(ref):
    return "sces/records/{kind}/{id}--{revision}.json".format(**ref)


def indexes(root, manifest, monitor):
    roles = ("conflict", "dependency", "disposition")
    folders = ["sces/records/" + k for k in roles]
    basis, files, patterns, scans = monitor.trace(lambda: ReviewBasis(root))
    expected = sorted(p for p in manifest if p.endswith(".json") and p.rpartition("/")[0] in folders)
    if (files != expected or patterns != [p + "/*.json" for p in folders]
            or not set(scans) <= set(folders) or not all(d in scans for d in folders if d + "/" in manifest)):
        raise ValueError("different reverse index reads")
    maps = {}
    for name in expected:
        row = json.loads((root / name).read_bytes())
        role = name.split("/")[2]
        target = reference(row["target" if role == "disposition" else "claim"])
        maps.setdefault((role, target), []).append(name)
    for role, field in zip(roles, ("conflicts", "edges", "dispositions"), strict=True):
        observed = getattr(basis, field)
        desired = {key: sorted(v) for (k, key), v in maps.items() if k == role}
        if role == "disposition":
            desired = {k: max(v, key=lambda p: int(p.split("--")[-1][:-5])) for k, v in desired.items()}
            actual = {k: reference(v) for k, v in observed.items()}
        else:
            actual = {k: sorted(map(reference, v)) for k, v in observed.items()}
        if actual != desired:
            raise ValueError("different reverse index " + role)
        setattr(basis, field, Queries(observed, role))
    return basis, maps, dict(files=files, patterns=patterns, scans=scans)


def verify(subject, node, manifest, maps, snapshot, files, patterns, scans, calls):
    if patterns or scans or pin(snapshot) != node["expected"] or snapshot["files"] != node["files"]:
        raise ValueError("unexpected snapshot " + subject)
    expected = dict(node["files"])
    queries = []
    for path, digest in snapshot["records"].items():
        if not path.startswith("sces/records/"):
            raise ValueError("record outside shared scope")
        expected[path] = digest
        queries.append(("disposition", path))
        if path.startswith("sces/records/claim/"):
            queries.extend([("dependency", path)] * 2 + [("conflict", path)])
    for item in snapshot.get("supersessions", []):
        queries.append(("disposition", reference(item["target"])))
    for path, item in snapshot["artifacts"].items():
        if not path.startswith("sces/artifacts/"):
            raise ValueError("artifact outside shared scope")
        expected[path] = item["sha256"]
    if sorted(expected) != files or any(manifest.get(k) != v for k, v in expected.items()):
        raise ValueError("different snapshot reads " + subject)
    if Counter(calls) != Counter((r, p, (r, p) in maps) for r, p in queries):
        raise ValueError("different reverse queries " + subject)
    return dict(snapshot=node["expected"], files=files, queries=sorted(calls))


def verify_common(manifest, nodes):
    # Reconstruct the complete membership boundary independently of graph().
    shared = {}
    for path, digest in manifest.items():
        top, slash, _ = path.casefold().partition("/")
        if (not slash or top in {"sces", ".github"}
                or (top == "research" and path.casefold().endswith(".py"))):
            shared[path] = digest
    for path in ("docs/governance.md", "research/claim-links.psv"):
        shared[path] = manifest[path]
    common = pin({"files": shared, "context": {}, "layout": 1})
    if set(nodes) != set(DECISIONS) or any(v["common"] != common for v in nodes.values()):
        raise ValueError("different shared dependency boundary")
    return common


def audit(root, monitor):
    manifest = inventory(root)
    ledger = coverage(root / "research")
    nodes = graph(manifest, ledger, {})
    common = verify_common(manifest, nodes)
    basis, maps, setup = indexes(root, manifest, monitor)
    subjects = {}
    for subject, (inputs, _) in DECISIONS.items():
        reads = monitor.trace(lambda: _snapshot(subject, inputs, root, ledger, basis))
        calls = []
        for index in (basis.edges, basis.conflicts, basis.dispositions):
            calls.extend(index.calls)
            index.calls.clear()
        subjects[subject] = verify(subject, nodes[subject], manifest, maps, *reads, calls)
    if manifest != inventory(root):
        raise ValueError("input drift")
    return dict(manifest=pin(manifest), common=common, indexes=setup, subjects=subjects)


if __name__ == "__main__":
    monitor = Monitor(ROOT.parent)
    sys.addaudithook(monitor.observe)
    print(json.dumps(audit(ROOT.parent, monitor), sort_keys=True))
