"""Local selection rehearsal only. No publication, grants or release authority."""

from collections import Counter
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import Engine, encode, package_bytes, parse

from measurement.product import Input, inspect
from .scoped_review import ARCHIVE, DOCUMENT, GRAMMAR, base, identities, scoped
from .selection_lab import (
    BUNDLE, CLAIMS, EDITION, EDITION_LIMIT, RELEASE, REPORT, REPOSITORY, RESOLUTION,
    SELECTION, SOURCE, digest, require,
)


def read(root, name):
    path = root / name
    require(path.resolve() == path and path.is_relative_to(root) and path.is_file(), "unsafe path")
    return path.read_bytes()


def reference(record):
    return {k: record[k] for k in ("kind", "id", "revision")}


def verify(root, inventory, pin):
    raw = read(root, REPORT)
    require(digest(raw) == pin, "different report")
    require(digest(inventory) == RESOLUTION, "different evidence inventory")
    scope = parse(inventory)
    report = parse(raw)
    selection = read(root, SELECTION)
    choice = parse(selection)
    advisory = root / "sces/advisories" / (RELEASE + ".json")
    require(not advisory.exists() and not advisory.is_symlink() and advisory.parent.resolve() == advisory.parent,
            "withdrawal")
    require(report["selection_sha256"] == digest(selection)
            and all(encode(report[k]) == encode(v) for k, v in choice.items()), "selection mismatch")
    require(report["source_commit"] == SOURCE and report["dataset_version"] == EDITION
            and report["release"] == RELEASE and report["dataset"] == "measurement-index"
            and report["research_cutoff"] == EDITION_LIMIT and report["repository"] == REPOSITORY
            and report["policy_sha256"] == BUNDLE and report["synthetic"] is False
            and report["outcome"] == "structure-and-recorded-review-qualified", "wrong selection")
    inputs = dict(scope["records"])
    inputs.update({p: a["sha256"] for p, a in scope["artifacts"].items()})
    inputs["sces/adoption.json"] = digest(read(root, "sces/adoption.json"))
    require(len(inputs) == 1264 and digest(encode(inputs)) == report["inputs_sha256"]
            and all(digest(read(root, p)) == value for p, value in inputs.items()), "input drift")
    claims = read(root, CLAIMS)
    require(report["artifacts"] == [{"path": CLAIMS, "sha256": digest(claims)}], "claims drift")
    rows = parse(claims)
    expected = [parse(read(root, p)) for p in scope["claims"]]
    expected.sort(key=lambda c: (c["id"], c["revision"]))
    require(len(expected) == 218 and encode([r["claim"] for r in rows]) == encode(expected)
            and encode([reference(c) for c in expected]) == encode(choice["claims"]), "claim coverage")
    require(report["coverage"] == dict(selected=218, registered=245, dependencies=251)
            and sum(len(r["dependencies"]) for r in rows) == 251, "dependency coverage")
    phases = Counter()
    for item in report["verifications"]:
        ref = item["record"]
        key = f"sces/records/verification/{ref['id']}--{ref['revision']}.json"
        require(inputs[key] == item["record_sha256"], "review digest")
        record = parse(read(root, key))
        require(reference(record) == ref and record["phase"] == item["phase"]
                and record["conclusion"] == item["result"]
                and record["run"]["execution"] == item["execution"], "review summary")
        phases[encode(record["claim"]), record["phase"]] += 1
    require(phases == Counter((encode(c), phase) for c in choice["claims"]
                              for phase in ("research", "independent-review")), "review coverage")
    return choice["claims"]


def bind(evidence, claims):
    ids = {ref["id"] for ref in claims}
    require(len(ids) == len(claims) == 218 and set(evidence) == ids | {"mi-local-structure"},
            "different evidence population")
    for ref in claims:
        key = ref["id"]
        item = evidence[key]
        require(ref["kind"] == "claim" and type(ref["revision"]) is int and ref["revision"] > 0
                and item == dict(status="provisional",
                locator="sces:claim/" + key, revision=str(ref["revision"])), "different binding")
    for key in ids:
        evidence[key]["status"] = "supported"


def project(data, claims):
    require(digest(data) == ARCHIVE, "different rehearsal ancestor")
    with ZipFile(BytesIO(data)) as archive:
        raw = archive.read("knowledge.json")
        require(digest(raw) == DOCUMENT, "different rehearsal document")
        doc = parse(raw)
        files = {name: archive.read(name) for name in doc["attachments"]}
    bind(doc["evidence"], claims)
    doc["edition"] = doc["rules"]["edition"] = doc["schema"]["edition"] = EDITION
    doc["source"] = SOURCE
    doc["coverage"]["limitations"].append("Unpublished local SCES rehearsal only. No grants.")
    Engine(doc)
    return package_bytes(doc, files), digest(encode(doc))


def admission(output, identity):
    source = Input(output, identity, identities.OWNER, tuple(base.SPACES))
    duration = "dfd5dfd44f624382ad9b16d57b61d02d"
    features = [dict(id=identities.OWNER + "/" + name, revision=3, sha256=pin)
                for name, pin in ((scoped.SCHEMA, GRAMMAR), (scoped.RULE, scoped.RULE_PIN))]
    features.append(base.feature(base.FEATURE, base.documents()))
    semantics = [digest(encode(item)) for item in features]
    for operation, understood, expected in (
            ("inspect", [], "unsupported-interpretation"),
            ("inspect", semantics, "features-present"),
            ("subtract", semantics, "unsupported-interpretation")):
        result = inspect([source], duration, operation, semantics=understood)
        require(result["admission"] == "inspection-only" and result["capability"] == expected
                and len(result["dependencies"]) == 18, "unexpected operational authority")


def run(root, inventory, pin, ancestor, output):
    claims = verify(root, inventory.read_bytes(), pin)
    data = ancestor.read_bytes()
    package, identity = project(data, claims)
    require((package, identity) == project(data, claims), "different rebuild")
    require(not any(output.is_relative_to(p) for p in (root, Path(__file__).resolve().parents[1])),
            "external output required")
    with output.open("xb") as stream:
        stream.write(package)
    Engine.open_product(output, sha256=identity)
    admission(output, identity)
    print(identity, digest(package))


if __name__ == "__main__":
    index, scope, report_pin, original, target = sys.argv[1:]
    run(Path(index).resolve(), Path(scope), report_pin, Path(original), Path(target).resolve())
