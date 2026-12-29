"""Replay the exact review ZIP with a separately pinned interpretation contract."""
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import Engine, digest, encode, parse
from measurement import reviewed
from measurement.product import Input, inspect
from . import foundation as base, identities, projection_review as prior
from . import reviewed_bodies as scoped, scoped_package as package

ARCHIVE = "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b"
DOCUMENT = "f87fb3223169a304f3e6d11478cd301574c95e742b8d3ca39a18b3761810e05b"
GRAMMAR = "c46ccdb0dd0bae4a6a5f4cc040ffd8ae872ba95ff5261a08af87a9ee9d3967f2"


def inspect_archive(path):
    if digest(path.read_bytes()) != ARCHIVE:
        raise ValueError("different reviewed archive")
    engine, files = Engine.open_product(path, sha256=DOCUMENT)
    with ZipFile(path) as archive:
        doc = parse(archive.read("knowledge.json"))
    if digest(encode(doc)) != DOCUMENT or doc["source"] != package.SOURCE or doc["edition"] != package.EDITION:
        raise ValueError("different reviewed projection")
    profile = parse(files[base.FILE])
    bodies, ids = {}, {}
    for key, entry in profile["records"].items():
        body = parse(files["measurement/records/" + key + ".json"])
        slot = body["selector"]
        if slot in bodies or entry["revision"] != 3:
            raise ValueError("duplicate selector or different revision")
        bodies[slot], ids[slot] = body, key
    result = reviewed.check(bodies, owner=identities.OWNER, expected_digest=package.BODIES)
    spec = bodies[identities.SPEC]
    if (digest(spec["schemas"][scoped.SCHEMA].encode()) != GRAMMAR or
            digest(spec["guides"][scoped.RULE].encode()) != scoped.RULE_PIN):
        raise ValueError("different grammar or rule")
    required = [dict(id=identities.OWNER + "/" + name, revision=3, sha256=pin)
                for name, pin in ((scoped.SCHEMA, GRAMMAR), (scoped.RULE, scoped.RULE_PIN))]
    required.append(base.feature(base.FEATURE, base.documents()))
    semantics = [digest(encode(item)) for item in required]
    source = Input(path, DOCUMENT, identities.OWNER, tuple(base.SPACES))
    duration = ids["ref/duration"]
    cold = inspect([source], duration, "inspect")
    known = inspect([source], duration, "inspect", semantics=semantics)
    execute = inspect([source], duration, "subtract", semantics=semantics)
    if (known["capability"] != "features-present" or known["admission"] != "inspection-only"
            or len(known["dependencies"]) != 18 or cold["capability"] != "unsupported-interpretation"
            or execute["capability"] != "unsupported-interpretation"):
        raise ValueError("wrong capability or admission")
    assigned = {slot: set() for slot in ids}
    for p, binding in spec["bindings"].items():
        label = parse(spec["evidence"][p].encode())["id"]
        assigned[identities.SPEC].add(label)
        for use in binding["uses"]:
            assigned[use.get("operation") or use.get("subject") or use["reference"]].add(label)
    if doc["evidence"].keys() != assigned[identities.SPEC] | {base.POLICY}:
        raise ValueError("different evidence population")
    for slot, key in ids.items():
        record = profile["records"][key]
        if [record["schema"], record["rule"], *record["operations"]["inspect"]["required"]] != required:
            raise ValueError("different feature contract")
        row = engine.run("lookup", id=key)
        claims = assigned[slot] | {base.POLICY}
        if row["status"] != "unqualified" or set(row["value"]["evidence"]) != claims:
            raise ValueError("different record scope")
        for field, mapping in record["evidence"].items():
            expected = {base.POLICY} if field in {
                "allocation", "selector", "kind", "state", "cutoff", "sha256", "prior", "basis",
                "previous_basis", "supplemental_conflict", "artifacts", "verification", "schemas",
                "resolution"} else claims
            if mapping.keys() != expected:
                raise ValueError("different field scope " + field)
    return engine, doc, result


CASES = "5b4918aeb6479e498b99dd02bbc9dd522cfd7af4562ecd4a85414e67e63f3ed3"


def review(path):
    engine, doc, summary = inspect_archive(path)
    cases = prior.pinned(base.ROOT / "third-cases.json", CASES)
    previous = prior.pinned(base.ROOT / "second-cases.json", prior.CASES)
    traces = prior.pinned(base.ROOT / "trace-expected.json", prior.TRACES)
    runs, trials = [], {}
    for old, case, trace in zip(previous, cases, traces, strict=True):
        name, variant = old["operation"], old["case"]
        inputs = old["inputs"].copy()
        if name in ("select", "check") and variant in ("negative", "boundary"):
            inputs["minimum"] += 1
        if (case["operation"], case["case"], case["inputs"]) != (name, variant, inputs):
            raise ValueError("different test population")
        evidence = [key for key in trace["evidence"] if key in doc["evidence"]]
        runs.append(prior.replay(engine, doc, case, dict(trace, evidence=evidence)))
        if variant == "positive":
            trials[name] = prior.authority_trials(doc, case)
    if len(runs) != 28 or trials.keys() != doc["rules"]["operations"].keys() or digest(encode(doc)) != DOCUMENT:
        raise ValueError("incomplete trials or changed original")
    return dict(archive=ARCHIVE, document=DOCUMENT, bodies=package.BODIES, cases=CASES,
                runs=runs, trials=trials, summary=summary, selection=None, approval=None)


if __name__ == "__main__":
    archive, = map(Path, sys.argv[1:])
    sys.stdout.buffer.write(encode(review(archive)))
