"""Rebind reviewed wording without silently changing any substantive claim field."""

from copy import deepcopy
from commons_engine import digest, encode, parse
from .registry_epochs import require

NAMES = (
    "authority-compare",
    "authority-dependencies",
    "authority-gaps",
    "authority-get",
    "authority-historical",
    "authority-receipt",
    "authority-search",
    "guard-arguments",
    "guard-decisive",
    "guard-exclusion",
    "guard-refresh",
    "guard-replay",
    "guard-trace",
    "metrology-repeat",
    "metrology-vary",
    "process-approval",
    "process-extension",
    "process-rebind",
    "process-reference",
    "process-replay",
    "prov-generation",
    "resource-cpu",
    "resource-extrapolate",
    "resource-warmup",
    "sampling-replay",
    "sampling-replicate",
    "sensitivity-coexistence",
    "uncertainty-coverage",
    "uncertainty-precision",
)
REGISTRY = "554f06583f1b2d2c31882030512d12d30a4f8de4b193202975fe07562c13d025"
SUPPLEMENT = "d29a790da9044882305537e93d94c713eabe535f1e05922c69b3cec709d936a4"
RESOLUTION = "6f32f8258f15378d905b92c84239f04c73f35ea3a27537bf8a3b70f72cfea04b"
STRUCTURE = "562527ae0f017decd3edf8cca92d4776ca98fa0bac091860a600609b926712fb"


def record(ref):
    return "sces/records/{kind}/{id}--{revision}.json".format(**ref)


def ref(kind, name, revision):
    return dict(kind=kind, id=name, revision=revision)


def replace(spec, registry, name):
    """Apply one verified successor to a private copy. Return its use correspondence."""
    old = ref("claim", name, 1)
    new = ref("claim", name, 2)
    a, b = record(old), record(new)
    evidence = spec["evidence"]
    pins = spec["verification"]
    artifacts = spec["artifacts"]
    bindings = spec["bindings"]
    entry = bindings.pop(a)
    require(b not in bindings and len(entry["dependencies"]) == 1, "unexpected restatement scope")

    def swap(p, q):
        require(p != q and q not in evidence and evidence.pop(p).encode() == registry[p],
                "prior record mismatch")
        evidence[q] = registry[q].decode()
        return parse(registry[p]), parse(registry[q])

    first, second = swap(a, b)
    require(first["statement"] != second["statement"] and second["statement"].strip()
            and encode(first | dict(statement=second["statement"], revision=2)) == encode(second)
            and first["id"] == name and first["revision"] == 1, "claim scope changed")
    edge, = entry["dependencies"]
    dep = parse(registry[edge])
    edge2 = record(dep | dict(revision=2))
    prior, current = swap(edge, edge2)
    require(prior["basis"]["kind"] == "source" and prior["claim"] == old
            and encode(prior | dict(claim=new, revision=2)) == encode(current),
            "source binding changed")
    predecessor = entry["disposition"]
    supersession = record(ref("disposition", name, 2))
    event = parse(registry[supersession])
    successor = record(ref("disposition", name + "-r2", 1))
    before, after = swap(predecessor, successor)
    require(event["target"] == before["target"] == old and event["successor"] == after["target"] == new
            and event["evidence"] == "superseded" and record(event["replaces"]) == predecessor
            and before["evidence"] == after["evidence"] == "supported"
            and after["verification"] == "independently-reviewed", "wrong succession")

    executions = set()
    for field, phase in (("research", "research"), ("review", "independent-review")):
        retired, active = record(before[field]), record(after[field])
        require(pins.pop(retired) == digest(registry[retired]) and active not in pins,
                "wrong previous verification")
        result = parse(registry[active])
        require(result["phase"] == phase and result["conclusion"] == "supported"
                and result["claim"] == new and result["claim_sha256"] == digest(registry[b])
                and [record(v["dependency"]) for v in result["assessments"]] == [edge2],
                "wrong new verification")
        executions.add(result["run"]["execution"])
        pins[active] = digest(registry[active])
        previous = parse(registry[retired])["run"]["trace"]["path"]
        owners = artifacts[previous]["owners"]
        owners.remove(retired)
        if not owners:
            del artifacts[previous]
        trace = result["run"]["trace"]
        key = trace["path"]
        signature = dict(sha256=digest(registry[key]), size=len(registry[key]))
        item = artifacts.setdefault(key, dict(signature, owners=[]))
        require(item == dict(signature, owners=item["owners"]) and signature["sha256"] == trace["sha256"]
                and active not in item["owners"], "trace drift")
        item["owners"] = sorted([*item["owners"], active])
    require(len(executions) == 2, "shared execution")
    changes = []
    for use in entry["uses"]:
        prior = digest(encode(use))
        if use.get("use") == first["statement"]:
            use["use"] = second["statement"]
        changes.append(dict(index=use["original_index"], before=prior, after=digest(encode(use))))
    entry.update(dependencies=[edge2], disposition=successor)
    bindings[b] = entry
    return dict(previous=a, current=b, supersession=supersession, occurrences=changes)


