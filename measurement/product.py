"""Offline structural inspection of Measurement attachments. No scientific admission."""

from dataclasses import dataclass
from pathlib import Path
import re

from commons_engine import DataError, Engine, UnsupportedOperation, digest, encode, parse
from commons_engine.algorithms import dependency_order

from .expression import fields, name, require
from .method import check_ref, consistent_pins

PROFILE = "measurement/product/1"
FILE = "measurement/profile.json"
LIMITS = {"depth": 32, "records": 4096, "edges": 4096}
PROJECTION = {"namespace": "string", "kind": "string", "revision": "integer",
              "body_sha256": "string"}
LOSS = "identity-only"


class WithheldLookup(DataError):
    def __init__(self, key, lookup):
        super().__init__(key + ": withheld common lookup")
        self.lookup = lookup


@dataclass(frozen=True)
class Input:
    path: Path
    sha256: str
    owner: str
    namespaces: tuple
    approval: object = None


def _read(files, path):
    require(path in files, path, "missing attachment")
    data = parse(files[path])
    require(encode(data) == files[path], path, "noncanonical attachment")
    stack = [(data, 1)]
    while stack:
        item, depth = stack.pop()
        if depth > LIMITS["depth"]:
            raise UnsupportedOperation(path + ": JSON depth")
        if type(item) is int:
            require(abs(item) < 2**53, path, "nonportable integer")
        elif type(item) in (list, dict):
            children = item.values() if type(item) is dict else item
            stack.extend((child, depth + 1) for child in children)
    return data


def _mapping(value, path):
    require(type(value) is dict and value, path, "expected nonempty mapping")
    for k in value:
        name(k, path)
    return value


def _operations(operations, path, pins):
    for op, spec in _mapping(operations, path).items():
        at = path + "/" + op
        fields(spec, ("required", "optional", "computation"), at)
        seen = set()
        for group in ("required", "optional", "computation"):
            values = spec[group]
            require(type(values) is list and (group != "required" or values),
                    at, "expected feature list")
            for ref in values:
                check_ref(ref, at)
                pins.append(ref)
                require(ref["id"] not in seen, at, "ambiguous feature role")
                seen.add(ref["id"])


def _body(files, key, record, row, ledger, pins):
    path = "measurement/records/" + key + ".json"
    body = _mapping(_read(files, path), path)
    fields(record["evidence"], body, path + "/evidence")
    for field, claims in record["evidence"].items():
        for claim, revision in _mapping(claims, path + "/evidence").items():
            require(claim in row["evidence"] and encode(ledger[claim]["revision"]) == encode(revision),
                    path + "/" + field, "unbound claim revision")
    for kind in ("schema", "rule"):
        check_ref(record[kind], path + "/" + kind)
        pins.append(record[kind])
    _operations(record["operations"], path + "/operations", pins)
    expected = dict(kind=record["kind"], namespace=record["namespace"],
                    revision=record["revision"], body_sha256=digest(files[path]))
    require(encode({k: v["value"] for k, v in row["facts"].items()}) == encode(expected),
            path, "projection differs from attachment")
    return body


def _load(source, engines, foundation, pins, remaining):
    require(type(source.sha256) is str and type(source.namespaces) is tuple,
            FILE, "expected host pin and namespace tuple")
    require(isinstance(source.path, Path) and source.path.suffix.lower() == ".zip"
            and not source.path.is_symlink() and source.path.is_file(),
            FILE, "expected local ZIP file")
    engine, files = Engine.open_product(source.path, sha256=source.sha256,
                                        approval=source.approval, references=engines)
    summary = engine.describe()
    if summary["records"] > remaining:
        raise UnsupportedOperation("product record limit")
    doc = _read(files, FILE)
    require(type(doc) is dict and "profile" in doc, FILE, "missing profile")
    if name(doc["profile"], FILE) != PROFILE:
        raise UnsupportedOperation("unknown measurement profile")
    fields(doc, ("profile", "projection", "owner", "namespaces", "foundation",
                 "limits", "records"), FILE)
    require(doc["projection"] == LOSS and summary["schema"] == PROFILE and
            summary["fields"] == PROJECTION and
            summary["operations"].get("lookup", {}).get("kind") == "get",
            FILE, "invalid common projection")
    require(name(doc["owner"], FILE) == source.owner, FILE, "owner mismatch")
    spaces = doc["namespaces"]
    require(type(spaces) is list and spaces and all(name(n, FILE) for n in spaces)
            and all(name(n, FILE) for n in source.namespaces)
            and sorted(set(spaces)) == spaces == sorted(source.namespaces),
            FILE, "namespace mandate mismatch")
    require(doc["foundation"] == foundation, FILE, "foundation mismatch")
    if encode(doc["limits"]) != encode(LIMITS):
        raise UnsupportedOperation("unsupported product limits")
    entries = _mapping(doc["records"], "/records")
    require(len(entries) == summary["records"], FILE, "incomplete record inventory")
    paths = {FILE}
    for key in entries:
        require(re.fullmatch("[a-f0-9]{32}", key), key, "expected opaque id")
        paths.add("measurement/records/" + key + ".json")
    require(paths == files.keys(), FILE, "attachment inventory mismatch")
    result = {}
    for key, entry in sorted(entries.items()):
        fields(entry, ("kind", "namespace", "revision", "schema", "rule",
                       "operations", "evidence", "links"), key)
        name(entry["kind"], key)
        require(entry["namespace"] in spaces and type(entry["revision"]) is int and
                1 <= entry["revision"] < 2**31, key, "invalid namespace or revision")
        lookup = engine.run("lookup", id=key)
        row = lookup["value"]
        if row is None:
            raise WithheldLookup(key, lookup)
        require(row["id"] == key, key, "alias cannot bind identity")
        ledger = lookup["trace"][0]["evidence"]
        body = _body(files, key, entry, row, ledger, pins)
        result[key] = dict(entry=entry, body=body, lookup=lookup)
    return engine, result


