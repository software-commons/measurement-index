"""Bind the exact selected evidence to the fourth descriptive projection."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from commons_engine import Engine, digest, encode, package_bytes, parse
from measurement.product import FILE, Input
from measurement import reference_reader
from .. import active_traces, scoped_review
from ..obligation_review import read_bodies
from ..selection_lab import SELECTION, require
from ..selection_projection import read, reference
from . import combined_lab as lab, operational as op, registry_epochs as epochs, fifth

MAP = epochs.CLAIM[1]
POLICY = "efaa64cf272f219f03ea78433f0db3d05182d8a3"
CHECKER = "tools/qualification/knowledge.py"
PINNED = {
    CHECKER: "16ea11d82c2a55c740d14f351f7bb9874667a90e99e68422d0bee58d9052ceba",
    "knowledge/v1/schema.json": "9ba26690d6f853d7bf1b0aa1a6e79b1485642e3b70afe4481ed23fc0c42a14ef",
}


def extract(policy, destination):
    """Use the exact Git blobs on hosts with either checkout newline convention."""
    for path, pin in PINNED.items():
        data = subprocess.check_output(["git", "--no-replace-objects", "-C", str(policy),
                                        "cat-file", "blob", POLICY + ":" + path])
        require(digest(data) == pin, "checker drift")
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(data)
    return destination / CHECKER


def selection(root, pin, ancestor, target=lab):
    report, rows = active_traces.active(root, pin)
    actual = parse(read(root, SELECTION))
    keys = [(c["kind"], c["id"], c["revision"]) for c in report["claims"]]
    require(encode(actual) == encode(target.choice(keys, report["evaluated_at"])), "selection scope")
    files = epochs.inventory(root)
    for path in (SELECTION, target.REPORT, target.FOLDER + "claims.json"):
        del files[path]
    historical = target is lab
    (epochs.partition_four if historical else epochs.partition)(files)
    spec = read_bodies(ancestor)["specification"]
    if not historical:
        spec = fifth.revised(spec, {p: read(root, p) for p in files})
    scientific = [r for r in rows if r["claim"]["id"] != MAP]
    claims = active_traces.texts(root, spec, scientific)
    claim_path = "sces/records/claim/" + MAP + "--1.json" if historical else fifth.CLAIM_PATH
    claims[claim_path] = files[claim_path]
    expected = sorted((parse(read(root, k)) for k in claims), key=lambda c: c["id"])
    require(len(expected) == 219 and encode(expected) == encode([r["claim"] for r in rows])
            and encode(report["claims"]) == encode([reference(c) for c in expected]),
            "different selected claims")
    paths = (set(spec["evidence"]) | set(spec["verification"]) | set(spec["artifacts"])
             | (epochs.ADDITIONS if historical else fifth.SELECTED) | {"sces/adoption.json"})
    require(len(paths) == (1274 if historical else 1278) and digest(encode({p: files[p] for p in paths})) == report["inputs_sha256"],
            "evidence closure mismatch")
    require(report["coverage"] == dict(selected=219, registered=246 if historical else 276, dependencies=252)
            and sum(len(r["dependencies"]) for r in rows) == 252, "unexpected scope")
    return report


def replace_basis(items):
    require(items.count(op.POLICY) == 1 and MAP not in items, "unexpected policy use")
    items[items.index(op.POLICY)] = MAP


def describe(doc, files, routing, manifest, historical=True):
    """Bind recorded keys only. Authorizations and discretionary choices are outside this output."""
    revision, evidence = ("4", "1") if historical else ("5", "2")
    require(digest(manifest) == (epochs.SUBJECT if historical else fifth.words.STRUCTURE)
            and op.structure(doc, files, routing) == manifest,
            "unreviewed structural values")
    require(doc["evidence"][op.POLICY] == dict(locator=op.RULE, revision=revision, status="policy"),
            "different structural basis")
    routing["policy"] = dict(key=op.POLICY, revision=revision, status="policy",
                             applies_to=["allocation-choice", "prerequisite-choice", "routing-choice"],
                             admission="unqualified")
    doc["evidence"][MAP] = dict(locator="sces:claim/" + MAP, revision=evidence, status="provisional")
    for row in doc["records"]:
        replace_basis(row["evidence"])
        for part in [*row["facts"].values(), *row["links"]]:
            replace_basis(part["evidence"])
    for operation in doc["rules"]["operations"].values():
        require(operation["evidence"] == [op.POLICY, "authority-" + operation["kind"]],
                "unexpected rule basis")
        replace_basis(operation["evidence"])
    profile = parse(files[FILE])
    for record in profile["records"].values():
        for mapping in record["evidence"].values():
            require(mapping.pop(op.POLICY) == revision and MAP not in mapping, "field basis")
            mapping[MAP] = evidence
    files[FILE] = encode(profile)
    doc["attachments"][FILE] = digest(files[FILE])
    doc["coverage"]["limitations"].extend([
        "mi-local-structure remains policy for choosing allocations, prerequisites and routes.",
        "Queries report recorded values only. Withhold qualification for any reliance on those choices.",
        "Structural evidence describes the recorded mapping only. No normative force or scientific authority.",
        "Detached selection rehearsal only. No operational permission or publication."])


def project(ancestor, implementation, manifest, report, target=lab, registry=None):
    require(report.get("outcome") == "structure-and-recorded-review-qualified"
            and report.get("synthetic") is False and report.get("source_commit") == target.SOURCE
            and report.get("release") == target.RELEASE and report.get("dataset_version") == target.EDITION,
            "expected matching qualification report")
    if target is lab:
        doc, files, routing = op.project(ancestor, implementation, target.SOURCE, target.EDITION)
    else:
        doc, files, routing, links = fifth.words.project(
            ancestor, implementation, target.SOURCE, target.EDITION, registry, fifth.words.NAMES)
        require(digest(encode(links)) == fifth.words.RESOLUTION, "changed resolution")
    describe(doc, files, routing, manifest, target is lab)
    if target is not lab:
        limitations = doc["coverage"]["limitations"]
        require(limitations[0] == "Pre-seal. All evidence uses await independent publication review."
                and limitations[-1] == "Detached selection rehearsal only. No operational permission or publication.",
                "different development limitations")
        doc["coverage"]["limitations"] = [
            "Pre-seal states describe the original investigation. They confer no authority.",
            *limitations[1:-1],
            "Use requires separate verification, release approval and applicable host decisions."]
    evidence = doc["evidence"]
    require(len(report["claims"]) == 219 and
            {v["id"] for v in report["claims"]} == evidence.keys() - {op.POLICY}, "different evidence set")
    for ref in report["claims"]:
        key = ref["id"]
        require(ref["kind"] == "claim" and type(ref["revision"]) is int and
                evidence[key] == dict(status="provisional", revision=str(ref["revision"]),
                                      locator="sces:claim/" + key), "unsupported evidence")
        evidence[key]["status"] = "supported"
    Engine(doc)
    return package_bytes(doc, files), digest(encode(doc)), routing


def cases(raw, historical=True):
    """Translate the reviewed third-edition oracle, independently of the package under test."""
    require(digest(raw) == scoped_review.CASES, "case input drift")
    revision = 4 if historical else 5
    rows = parse(raw)
    for row in rows:
        op_name = row["operation"]
        value = row["expect"]["value"]
        if op_name == "lookup":
            value["facts"]["revision"]["value"] = revision
        elif op_name == "compare":
            value["revision"].update(left=revision, right=revision)
        elif op_name in ("select", "check") and row["case"] in ("negative", "boundary"):
            row["inputs"]["minimum"] += revision - 3
    result = encode(rows).replace(b'"mi-local-structure"', b'"mi-structural-map"')
    if not historical:
        # The lookup and both comparison sides address the revised specification.
        prior = b"0faa9d79357e848b09b918cf3c71742bc7d1778d67a5aaa4f01e29294ac3dcad"
        current = b"40637fc8e21500cc6e77c071fcfad2eb0c89e01021f2661637700a2805c17867"
        require(result.count(prior) == 3, "specification case coverage")
        result = result.replace(prior, current)
    expected = ("123c3321aa07046a7e93518eeed816aa036de9141264217609e7b5cbba6cc186" if historical
                else "93e532777888f3f18982f5711fbb3fc5f0809ff9038b9e355264a816362fc5d6")
    require(digest(result) == expected, "unexpected translated cases")
    return result


def no_authority(path, identity, routes):
    source = Input(path, identity, lab.REPOSITORY, tuple(scoped_review.base.SPACES))
    installed = routes["implementation"]
    for operation in op.OPS:
        options = dict(use="check", installed={operation: installed},
                       semantics=[digest(encode(r)) for r in routes["semantics"]],
                       computations=[digest(encode(installed))])
        check = reference_reader.read(routes["targets"]["duration"], operation, b"{}\n",
                                      refresh=lambda: (source, options), resolve_support=None)
        start = check["start"]
        require(check["result"] is None and start["outcome"] == "unauthorized"
                and start["inspection"]["capability"] == "features-present"
                and {r["reason"] for r in start["issues"]} ==
                {"no-receipt", "no-trusted-decision", "unqualified"}, "unexpected authority")


def adverse(root, checker, artifact, tests, pin, target=lab):
    """Exercise the official reader's active-selection boundary on disposable copies."""
    with TemporaryDirectory() as temp:
        copy = Path(temp).resolve()
        for path in ("sces/adoption.json", target.REPORT, target.FOLDER + "claims.json", SELECTION):
            dest = copy / path
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(read(root, path))

        def refused(expected, error):
            result = subprocess.run([sys.executable, "-I", "-B", str(checker), str(artifact),
                                     str(tests), "--index", str(copy), "--report-sha256", expected],
                                    capture_output=True, text=True)
            require(result.returncode == 2 and result.stderr.strip().endswith(error),
                    result.stderr or "unexpected acceptance")

        refused("0"*64, "unexpected SCES report digest")
        advisory = copy / "sces/advisories" / (target.RELEASE + ".json")
        advisory.parent.mkdir()
        advisory.write_bytes(encode(dict(report=dict(path=target.REPORT, sha256=pin),
                                         affected=parse(read(copy, SELECTION))["claims"],
                                         recorded=lab.stamp(), reason="Disposable reader check only.")))
        refused(pin, "inactive or mismatched release")
        try:
            active_traces.active(copy, pin)
        except ValueError as exc:
            require(str(exc) == "withdrawn", "wrong withdrawal outcome")
        else:
            raise ValueError("accepted withdrawal")


