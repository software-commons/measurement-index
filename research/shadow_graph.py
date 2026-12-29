"""Conservative invalidation for the investigation snapshot stage only."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import stat

from .decision_basis import CONTROLS, DECISIONS, _resolve, _snapshot
from .check_eligibility import EDITION_LIMIT
from .packet import encode


def pin(value):
    return sha256(encode(value)).hexdigest()


def inventory(root):
    """Rediscover the input set, including local additions and empty directories."""
    root = Path(root).absolute()
    records = {}
    seen = set()

    def walk(folder):
        if folder.resolve(strict=True) != folder or folder.is_symlink():
            raise ValueError("ambiguous directory")
        for path in sorted(folder.iterdir()):
            if folder == root and path.name == ".git":
                continue
            name = path.relative_to(root).as_posix()
            info = path.lstat()
            if (name.casefold() in seen or path.is_symlink()
                    or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                raise ValueError("ambiguous input " + name)
            seen.add(name.casefold())
            if stat.S_ISDIR(info.st_mode):
                records[name + "/"] = "directory"
                walk(path)
            elif stat.S_ISREG(info.st_mode):
                records[name] = sha256(path.read_bytes()).hexdigest()
            else:
                raise ValueError("unexpected input " + name)

    walk(root)
    return records


def graph(records, ledger, context):
    # ReviewBasis.collect follows arbitrary references, inverse dependencies,
    # dispositions and conflicts. Track the complete SCES namespace, including
    # path membership, even for claims that were absent in the prior edition.
    shared = {k: v for k, v in records.items() if (
        k.casefold().startswith(("sces/", ".github/")) or "/" not in k or
        (k.casefold().startswith("research/") and k.casefold().endswith(".py")))}
    shared.update({k: records.get(k) for k in ("docs/governance.md", "research/claim-links.psv")})
    common = pin(dict(files=shared, context=context, layout=1))
    nodes = {}
    for subject, (inputs, expected) in DECISIONS.items():
        question = ledger[subject]
        parents = question["premises"]
        if not set(parents) <= nodes.keys() or len(set(parents)) != len(parents):
            raise ValueError("invalid decision order " + subject)
        assigned = {k: row["premises"] for k, row in ledger.items()
                    if k.startswith(("search/", "gap/")) and subject in row["premises"]}
        names = ["research/" + n for n in CONTROLS] + list(inputs)
        if len(names) != len(set(names)) or any(k not in records for k in names):
            raise ValueError("incomplete snapshot inputs " + subject)
        nodes[subject] = dict(parents=list(parents), common=common, expected=expected,
                              files={n: records[n] for n in names}, question=pin(question),
                              assignments=pin(assigned))
    return nodes


def affected(before, after):
    from .shadow import impact

    def edges(nodes):
        return {k: (v, v["parents"]) for k, v in nodes.items()}

    return impact(edges(before), edges(after))


def witnesses(nodes):
    """Compact recursive certificates over equality-checked dependencies."""
    pins = {}
    for key, node in nodes.items():
        pins[key] = pin(dict(node=node, parents={p: pins[p] for p in node["parents"]}))
    return pins


def restore(raw, subject, node):
    if type(raw) is not bytes or sha256(raw).hexdigest() != node["expected"]:
        raise ValueError("invalid cached bytes")
    item = json.loads(raw)
    if (item["subject"] != subject or item["files"] != node["files"]
            or pin(item["question"]) != node["question"]
            or pin(item["assignments"]) != node["assignments"]):
        raise ValueError("incomplete cached dependencies")
    return item


class Investigations:
    """Single use. Only a complete clean path may seed a later comparison."""

    def __init__(self, records, context, previous=None):
        self.records = records
        self.context = context
        self.previous = previous
        self.baseline = None
        self.nodes = None
        self.trace = dict(reused={}, rebuilt=[], invalidated=[])

    def run(self, root, result):
        charter = (root / "research/charter.md").read_text(encoding="utf-8")
        if f"Discovery frame through {EDITION_LIMIT}." not in charter:
            raise ValueError("review discovery boundary against charter")
        ledger = deepcopy(result["coverage"])
        old, cache = self.previous or ({}, {})
        nodes = {}
        reusable = {}
        try:
            nodes = graph(self.records, ledger, self.context)
            self.nodes = nodes
            dirty = affected(old, nodes)
            self.trace["invalidated"] = sorted(dirty)
            if old and (old.keys() != DECISIONS.keys() or cache.keys() != old.keys()):
                raise ValueError("incomplete baseline")
            certificates = witnesses(nodes)
            if old:
                prior = witnesses(old)
                for k in nodes.keys() - dirty:
                    if prior[k] != certificates[k]:
                        raise ValueError("dependency witness changed")
                    reusable[k] = restore(cache[k], k, nodes[k])
        except (KeyError, ValueError, TypeError, AttributeError) as error:
            reusable.clear()
            self.trace["fallback"] = str(error)
        snapshots = result["snapshots"] = {}

        def capture(subject, files, root, ledger, basis):
            result["checks"].append("investigation/" + subject)
            if subject in reusable:
                item = reusable[subject]
                names = [f"research/{n}" for n in CONTROLS] + list(files)
                sources = dict(item["records"])
                sources.update({path: row["sha256"] for path, row in item["artifacts"].items()})
                if (basis.root != root or len(names) != len(set(names)) or
                        set(names) != item["files"].keys() or
                        any(self.records.get(p) != sha for p, sha in sources.items())):
                    self.trace["fallback"] = "different live read set at " + subject
                    reusable.clear()
            if subject in reusable:
                self.trace["reused"][subject] = certificates[subject]
                item = reusable[subject]
            else:
                self.trace["rebuilt"].append(subject)
                item = _snapshot(subject, files, root, ledger, basis)
            snapshots[subject] = item
            return item

        result["decisions"] = _resolve(root, (result["eligible"], result["editions"]),
                                       ledger, capture)
        if snapshots.keys() != DECISIONS.keys():
            raise ValueError("missing investigation result")
        if "fallback" not in self.trace and not self.previous:
            self.baseline = (nodes, {k: encode(v) for k, v in snapshots.items()})
