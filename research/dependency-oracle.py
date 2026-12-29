"""Offline one-case reader. Run in work with mi-env/Scripts/python.exe -I -B."""
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

PINS = {
    "mi-candidate-third.zip": "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b",
    "lab-input.zip": "a949f8b0cce79bbb5d8a42c5732f2a86a8b51ac7725aac0ef68a299fa3fbbea6",
    "lab-plan.json": "18db2a5f86ca000cc62657f8ad1be0fd0dd0bdbbdedd2cee4ed7298424296109",
}
HOST = set("""
005fe2217125aea49da4642f2b9c5f06bfc3e61298ef726bf021bf9cbedffa16
45b557ae40712bc480966a6a4f34505295bc471a5ecfc9b51b44b221295ad328
89a736bba637bf39eec409dab3d2e00161a27bababb2a9af3ba74f4daf8cfa2d
a94b4f371bec9bc152e4ff6748bd6eb78b09f3d09901f22b8c248ad6f9ebd261
de5c267212fcff6a5d6680de6a8bc23573c6228a71f898445a7c1ed3086a8989
ec5be8ece6d92200e828010576ce77479518b870aee0a1b1df82d3efffb2ec63
""".split())
KERNEL = {"5f277e43d1f845d206fc018b030738bb1e3dbe4eeebff0a980452b21cd6784c9"}
PROFILE = "measurement/product/1"
PLAN = "measurement/dependency-operations/1"
entries, bodies, graph, features = {}, {}, {}, {}


