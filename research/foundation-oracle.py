"""Independent, edition-specific expected values. Run with Python 3 from any directory."""
import hashlib
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
PIN = "ecad73c7a3a74093508965265b181c73af5dc779efde73b952245cd14f22e8df"
archive = (ROOT / "mi-candidate-first.zip").read_bytes()
if hashlib.sha256(archive).hexdigest() != PIN:
    raise ValueError("Different archive. Review every oracle before changing this pin.")
with zipfile.ZipFile(io.BytesIO(archive)) as package:
    doc = json.loads(package.read("knowledge.json").decode("utf-8"))
records = {r["aliases"][0] if r["aliases"] else "spec": r for r in doc["records"]}
assert len(records) == len(doc["records"]) == 116
assert {r["facts"]["revision"]["value"] for r in records.values()} == {1}
assert {e["status"] for e in doc["evidence"].values()} == {"provisional", "policy"}
ids = {key: r["id"] for key, r in records.items()}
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
             namespace=kinds, revision=pair(1, 1, True)), left=ids[a], right=ids[b])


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
    ("positive", 0, sample, True), ("negative", 2, mean, False),
    ("boundary", 1, "21", True), ("conflict", 9007199254740991, weighted, False),
]:
    add("select", category, dict(matched=all_ids if passes else [],
                                 excluded=[] if passes else all_ids, unresolved=[]),
        minimum=minimum)
    add("check", category, passes, id=ids[key], minimum=minimum)

assert {c["operation"] for c in cases} == set(doc["rules"]["operations"])
assert len({(c["operation"], c["case"]) for c in cases}) == len(cases) == 28
assert len({(c["operation"], json.dumps(c["inputs"])) for c in cases}) == 28
raw = (json.dumps(cases, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
(ROOT / "foundation-cases.json").write_bytes(raw)
print(hashlib.sha256(raw).hexdigest())
