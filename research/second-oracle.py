"""Independent, edition-specific expected values. Run with Python 3 from any directory."""
import hashlib
import io
import json
from pathlib import Path
import zipfile

if not __debug__:
    raise RuntimeError("Run without optimization to enable verification")

ROOT = Path(__file__).resolve().parent
PIN = "45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c"
archive = (ROOT / "mi-candidate-second.zip").read_bytes()
if hashlib.sha256(archive).hexdigest() != PIN:
    raise ValueError("Different archive. Review every oracle before changing this pin.")
with zipfile.ZipFile(io.BytesIO(archive)) as package:
    doc = json.loads(package.read("knowledge.json").decode("utf-8"))
records = {r["aliases"][0] if r["aliases"] else "spec": r for r in doc["records"]}
assert len(records) == len(doc["records"]) == 116
assert {r["facts"]["revision"]["value"] for r in records.values()} == {2}
assert {e["status"] for e in doc["evidence"].values()} == {"provisional", "policy"}
ids = {key: r["id"] for key, r in records.items()}
def digest(data):
    return hashlib.sha256(data).hexdigest()


with zipfile.ZipFile(io.BytesIO(archive)) as package:
    for name, expected in doc["attachments"].items():
        assert digest(package.read(name)) == expected
    profile = json.loads(package.read("measurement/profile.json"))
    bodies = {}
    for key, ident in ids.items():
        raw = package.read(f"measurement/records/{ident}.json")
        assert digest(raw) == records[key]["facts"]["body_sha256"]["value"]
        entry = profile["records"][ident]
        assert entry["revision"] == 2
        assert set(entry["operations"]) == {"inspect"}
        assert entry["operations"]["inspect"]["computation"] == []
        bodies[key] = json.loads(raw)

references = {}
descriptors = set()
for key, body in bodies.items():
    if body["kind"] == "reference":
        original = body["definition"].encode("utf-8")
        assert digest(original) == body["sha256"]
        normalized = json.dumps(json.loads(original), ensure_ascii=False,
                                sort_keys=True, separators=(",", ":")) + "\n"
        references[key] = digest(normalized.encode("utf-8"))
        assert references[key] != body["sha256"]
    elif body["kind"] == "operation":
        branches = body["branches"]
        route = body["task"]["route"]
        assert branches["conflict"] != branches["missing"]
        if route == "description":
            descriptors.add(key)
            assert branches["supported"] == "conditional-description only, never a procedure output"
            assert branches["unsupported"].startswith("always unsupported-computation")
assert descriptors == {"op/" + k for k in (
    "fit", "simulate", "prove", "specialized-test", "transcendental", "optimize")}
uses = [use for binding in bodies["spec"]["bindings"].values()
        for use in binding["uses"] if "reference" in use]
assert len(uses) == 37
assert {use["reference"] for use in uses} == set(references)
assert all(use["definition"] == references[use["reference"]] for use in uses)
print(len(references), "references verified")
all_ids = sorted(ids.values())
mean, weighted, sample = "op/mean", "op/weighted-mean", "ref/sample-mean"
discover, search = "op/discover", "op/search"
cases = []


def add(name, category, value, **inputs):
    cases.append(dict(operation=name, case=category, inputs=inputs,
                      expect=dict(status="unqualified", value=value)))


def path(*keys):
    return [ids[k] for k in keys]


def edges(*keys):
    return [dict(link=dict(evidence=["mi-local-structure"], relation="needs", id=ids[k]),
                 resolved=True, label=records[k]["label"]) for k in keys]


for category, key in [("positive", sample), ("negative", "21"), ("boundary", "spec"),
                      ("conflict", weighted)]:
    add("lookup", category, records[key], id=ids[key])

add("find", "positive", path(sample), query="REF/SAMPLE-MEAN")
add("find", "negative", [], query="*mean*")
add("find", "boundary", path("01"), query=ids["01"])
add("find", "conflict", path(mean, weighted, sample), query="MeAn")


def comparison(category, a, b, left_kind, right_kind, same_body):
    def pair(left, right, equal):
        return dict(left=left, right=right, equal=equal)

    def body(key):
        return records[key]["facts"]["body_sha256"]["value"]

    assert (body(a) == body(b)) == same_body
    kinds = pair(left_kind, right_kind, left_kind == right_kind)
    add("compare", category,
        dict(body_sha256=pair(body(a), body(b), same_body), kind=kinds,
             namespace=kinds, revision=pair(2, 2, True)), left=ids[a], right=ids[b])


comparison("positive", "20", "21", "theory", "theory", False)
comparison("negative", sample, mean, "reference", "operation", False)
comparison("boundary", "spec", "spec", "specification", "specification", True)
comparison("conflict", mean, weighted, "operation", "operation", False)

add("direct", "positive", edges("spec"), id=ids["01"])
add("direct", "negative", [], id=ids["spec"])
add("direct", "boundary", edges("spec"), id=ids["21"])
add("direct", "conflict", edges("spec", "03", "05", "06", "07", mean), id=ids[sample])
add("closure", "positive", path("spec", "21", "02"), id=ids[search])
add("closure", "negative", [], id=ids["spec"])
add("closure", "boundary", path("spec"), id=ids["21"])
add("closure", "conflict", path("spec", "20", "21"), id=ids[discover])

for category, minimum, key, passes in [
    ("positive", 0, sample, True), ("negative", 3, mean, False),
    ("boundary", 2, "21", True), ("conflict", 9007199254740991, weighted, False),
]:
    add("select", category, dict(matched=all_ids if passes else [],
                                 excluded=[] if passes else all_ids, unresolved=[]),
        minimum=minimum)
    add("check", category, passes, id=ids[key], minimum=minimum)

assert {c["operation"] for c in cases} == set(doc["rules"]["operations"])
assert len({(c["operation"], c["case"]) for c in cases}) == len(cases) == 28
assert len({(c["operation"], json.dumps(c["inputs"])) for c in cases}) == 28
raw = (json.dumps(cases, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
(ROOT / "second-cases.json").write_bytes(raw)
print(hashlib.sha256(raw).hexdigest())
