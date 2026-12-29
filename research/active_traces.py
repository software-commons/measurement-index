"""Check exact response continuity on a separately selected revision-three projection."""

from copy import deepcopy
from pathlib import Path
import re
import subprocess
import sys

from commons_engine import Engine, digest, encode, parse, read_package
from . import scoped_review as scoped
from .selection_lab import BUNDLE, REPOSITORY, SELECTION, require
from .selection_projection import read
from .selection_withdrawal import CHECKER, SCHEMA


def active(root, expected):
    raw = read(root, SELECTION)
    choice = parse(raw)
    release = choice["release"]
    require(isinstance(release, str) and re.fullmatch("[a-z0-9][a-z0-9-]+", release), "release name")
    advisory = root / "sces/advisories" / (release + ".json")
    require(advisory.parent.resolve() == advisory.parent and not advisory.is_symlink()
            and not advisory.exists(), "withdrawn")
    folder = "sces/releases/" + release + "/"
    data = read(root, folder + "qualification.json")
    require(digest(data) == expected, "report digest")
    report = parse(data)
    require(report["selection_sha256"] == digest(raw)
            and all(encode(report[k]) == encode(v) for k, v in choice.items())
            and report["repository"] == REPOSITORY and report["policy_sha256"] == BUNDLE
            and report["outcome"] == "structure-and-recorded-review-qualified"
            and report["synthetic"] is False, "selection mismatch")
    path = folder + "claims.json"
    claims = read(root, path)
    require(report["artifacts"] == [dict(path=path, sha256=digest(claims))], "claim artifact")
    return report, parse(claims)


def texts(root, spec, rows):
    embedded = spec["evidence"]
    for path, text in embedded.items():
        require(read(root, path) == text.encode(), "registry drift")
    expected = {}
    for row in rows:
        claim = row["claim"]
        path = f"sces/records/claim/{claim['id']}--{claim['revision']}.json"
        require(path in embedded and path not in expected
                and encode(parse(embedded[path].encode())) == encode(claim), "claim text")
        expected[path] = digest(embedded[path].encode())
    require(expected.keys() == spec["bindings"].keys(), "claim scope")
    return expected


def bindings(report, rows, profile, evidence):
    expected = {}
    for item in rows:
        claim = item["claim"]
        key, revision = claim["id"], claim["revision"]
        require(key not in expected and key != scoped.base.POLICY and claim["kind"] == "claim"
                and type(revision) is int and revision > 0, "claim identity")
        expected[key] = revision
        require(evidence[key] == dict(status="supported", locator="sces:claim/" + key,
                                      revision=str(revision)), "claim substitution")
    refs = [dict(kind="claim", id=k, revision=v) for k, v in sorted(expected.items())]
    require(encode(refs) == encode(report["claims"]) and
            set(evidence) == set(expected) | {scoped.base.POLICY}, "selection coverage")
    total = 0
    used = set()
    for record in profile["records"].values():
        for mapping in record["evidence"].values():
            for name, revision in mapping.items():
                require(evidence[name]["revision"] == revision, "field revision")
                used.add(name)
                total += 1
    require(used == set(evidence), "unmapped evidence")
    return total


def continuity(doc, report):
    original = deepcopy(doc)
    require(doc["dataset"] == report["dataset"]
            and doc["source"] == report["source_commit"]
            and doc["edition"] == doc["schema"]["edition"] == doc["rules"]["edition"]
            == report["dataset_version"], "edition drift")
    original["source"] = scoped.package.SOURCE
    original["edition"] = original["schema"]["edition"] = original["rules"]["edition"] = scoped.package.EDITION
    for key, claim in original["evidence"].items():
        if key != scoped.base.POLICY:
            require(claim["status"] == "supported", "unselected evidence")
            claim["status"] = "provisional"
    limits = original["coverage"]["limitations"]
    if limits and limits[-1] == "Unpublished local SCES rehearsal only. No grants.":
        limits.pop()
    require(digest(encode(original)) == scoped.DOCUMENT, "changed reviewed content")


def replay(engine, doc, reviewed):
    results = []
    for row in reviewed["runs"]:
        checked = scoped.prior.replay(engine, doc, row["case"], row["independent_trace"])
        expected = deepcopy(row["response"])
        expected["identity"] = engine.identity
        for source in expected["trace"]:
            source["identity"] = engine.identity
            source["evidence"] = {key: doc["evidence"][key] for key in source["evidence"]}
        require(encode(expected) == encode(checked["response"])
                and encode(row["population"]) == encode(checked["population"]), "response drift")
        results.append(checked)
    require(len(results) == 28, "incomplete response set")
    return results


def check(root, policy, ancestor, package, report_pin, package_pin):
    report, rows = active(root, report_pin)
    require(digest(package.read_bytes()) == package_pin, "package digest")
    checked = scoped.review(ancestor)
    doc = read_package(package)
    continuity(doc, report)
    identity = digest(encode(doc))
    engine, files = Engine.open_product(package, sha256=identity)
    total = bindings(report, rows, parse(files[scoped.base.FILE]), doc["evidence"])
    spec, = [parse(v) for k, v in files.items() if k.startswith("measurement/records/")
             and parse(v)["selector"] == "specification"]
    claims = texts(root, spec, rows)
    checker = policy / "tools/qualification/knowledge.py"
    cases = scoped.base.ROOT / "third-cases.json"
    require(digest(checker.read_bytes()) == CHECKER and digest(cases.read_bytes()) == scoped.CASES
            and digest((policy / "knowledge/v1/schema.json").read_bytes()) == SCHEMA, "checker drift")
    raw = subprocess.check_output([sys.executable, "-I", "-B", str(checker), str(package), str(cases),
                                   "--index", str(root), "--report-sha256", report_pin])
    common = parse(raw)
    expected = dict(candidate=engine.identity, interpreter=engine.identity["engine"],
                    selected_bindings=len(rows), published=False, report_sha256=report_pin,
                    cases=28, cases_sha256=scoped.CASES)
    require(encode(common) == encode(expected), "common identity")
    results = replay(engine, doc, checked)
    require(digest(package.read_bytes()) == package_pin
            and texts(root, spec, rows) == claims
            and active(root, report_pin) == (report, rows), "changed input")
    return dict(package=package_pin, report=report_pin, original=scoped.ARCHIVE,
                common=common, claims=claims, links=total, runs=results, approval=None, published=False)


if __name__ == "__main__":
    args = [Path(name).resolve(strict=True) for name in sys.argv[1:5]]
    sys.stdout.buffer.write(encode(check(*args, *sys.argv[5:])))