def check(ok, label):
    if not ok:
        raise ValueError(label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode()


def parse(raw):
    obj = json.loads(raw.decode())
    check(canonical(obj) == raw, "canonical encoding")
    return obj


def read(name):
    raw = Path(name).read_bytes()
    check(sha(raw) == PINS[name], name)
    return raw


def pin(ref):
    check(set(ref) == {"id", "revision", "sha256"} and ref["id"].strip()
          and 1 <= ref["revision"] <= 2147483647 and re.fullmatch("[a-f0-9]{64}", ref["sha256"]), ref)
    key = (ref["id"], ref["revision"])
    check(features.setdefault(key, ref) == ref, key)
    return sha(canonical(ref))


def package(name, owner, namespaces, foundation=None):
    with zipfile.ZipFile(io.BytesIO(read(name))) as archive:
        files = {n: archive.read(n) for n in archive.namelist()}
        check(len(files) == len(archive.infolist()), "duplicate member")
    raw = files.pop("knowledge.json")
    doc = parse(raw)
    check(doc["attachments"] == {n: sha(v) for n, v in files.items()}, "attachment manifest")
    profile = parse(files.pop("measurement/profile.json"))
    check(profile["profile"] == doc["schema"]["id"] == PROFILE
          and doc["contract"] == "software-commons/1.0"
          and doc["rules"]["operations"]["lookup"]["kind"] == "get"
          and profile["projection"] == "identity-only"
          and profile["limits"] == dict(depth=32, edges=4096, records=4096)
          and profile["foundation"] == foundation and profile["owner"] == owner
          and profile["namespaces"] == namespaces, name)
    identity = dict(owner=owner, dataset=doc["dataset"], edition=doc["edition"], digest=sha(raw))
    prefix = sha(raw) + "/"
    rows = {r["id"]: r for r in doc["records"]}
    check(len(rows) == len(doc["records"]) and rows.keys() == profile["records"].keys(), "inventory")
    entries.update({prefix+i: v for i, v in profile["records"].items()})
    for i, row in rows.items():
        a = prefix + i
        ent = entries[a]
        data = files.pop("measurement/records/" + i + ".json")
        body = bodies[a] = parse(data)
        facts = {k: ent[k] for k in ("namespace", "kind", "revision")}
        facts["body_sha256"] = sha(data)
        check(re.fullmatch("[0-9a-f]{32}", i) and ent["namespace"] in namespaces
              and facts == {k: v["value"] for k, v in row["facts"].items()}, a)
        check(body and body.keys() == ent["evidence"].keys(), a)
        for refs in ent["evidence"].values():
            check(refs and all(k in row["evidence"] and doc["evidence"][k]["revision"] == v
                               for k, v in refs.items()), a)
        for part in ("schema", "rule"):
            pin(ent[part])
        check(len(ent["operations"]) == 1, a)
        for op, req in ent["operations"].items():
            check(op.strip() and set(req) == {"required", "optional", "computation"}
                  and req["required"], a)
            for refs in req.values():
                check(len({pin(r) for r in refs}) == len(refs), a)
        graph[a] = []
        for link, common in zip(ent["links"], row["links"], strict=True):
            target = (foundation["digest"] + "/" if foundation else prefix) + link["id"]
            role = "quantity" if foundation else "needs"
            check(link["dependency"] is True and link["role"] == common["relation"] == role
                  and link["id"] == common["id"] and link["external"] == foundation
                  and common.get("external") == (None if not foundation else
                      {k: v for k, v in foundation.items() if k != "owner"})
                  and all(link[k] == entries[target][k] for k in ("namespace", "kind", "revision"))
                  and target not in graph[a], a)
            graph[a].append(target)
    check(not files, "extra files")
    return identity


def walk(a, stack=()):
    check(a not in stack and len(stack) < 32, a)
    result = {a}
    for b in graph[a]:
        result.update(walk(b, stack + (a,)))
    return result


def duration(root, owner):
    target, = graph[root]
    b = bodies[target]
    lab = bodies[root]
    raw = b["definition"].encode()
    d = parse(raw)
    check(lab["quantity"] == b["sha256"] == sha(raw) and b["selector"] == "ref/duration"
          and d["owner"] == owner and d["id"] == "duration" and d["namespace"] == "reference"
          and d["revision"] == 3 and d["operations"] == ["subtract", "convert"]
          and lab["method"] == "Maximum minus minimum of a nonempty complete list of recorded durations."
          and lab["requires"] == "One event protocol, resolution and common millisecond basis.", target)
    rule = b["design"]["rule"]
    check(sha(canonical(rule)) == b["design"]["sha256"]
          and rule["use"] == "strict-design/duration/" + sha(raw)
          and all(v["meaning"] == rule["use"] + "/" + k for k, v in rule["conditions"].items()), "design")
    spec, = [bodies[a] for a in graph[target] if bodies[a]["kind"] == "specification"]
    check({"op/"+op for op in d["operations"]} <= {bodies[a]["selector"] for a in graph[target]}, target)
    for item in d["evidence"]:
        claim = item["claim"]
        path = "sces/records/claim/{id}--{revision}.json".format(**claim)
        check(sha(spec["evidence"][path].encode()) == claim["sha256"]
              and any(u.get("reference") == b["selector"] and u["definition"] == sha(raw)
                      and u["use"] == item["use"] for u in spec["bindings"][path]["uses"]), path)
    return dict(address=target, definition=sha(raw), claims=len(d["evidence"]), design=b["design"]["sha256"])


def assess(calls, meanings, computations):
    sem, comp, absent = set(), set(), []
    for a, ops in calls.items():
        ent = entries[a]
        sem.update(pin(ent[k]) for k in ("schema", "rule"))
        for op in ops:
            if op not in ent["operations"]:
                absent.append(a)
                continue
            req = ent["operations"][op]
            sem.update(map(pin, req["required"]))
            comp.update(map(pin, req["computation"]))
    status = ("unsupported-interpretation" if absent or sem - meanings else
              "unsupported-computation" if comp - computations else "features-present")
    return dict(status=status, undeclared=sorted(absent), missing_meanings=sorted(sem - meanings),
                missing_computations=sorted(comp - computations))


def main():
    base = package("mi-candidate-third.zip", "software-commons/measurement-index",
                   ["operation", "reference", "specification", "theory"])
    lab = package("lab-input.zip", "synthetic-interval-lab", ["methods"], base)
    edges = sum(map(len, graph.values()))
    check(len(graph) <= 4096 and edges <= 4096, "graph limits")
    for a in graph:
        walk(a)
    root, = [a for a in graph if a.startswith(lab["digest"] + "/")]
    reference = duration(root, base["owner"])
    closure = walk(root)
    operation, = entries[root]["operations"]
    shared = closure - {root}
    check(all(set(entries[a]["operations"]) == {"inspect"} for a in shared), "shared declaration")
    calls = {a: [operation if a == root else "inspect"] for a in closure}
    expected = dict(profile=PLAN, root=root, calls=calls)
    check(parse(read("lab-plan.json")) == expected, "plan differs from required calls")
    cases = {name: assess(calls, s, c) for name, s, c in [
        ("complete", HOST, KERNEL), ("empty_meanings", set(), KERNEL),
        ("empty_computations", HOST, set()), ("both_missing", set(), set())]}
    cases["legacy"] = assess({a: [operation] for a in closure}, HOST, KERNEL)
    for name, replacement in [("omission", []), ("extra", sorted(["inspect", operation]))]:
        altered = calls.copy()
        if replacement:
            altered[reference["address"]] = replacement
        else:
            del altered[reference["address"]]
        trial = dict(expected, calls=altered)
        check(trial != expected, name)
        cases[name] = dict(plan_sha256=sha(canonical(trial)), exact_plan=False,
                           target=reference["address"], operations=replacement,
                           capability=assess(altered, HOST, KERNEL) if replacement else None)
    report = dict(inputs=PINS, packages=[base, lab], records=len(graph), edges=edges,
                  reference=reference, plan=expected, closure_records=len(closure),
                  closure_edges=sum(len(graph[a]) for a in closure), cases=cases,
                  features={pin(v): v for v in features.values()},
                  authority=dict(receipts=[], decision=None, release=False))
    Path("dependency-oracle.json").write_bytes(canonical(report))


if __name__ == "__main__":
    main()
