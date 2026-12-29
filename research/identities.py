"""Sharded, independently allocated MI identities. No aliases as foreign keys."""

from collections import defaultdict
from pathlib import Path
import re
from uuid import uuid4

from commons_engine import digest, encode, parse
from .ledger import ROOT, SUBJECTS, build
from .packet import encode as pretty

BASE = ROOT.parent
OWNER = "software-commons/measurement-index"
ORIGIN = "4de080b37f0ea1d438e5f0ae23046eae933e80f4"
INPUTS = "1bbe1bd43ace400e41e416259bef41c74aaaff497d821ba42520412a539595ad"
SPEC = "specification"
TOKEN = re.compile("[a-f0-9]{32}")


def location(group, key):
    if group not in ("entities", "candidates") or not TOKEN.fullmatch(key):
        raise ValueError("invalid registry key")
    return Path("registry", group, key[:2], key + ".json")


def inventory(root=BASE):
    records = {}
    for group in ("entities", "candidates"):
        folder = root / "registry" / group
        if not folder.exists():
            continue
        if folder.is_symlink():
            raise ValueError("indirect registry")
        for shard in sorted(folder.iterdir()):
            if shard.is_symlink() or not shard.is_dir():
                raise ValueError("invalid registry directory")
            if group == "candidates" and shard.name == "reference":
                continue  # Reviewed definition bytes, never identity records.
            if not re.fullmatch("[a-f0-9]{2}", shard.name):
                raise ValueError("invalid shard")
            for file in sorted(shard.iterdir()):
                if file.is_symlink() or not file.is_file():
                    raise ValueError("indirect identity")
                raw = file.read_bytes()
                row = parse(raw)
                key = row["id"]
                if (key in records or file != root / location(group, key) or pretty(row) != raw
                        or row["record"] != group or row["owner"] != OWNER):
                    raise ValueError("duplicate, changed or misplaced identity")
                records[key] = row
    return records


def initial_specs(manifest):
    if digest(encode(manifest)) != INPUTS:
        raise ValueError("different foundation input")
    tasks = build()
    claims = defaultdict(set)
    for path, row in manifest["claims"].items():
        for use in row["uses"]:
            slot = use.get("subject") or use.get("operation") or use["reference"]
            claims[slot].add(path)
    expected = SUBJECTS | {k for k in tasks if k.startswith(("op/", "ref/")) and k.count("/") == 1}
    if set(claims) != expected:
        raise ValueError("unbound identity")
    output = {}
    for slot in sorted(expected | {SPEC}):
        if slot == SPEC:
            kind, label, src = "specification", "Measurement specification", "docs/product.md"
        elif slot in SUBJECTS:
            kind, src = "theory", "research/charter.md"
            label = tasks[slot]["decision"].split(" · ", 1)[1]
            if slot.isdigit():
                label = label.split(". ", 1)[1]
        elif slot.startswith("op/"):
            kind, label, src = "operation", tasks[slot]["decision"], "research/operations.psv"
        else:
            src = "registry/candidates/reference/" + slot[4:] + ".json"
            kind, label = "reference", parse((BASE / src).read_bytes())["label"]
        output[slot] = dict(kind=kind, label=label, aliases=[slot] if slot != SPEC else [],
                            claims=sorted(claims[slot]),
                            origin=dict(commit=ORIGIN, path=src, sha256=digest((BASE / src).read_bytes()),
                                        selector=slot))
    return output


def initial_pair(item, lead, entity):
    common = dict(owner=OWNER, revision=1)
    return (dict(record="candidates", id=lead, origin=item["origin"], entity=entity,
                 disposition="allocated", reason="In declared MI-1 scope. Identity only.", **common),
            dict(record="entities", id=entity, lead=lead, predecessors=[], **common, **item))


def allocate(manifest, root):
    """One-time intake. Return new records only. Never choose a replacement ID."""
    existing = inventory(root)
    if existing:
        verify(manifest, existing)
        return {}
    files = {}
    for spec in initial_specs(manifest).values():
        for item in initial_pair(spec, uuid4().hex, uuid4().hex):
            file = location(item["record"], item["id"])
            if file in files:
                raise ValueError("allocation collision")
            files[file] = pretty(item)
    verify(manifest, {p.stem: parse(raw) for p, raw in files.items()})
    return files


def verify(manifest, records):
    specs = initial_specs(manifest)
    pending, slots = set(records), {}
    for key, entity in records.items():
        if entity["record"] != "entities":
            continue
        lead = entity["lead"]
        slot = entity["origin"]["selector"]
        if (slot not in specs or lead == key or lead not in pending or key not in pending or
                not TOKEN.fullmatch(key) or not TOKEN.fullmatch(lead)):
            raise ValueError("duplicate or ambiguous allocation")
        expected = initial_pair(specs.pop(slot), lead, key)
        if encode([records[lead], entity]) != encode(expected):
            raise ValueError("different identity, source, binding or initial lineage")
        pending.difference_update((lead, key))
        slots[slot] = entity
    if pending or specs:
        raise ValueError("missing or unpaired identity")
    return slots
