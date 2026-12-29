"""Reconstruct the fourth structural manifest without importing its producer."""

from collections import defaultdict
from graphlib import TopologicalSorter
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import digest, encode, parse
from ..ledger import ROOT, build

SOURCE = "8bd483d45fe58bd89d847dac1fd64039a762a69c"
SUBJECT = "1a13b93e9cdb6b70e9c18661ca34d92c8778d7588d0b4814b305f84698a5a4d9"
THIRD = "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b"
LIBRARY = "2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772"
OWNER = "software-commons/measurement-index"
BOUND = {
    "theory": {"task", "finding"},
    "operation": {"task", "branches", "controls"},
    "reference": {"definition", "design"},
    "specification": {"bindings", "comparison_guide", "evidence", "guides", "methods"},
}


def same(actual, expected, where):
    if encode(actual) != encode(expected):
        raise ValueError("structural difference at " + where)


def archive(path, pin):
    data = path.read_bytes()
    same(digest(data), pin, path.name)
    return ZipFile(BytesIO(data))


def allocation(root):
    by_slot, names, leads = {}, set(), set()
    for path in sorted((root / "registry/entities").glob("*/*.json")):
        item = parse(path.read_bytes())
        key, lead = item["id"], item["lead"]
        same(path.relative_to(root).as_posix(), f"registry/entities/{key[:2]}/{key}.json", key)
        other = parse((root / f"registry/candidates/{lead[:2]}/{lead}.json").read_bytes())
        origin = item["origin"]
        same([other["entity"], other["id"], other["origin"], other["disposition"],
              other["owner"], item["owner"]], [key, lead, origin, "allocated", OWNER, OWNER], key)
        same(digest((root / origin["path"]).read_bytes()), origin["sha256"], key)
        slot = origin["selector"]
        if slot in by_slot or lead in leads:
            raise ValueError("duplicate allocation")
        leads.add(lead)
        for token in (key, item["label"], *item["aliases"]):
            if token.casefold() in names:
                raise ValueError("ambiguous name " + token)
            names.add(token.casefold())
        by_slot[slot] = item
    same(len(by_slot), 116, "allocation count")
    return by_slot


def feature(path, raw, revision=1):
    return dict(id=OWNER + "/" + path, revision=revision, sha256=digest(raw))


