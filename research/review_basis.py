"""Reconstruct review inputs from governed evidence. No selection or authorization."""

from collections import defaultdict
from hashlib import sha256
import json
import sys

from .packet import check_artifact, encode, key, read, path
from .ledger import ROOT


class ReviewBasis:
    def __init__(self, root=ROOT.parent):
        self.root = root
        records = root / "sces/records"
        self.edges = defaultdict(list)
        self.conflicts = defaultdict(list)
        self.dispositions = {}
        for file in sorted((records / "dependency").glob("*.json")):
            edge = json.loads(file.read_bytes())
            self.edges[self.identity(edge["claim"])].append(key(edge))
        for file in sorted((records / "conflict").glob("*.json")):
            item = json.loads(file.read_bytes())
            self.conflicts[self.identity(item["claim"])].append(key(item))
        for file in sorted((records / "disposition").glob("*.json")):
            state = json.loads(file.read_bytes())
            target = self.identity(state["target"])
            if state["revision"] > self.dispositions.get(target, {}).get("revision", 0):
                self.dispositions[target] = key(state)

    @staticmethod
    def identity(ref):
        return path(ref).as_posix()

    def collect(self, claims):
        """Collect all dependency roles and premise ancestors, preserving source scope."""
        result = {}
        pending = list(claims)
        while pending:
            ref = pending.pop()
            location = self.identity(ref)
            if location in result:
                continue
            item, sha = read(self.root, ref)
            result[location] = dict(sha256=sha, record=item)
            state = self.dispositions.get(location)
            if state:
                pending.append(state)
            if ref["kind"] == "claim":
                if not self.edges[location]:
                    raise ValueError("claim without dependencies " + location)
                pending.extend(self.edges[location])
                pending.extend(self.conflicts[location])
            elif ref["kind"] == "dependency":
                pending.append(item["basis"])
            elif ref["kind"] == "source":
                pending.extend(item["upstream"])
            elif ref["kind"] == "disposition":
                pending.extend(item[k] for k in ("research", "review", "replaces") if k in item)
            elif ref["kind"] == "conflict":
                pending.extend(item[k] for k in ("previous", "review") if k in item)
                pending.extend(item.get("decisive", []))
                pending.extend(p["dependency"] for p in item["positions"])
            elif ref["kind"] == "verification":
                pending.append(item["claim"])
                pending.extend(a["dependency"] for a in item["assessments"])
                pending.extend(a["source"] for a in item["acquisitions"])
        return dict(sorted(result.items()))

    def artifacts(self, entries):
        """Validate local review artifacts without redistributing their contents."""
        manifest, traces = {}, {}

        def register(pin, owner, trace=False):
            name = pin["path"]
            if name not in manifest:
                raw = check_artifact(self.root, pin)
                manifest[name] = dict(sha256=pin["sha256"], size=len(raw), owners=[])
                if trace:
                    traces[name] = [json.loads(line) for line in raw.splitlines()]
            elif manifest[name]["sha256"] != pin["sha256"]:
                raise ValueError("inconsistent artifact pins")
            manifest[name]["owners"].append(owner)

        def resolve(ref):
            return entries[self.identity(ref)]

        for owner, entry in sorted(entries.items()):
            item = entry["record"]
            for field in ("method", "artifact"):
                if field in item:
                    register(item[field], owner)
            if item["kind"] != "verification":
                continue
            if item["claim_sha256"] != resolve(item["claim"])["sha256"]:
                raise ValueError("verification claim changed")
            if "reproduction" in item:
                register(item["reproduction"]["artifact"], owner)
            run = item["run"]
            pin = run["trace"]
            name = pin["path"]
            register(pin, owner, trace=True)
            if name not in traces:
                raise ValueError("unexpected inspection trace role")
            for event in item["acquisitions"]:
                edge = resolve(event["dependency"])["record"]
                source = resolve(event["source"])["record"]
                if (edge["claim"] != item["claim"] or edge["basis"] != event["source"]
                        or event["locator"] != source["locator"]):
                    raise ValueError("inspection binding mismatch")
                expected = dict(event, event="direct-inspection", execution=run["execution"])
                del expected["dependency"]
                if traces[name].count(expected) != 1:
                    raise ValueError("inspection event missing or repeated")
        return dict(sorted(manifest.items()))


def inventory(root=ROOT.parent):
    """Inventory every claim revision, including unresolved and superseded work."""
    basis = ReviewBasis(root)
    claims = []
    for file in sorted((root / "sces/records/claim").glob("*.json")):
        ref = key(json.loads(file.read_bytes()))
        if root / path(ref) != file:
            raise ValueError("unexpected claim path")
        claims.append(ref)
    if not claims:
        raise ValueError("no candidate claims")
    entries = basis.collect(claims)
    artifacts = basis.artifacts(entries)
    records = {name: entry["sha256"] for name, entry in entries.items()}
    return dict(scope="inspection-only", claims=len(claims), records=records,
                artifacts=artifacts, adoption_sha256=sha256((root / "sces/adoption.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(inventory()))