def run(root, engine, policy, archive, output, pin, target=lab):
    require(not output.is_relative_to(root) and not output.is_relative_to(lab.REPO), "external output")
    ancestor = archive.read_bytes()
    report = selection(root, pin, ancestor, target)
    lib, implementation = op.library(engine)
    manifest = epochs.MANIFEST if target is lab else fifth.MANIFEST
    registry = None if target is lab else {p: read(root, p) for p in epochs.inventory(root)}
    args = ancestor, implementation, read(root, manifest), report, target, registry
    package, identity, routes = project(*args)
    require((package, identity, routes) == project(*args), "rebuild disagreement")
    corpus = cases(read(root, "research/third-cases.json"), target is lab)
    output.mkdir()
    artifact, tests = output / "foundation.zip", output / "cases.json"
    for path, data in ((artifact, package), (tests, corpus), (output / "library.zip", lib)):
        with path.open("xb") as stream:
            stream.write(data)
    with TemporaryDirectory() as temp:
        checker = extract(policy, Path(temp))
        raw = subprocess.check_output([sys.executable, "-I", "-B", str(checker), str(artifact), str(tests),
                                       "--index", str(root), "--report-sha256", pin])
        adverse(root, checker, artifact, tests, pin, target)
    checked = parse(raw)
    reader, _ = Engine.open_product(artifact, sha256=identity)
    no_authority(artifact, identity, routes)
    require(encode(checked) == encode(dict(candidate=reader.identity, interpreter=reader.identity["engine"],
            selected_bindings=219, published=False, report_sha256=pin, cases=28,
            cases_sha256=digest(corpus))), "different common result")
    require(selection(root, pin, ancestor, target) == report and artifact.read_bytes() == package
            and tests.read_bytes() == corpus and (output / "library.zip").read_bytes() == lib,
            "changed during check")
    routes.update(archive=digest(package), library=digest(lib), knowledge=identity, common=checked,
                  structure=digest(read(root, manifest)), approval=None)
    with (output / "routing.json").open("xb") as stream:
        stream.write(encode(routes))
    print(digest(package), digest(corpus), digest(encode(routes)))


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:6]), sys.argv[6])