def reconstruct(previous, library, root=ROOT.parent):
    entries = allocation(root)
    ledger = build(root / "research")
    spec = "specification"
    with archive(previous, THIRD) as old:
        raw = {s: old.read("measurement/records/" + item["id"] + ".json") for s, item in entries.items()}
        queries = parse(old.read("knowledge.json"))["rules"]["operations"]
    for query in queries.values():
        same(query.pop("evidence"), ["mi-local-structure", "authority-" + query["kind"]], "authority")
    with archive(library, LIBRARY) as kit:
        manifest = kit.read("library.json")
        code = parse(manifest)
        for path, pin in code["files"].items():
            same(digest(kit.read(path)), pin, path)
    bodies = {k: parse(v) for k, v in raw.items()}
    scope = bodies[spec]
    claims = defaultdict(dict)
    for path, binding in scope["bindings"].items():
        claim = parse((root / path).read_bytes())
        same(scope["evidence"][path], (root / path).read_bytes().decode(), path)
        name, revision = claim["id"], str(claim["revision"])
        same(path, f"sces/records/claim/{name}--{revision}.json", path)
        claims[spec][name] = revision
        for use in binding["uses"]:
            slot, = (use[k] for k in ("subject", "reference", "operation") if k in use)
            claims[slot][name] = revision
    same(len(claims[spec]), 218, "scoped claims")
    same(sorted(claims), sorted(entries), "binding owners")
    graph = {s: [] if s == spec else [spec, *ledger[s]["premises"]] for s in entries}
    targets = {s[4:]: item["id"] for s, item in entries.items() if item["kind"] == "reference"}
    same({k: digest(bodies["ref/" + k]["definition"].encode()) for k in targets},
         code["methods"], "method inventory")
    needed = {"ref/" + k for k in targets}
    for slot in reversed(tuple(TopologicalSorter(graph).static_order())):
        if slot in needed:
            needed.update(graph[slot])
    implementation = feature("library.json", manifest)
    schema = "schemas/domain/reviewed-record.schema.json"
    grammar = feature(schema, scope["schemas"][schema].encode(), 3)
    rule, guide, product = [feature(p, (root / p).read_bytes()) for p in
                            ("docs/operational-foundation.md", "docs/reference-reader.md",
                             "schemas/domain/product.schema.json")]
    routes = dict(implementation=implementation, targets=targets, predecessor=THIRD,
                  participants=sorted(entries[s]["id"] for s in needed),
                  semantics=[rule, guide, grammar, product])
    rows = {}
    for slot, item in entries.items():
        key, kind = item["id"], item["kind"]
        body = bodies[slot]
        same([body["selector"], body["kind"], body["allocation"]], [slot, kind, item["lead"]], key)
        links = []
        for parent in graph[slot]:
            dest = entries[parent]
            links.append(dict(id=dest["id"], namespace=dest["kind"], kind=dest["kind"],
                              dependency=True, external=None, revision=4, role="needs"))
        ops = dict(inspect=dict(required=[product], computation=[], optional=[]))
        if slot in needed:
            for op in code["operations"]:
                ops[op] = dict(required=[product, guide], computation=[implementation], optional=[])
        rows[key] = dict(label=item["label"], aliases=item["aliases"], links=links,
                         facts=dict(kind=kind, namespace=kind, revision=4, body_sha256=digest(raw[slot])),
                         rule=rule, schema=grammar, claims=sorted(claims[slot]), operations=ops,
                         bindings={f: claims[slot] if f in BOUND[kind] else {} for f in body})
    return dict(owner=OWNER, fields=dict(body_sha256="string", namespace="string", kind="string",
                                        revision="integer"), limits=dict(depth=32, edges=4096, records=4096),
                profile="measurement/product/1", projection="identity-only", namespaces=sorted(BOUND),
                records=rows, rules=queries, routing=routes)


def verify(actual, expected):
    doc = parse(actual)
    for key, row in expected["records"].items():
        same(doc["records"].get(key), row, key)
    same(doc, expected, "manifest")
    same(digest(actual), SUBJECT, "captured bytes")


def challenge(actual, expected):
    """Compare semantics before checking the fixed outer hash."""
    duration = expected["routing"]["targets"]["duration"]
    other = expected["routing"]["targets"]["proportion"]
    outsiders = sorted(expected["records"].keys() - set(expected["routing"]["participants"]))
    for case in ("alias", "revision", "self", "missing", "order", "method", "binding", "route", "rule"):
        doc = parse(actual)
        row = doc["records"][duration]
        if case == "alias":
            row["aliases"] = doc["records"][other]["aliases"]
        elif case == "revision":
            row["facts"]["revision"] = 3
        elif case == "self":
            row["links"][0]["id"] = duration
        elif case == "missing":
            row["links"].pop()
        elif case == "order":
            row["links"].reverse()
        elif case == "method":
            row["operations"]["calculate-reference"]["computation"][0]["sha256"] = "0"*64
        elif case == "binding":
            row["bindings"]["definition"] = {"timing-origin": "2"}
        elif case == "route":
            doc["routing"]["participants"].append(outsiders[0])
        elif case == "rule":
            doc["rules"]["select"]["expression"]["lte"].reverse()
        try:
            verify(encode(doc), expected)
        except ValueError as exc:
            if not str(exc).startswith("structural difference at ") or "captured bytes" in str(exc):
                raise
        else:
            raise ValueError("accepted " + case)


if __name__ == "__main__":
    third, kit, subject = map(Path, sys.argv[1:])
    actual, expected = subject.read_bytes(), reconstruct(third, kit)
    verify(actual, expected)
    challenge(actual, expected)
    print(SUBJECT, "reconstructed")