def _edges(node, record, records, owners, identities):
    package, key = node
    links = record["entry"]["links"]
    common = record["lookup"]["value"]["links"]
    require(type(links) is list and len(links) == len(common), key, "link count")
    for edge, link in zip(links, common):
        fields(edge, ("role", "id", "namespace", "kind", "revision", "external",
                      "dependency"), key)
        require(type(edge["dependency"]) is bool and edge["role"] == link["relation"]
                and edge["id"] == link["id"], key, "link projection")
        target = package
        if "external" in link:
            pin = link["external"]
            target = pin["digest"]
            require(target in identities and target != package, key, "unresolved import")
            require(edge["external"] == dict(pin, owner=owners[target]) and
                    all(pin[k] == identities[target][k] for k in ("dataset", "edition")),
                    key, "import identity")
        else:
            require(edge["external"] is None, key, "unexpected import")
        dest = target, edge["id"]
        require(dest in records, key, "unresolved target")
        info = records[dest]["entry"]
        require(type(edge["revision"]) is int and all(
            info[k] == edge[k] for k in ("namespace", "kind", "revision")),
            key, "wrong target")
        yield dest, edge["dependency"]


def _features(values):
    require(type(values) in (set, frozenset, list, tuple) and all(
        type(v) is str and re.fullmatch("[0-9a-f]{64}", v) for v in values),
        "/features", "expected exact feature digests")
    return frozenset(values)


def _catalog(inputs):
    """Resolve the entire pinned inventory in a single read per input."""
    require(type(inputs) in (tuple, list) and inputs, FILE, "missing package inputs")
    engines, records, owners, identities, pins = [], {}, {}, {}, []
    editions, logical = set(), {}
    foundation = None
    for source in inputs:
        engine, entries = _load(source, engines, foundation, pins,
                                LIMITS["records"] - len(records))
        identity = engine.identity
        token = identity["dataset"], identity["edition"]
        require(token not in editions, FILE, "ambiguous dataset edition")
        editions.add(token)
        sha = identity["sha256"]
        for local, record in entries.items():
            entry = record["entry"]
            stable = source.owner, entry["namespace"], local, entry["revision"]
            fingerprint = digest(encode([entry, record["body"]]))
            require(logical.setdefault(stable, fingerprint) == fingerprint, local,
                    "same logical revision with different content")
            records[sha, local] = record
        owners[sha], identities[sha] = source.owner, identity
        engines.append(engine)
        if foundation is None:
            foundation = dict(dataset=token[0], edition=token[1], digest=sha,
                              owner=source.owner)
    consistent_pins(pins)
    graph, packages = {}, {p: set() for p in identities}
    positions = {p: i for i, p in enumerate(identities)}
    for package in list(identities)[1:]:
        packages[package].add(foundation["digest"])
    count = 0
    for node, record in records.items():
        graph[node] = []
        for dest, dependency in _edges(node, record, records, owners, identities):
            count += 1
            if count > LIMITS["edges"]:
                raise UnsupportedOperation("product edge limit")
            if dest[0] != node[0]:
                require(positions[dest[0]] < positions[node[0]], node[1],
                        "imports must precede users")
                packages[node[0]].add(dest[0])
            if dependency:
                graph[node].append(dest)
    used = {engines[-1].identity["sha256"]}
    for package in reversed(dependency_order(packages)):
        if package in used:
            used.update(packages[package])
    require(used == packages.keys(), FILE, "unused package")
    depths = {}
    tokens = {"/".join(node): node for node in graph}
    edges = {k: ["/".join(p) for p in graph[v]] for k, v in tokens.items()}
    order = [tokens[k] for k in dependency_order(edges)]
    for node in order:
        depths[node] = 1 + max((depths[p] for p in graph[node]), default=0)
        if depths[node] > LIMITS["depth"]:
            raise UnsupportedOperation("derivation depth")
    return records, order, graph, owners, identities, packages


def inspect(inputs, key, operation, *, semantics=(), computations=()):
    """Inspect one entry in the final package. Caller supplies the foundation first."""
    name(key, "/id")
    name(operation, "/operation")
    semantics, computations = _features(semantics), _features(computations)
    records, order, graph, owners, identities, _ = _catalog(inputs)
    root = next(reversed(identities)), key
    require(root in records, "/id", "unknown exact id")
    needed = {root}
    for node in reversed(order):
        if node in needed:
            needed.update(graph[node])
    return _report(records, order, needed, owners, identities, operation, semantics, computations)


def _report(records, order, needed, owners, identities, operation, semantics, computations):
    report = []
    for node in order:
        if node not in needed:
            continue
        record = records[node]
        entry = record["entry"]
        spec = entry["operations"].get(operation)
        required = [entry["schema"], entry["rule"]] + (spec["required"] if spec else [])
        missing = [p for p in required if digest(encode(p)) not in semantics]
        execution = spec["computation"] if spec else []
        unavailable = [p for p in execution if digest(encode(p)) not in computations]
        report.append(dict(owner=owners[node[0]], id=node[1], record=record,
                           declared=spec is not None, missing=missing, unavailable=unavailable))
    if any(not r["declared"] or r["missing"] for r in report):
        capability = "unsupported-interpretation"
    elif any(r["unavailable"] for r in report):
        capability = "unsupported-computation"
    else:
        capability = "features-present"
    packages = [dict(identity=identity, owner=owners[sha])
                for sha, identity in identities.items()]
    return dict(operation=operation, capability=capability, projection=LOSS, packages=packages,
                admission="inspection-only", dependencies=report)
