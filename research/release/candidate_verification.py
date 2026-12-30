"""Check a first selection from trusted source code and exercise its delivered product."""

from pathlib import Path
import re
import sys

from commons_engine import digest, encode, parse, read_package

from . import combined_traces as traces
from .first_edition import Edition, custody, require, read, SELECTION


def selected(root, base, head, pin):
    require(re.fullmatch("[a-f0-9]{64}", pin) and pin != "0"*64, "external report digest required")
    target = Edition(base)
    require(head != base, "selection must follow source")
    tree = custody(root, base, head)
    raw = read(root, target.REPORT)
    require(digest(raw) == pin, "different evaluation")
    report = parse(raw)
    publication = read(root, SELECTION)
    claims = read(root, target.FOLDER + "claims.json")
    require(report["selection_sha256"] == digest(publication)
            and report["artifacts"] == [dict(path=target.FOLDER + "claims.json", sha256=digest(claims))]
            and report["source_commit"] == base and report["dataset_version"] == target.EDITION
            and report["release"] == target.RELEASE and report["synthetic"] is False
            and report["outcome"] == "structure-and-recorded-review-qualified",
            "different selection")
    keys = [(r["kind"], r["id"], r["revision"]) for r in report["claims"]]
    require(len(keys) == len(set(keys)) == 219
            and encode(parse(publication)) == encode(target.choice(keys, report["evaluated_at"])),
            "different scope")
    return tree


def expected_product(reference, source):
    require(digest(encode(reference)) == traces.DOCUMENT, "unexpected reference projection")
    from .restatement import NAMES
    require(reference["evidence"]["mi-local-structure"]["revision"] == "4", "wrong policy edition")
    reference["evidence"]["mi-local-structure"]["revision"] = "5"
    for key in (*NAMES, "mi-structural-map"):
        require(reference["evidence"][key]["revision"] == "1", "unexpected reference revision")
        reference["evidence"][key]["revision"] = "2"
    for row in reference["records"]:
        require(row["facts"]["revision"]["value"] == 4, "wrong predecessor revision")
        row["facts"]["revision"]["value"] = 5
    spec, = (row for row in reference["records"] if row["facts"]["kind"]["value"] == "specification")
    identity = "40637fc8e21500cc6e77c071fcfad2eb0c89e01021f2661637700a2805c17867"
    spec["facts"]["body_sha256"]["value"] = identity
    reference["attachments"]["measurement/records/" + spec["id"] + ".json"] = identity
    reference["attachments"]["measurement/profile.json"] = (
        "5267490be2e08b5dad6c8cbfbe028f016d64f610bfc13b1e96c329279ab262c1")
    reference["source"] = source
    for item in (reference, reference["rules"], reference["schema"]):
        item["edition"] = Edition.EDITION
    limits = reference["coverage"]["limitations"]
    limits[0] = "Pre-seal states describe the original investigation. They confer no authority."
    limits[-1] = "Use requires separate verification, release approval and applicable host decisions."
    return reference


def exercise(folder, reference, source, head, report, manifest, tree, output):
    data = read(folder, "candidate.json")
    require(digest(data) == manifest, "different manifest")
    record = parse(data)
    require(record["source"] == source and record["candidate"] == head and source != head
            and record["tracked_blobs"] == tree and record["selection"][Edition.REPORT] == report
            and record["approval"] is None, "different candidate")
    baseline = reference / "foundation.zip"
    require(digest(baseline.read_bytes()) == traces.ARCHIVE, "different rehearsal")
    expected = expected_product(read_package(baseline), source)
    require(digest(encode(expected)) == record["document"], "unreviewed product change")
    result = traces.check(folder, record["files"]["foundation.zip"], record["document"])
    require(len(result["runs"]) == 28 and len(result["challenges"]) == 29
            and len(result["changes"]) == 42 and len(result["guards"]) == 28, "incomplete replay")
    raw = encode(result)
    with output.open("xb") as stream:
        stream.write(raw)
    return digest(raw)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "selected":
        print(selected(Path(args[0]).resolve(), *args[1:]))
    elif mode == "exercise":
        print(exercise(Path(args[0]).resolve(), Path(args[1]).resolve(), *args[2:-1],
                       Path(args[-1]).resolve()))
    else:
        raise ValueError("unknown verification mode")
