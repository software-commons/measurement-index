"""Directional release inventory and conservative review impact. No approval reuse."""

from collections import defaultdict
from typing import NamedTuple

from commons_engine import digest, encode

from .expression import require
from .product import _catalog


def _fingerprint(data):
    return digest(encode(data))


class _Inventory(NamedTuple):
    packages: dict
    dependencies: dict
    items: dict
    derivations: dict
    editions: dict
    revisions: dict
    root: tuple
    identity: dict


def _inventory(inputs):
    records, _, graph, owners, identities, imports = _catalog(inputs)
    packages, dependencies, items, derivations = {}, {}, {}, {}
    editions, revisions = {}, {}
    for sha, identity in identities.items():
        package = owners[sha], identity["dataset"]
        packages.setdefault(package, []).append(identity)
        editions[package + (identity["edition"],)] = sha
        dependencies.setdefault(package, set()).update(
            (owners[t], identities[t]["dataset"]) for t in imports[sha])
    for entries in packages.values():
        entries.sort(key=lambda item: item["edition"])

    def logical(node):
        sha, local = node
        return owners[sha], records[node]["entry"]["namespace"], local

    for node, record in records.items():
        sha, _ = node
        key = logical(node)
        entry = record["entry"]
        lookup = record["lookup"]
        signature = dict(revision=entry["revision"], dataset=identities[sha]["dataset"],
                         body=_fingerprint(record["body"]), entry=_fingerprint(entry),
                         projection=_fingerprint(lookup["value"]),
                         evidence=_fingerprint(lookup["trace"][0]["evidence"]))
        revisions[key + (entry["revision"],)] = (signature["body"], signature["entry"])
        items.setdefault(key, []).append(dict(signature, edition=identities[sha]["edition"]))
        derivations.setdefault(key, set()).update(logical(parent) for parent in graph[node])
    for entries in items.values():
        if len(entries) == 1:
            del entries[0]["edition"]
        entries.sort(key=encode)
    root = next(reversed(identities))
    return _Inventory(packages, dependencies, items, derivations, editions, revisions,
            (owners[root], identities[root]["dataset"]), identities[root])


def _unchanged(old, new, reason):
    for key in sorted(old.keys() & new.keys()):
        require(old[key] == new[key], str(key), reason)


def _impact(before, after, old, new):
    reverse = defaultdict(set)
    for edges in (old, new):
        for child, parents in edges.items():
            for parent in parents:
                reverse[parent].add(child)
    direct = {key for key in before.keys() | after.keys() if before.get(key) != after.get(key)}
    affected = direct.copy()
    pending = list(direct)
    while pending:
        for child in reverse[pending.pop()] - affected:
            affected.add(child)
            pending.append(child)
    changes = []
    for key in sorted(affected):
        reason = ("added" if key not in before else "removed" if key not in after else
                  "changed" if key in direct else "dependent")
        changes.append(dict(key=list(key), reason=reason, before=before.get(key, []),
                            after=after.get(key, [])))
    return changes


def compare(previous, successor):
    """Compare exact ordered input closures for two editions of one publisher dataset."""
    a, b = _inventory(previous), _inventory(successor)
    require(a.root == b.root, "/dataset",
            "different publication roots")
    _unchanged(a.editions, b.editions, "dataset edition rewritten")
    _unchanged(a.revisions, b.revisions, "logical record revision rewritten")
    return dict(before=a.identity, after=b.identity,
                packages=_impact(a.packages, b.packages, a.dependencies, b.dependencies),
                records=_impact(a.items, b.items, a.derivations, b.derivations),
                admission="inspection-only", compatibility="not-assessed")