def rebind(original, registry, names):
    """Use only after the full registry and exact input set passed SCES validation."""
    spec = deepcopy(original)
    require(names and len(set(names)) == len(names), "ambiguous revision set")
    links = [replace(spec, registry, name) for name in sorted(names)]
    for key in ("bindings", "evidence", "verification"):
        require(len(spec[key]) == len(original[key]), "incomplete " + key)
    rendered = encode(spec)
    for link in links:
        require(encode(parse(registry[link["previous"]])["statement"])[1:-2] not in rendered,
                "retired statement retained")
    resolution = dict(predecessor=original["resolution"], links=links)
    spec["resolution"] = digest(encode(resolution))
    return spec, resolution


def project(ancestor, implementation, source, edition, registry, names):
    """Reconstruct the predecessor and emit a distinct, still provisional projection."""
    from . import operational as op
    from .structure_reconstruction import SUBJECT
    doc, files, routing = op.project(ancestor, implementation, source, edition)
    require(digest(op.structure(doc, files, routing)) == SUBJECT, "different predecessor structure")
    profile = parse(files[op.FILE])
    records = profile["records"]
    identity, = (key for key, item in records.items() if item["kind"] == "specification")
    path = "measurement/records/" + identity + ".json"
    spec, resolution = rebind(parse(files[path]), registry, names)
    files[path] = encode(spec)
    files_to_update = {path, op.FILE}
    changes = {name: ("1", "2") for name in names}
    changes[op.POLICY] = ("4", "5")
    for name, (old, new) in changes.items():
        item = doc["evidence"][name]
        require(item["revision"] == old, "wrong prior evidence revision")
        item["revision"] = new
    for row in doc["records"]:
        key = row["id"]
        entry = records[key]
        entry["revision"] = row["facts"]["revision"]["value"] = 5
        if key == identity:
            row["facts"]["body_sha256"]["value"] = digest(files[path])
        for edge in entry["links"]:
            require(edge["external"] is None and edge["revision"] == 4, "unrecognized edge")
            edge["revision"] = 5
        for refs in entry["evidence"].values():
            for name in refs.keys() & changes.keys():
                old, new = changes[name]
                require(refs[name] == old, "wrong field revision")
                refs[name] = new
    files[op.FILE] = encode(profile)
    for key in files_to_update:
        doc["attachments"][key] = digest(files[key])
    op.Engine(doc)
    return doc, files, routing, resolution


def rebuild(archive, engine, source, registry):
    from . import operational as op
    pins = {name: digest(raw) for name, raw in registry.items()}
    require(digest(encode(pins)) == REGISTRY, "unexpected pre-structure registry")
    lib, implementation = op.library(engine)
    doc, files, routes, ledger = project(archive, implementation, source,
                                         "1.0.0-candidate.5", registry, NAMES)
    manifest = op.structure(doc, files, routes)
    require(digest(manifest) == STRUCTURE and digest(encode(ledger)) == RESOLUTION,
            "restatement mismatch")
    return {"structure.json": manifest, "resolution.json": encode(ledger),
            "foundation.zip": op.package_bytes(doc, files), "library.zip": lib}


if __name__ == "__main__":
    from pathlib import Path
    import sys
    from . import companion
    from .registry_epochs import BASE
    source, third, engine, destination = sys.argv[1:]
    paths = companion.inventory(source)
    inputs = companion.blobs(paths, {p for p in paths if p.startswith("sces/")})
    output = Path(destination).resolve()
    require(not output.is_relative_to(BASE.resolve()), "external output required")
    artifacts = rebuild(Path(third).read_bytes(), Path(engine).resolve(), source, inputs)
    output.mkdir()
    for key, raw in artifacts.items():
        with (output / key).open("xb") as stream:
            stream.write(raw)
        print(digest(raw), key)
