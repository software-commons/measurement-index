"""Reconstruct review inputs from governed evidence. No selection or authorization."""

from collections import defaultdict
import json

from .packet import key, read, path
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
        return dict(sorted(result.items()))
