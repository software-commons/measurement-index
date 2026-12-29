"""Finite sample branch proposals with two independent answer sheets. No selection."""

from copy import deepcopy
from pathlib import Path
import sys

from commons_engine import DataError, VERSION, digest, encode
from measurement import pooling
from measurement.sample import summarize
from . import operation_briefs, sample_controls as sample
from .check_eligibility import BUNDLE, EDITION_LIMIT, assess, require_editions
from .ledger import BRANCHES, ROOT, rows
from .review_basis import ReviewBasis
from .reference_inputs import enrollment
from .reference_replay import execute

TRACE = "208861ec3ce71f7288f718580fd61df8bf83983d071d6194f9a076f621623982"
REPLAY = "9d2271c7ff46b62f165c7f133ccb5a2415daebc0e36de4ef551e6cc98a7047c8"
HEADER = "id status result numerator denominator ids ranks upper"
# Local choice of method and its limits always remain visible separately.
MATH = {"count": "finite-distinct", "sum": "scale-ratio",
        "min": "scale-ordinal aggregate-extrema", "max": "scale-ordinal aggregate-extrema",
        "mean": "summary-mean finite-center", "weighted-mean": "aggregate-fixed-weights",
        "median": "hf-median", "quantile": "hf-three"}
LIMITS = {"count": "", "sum": "finite-union", "min": "summary-range", "max": "summary-range",
          "mean": "stevens-caution scale-method-choice",
          "weighted-mean": "rank-pooling stevens-caution scale-method-choice",
          "median": "rank-recoding", "quantile": "rank-recoding"}
SECOND = {"rank-recoding", "rank-pooling", "rank-ties", "scale-ordinal"}
FRONTIER = {"count": "c01", "sum": "s01", "min": "l01", "max": "h01", "mean": "a01",
            "weighted-mean": "w01", "median": "m01", "quantile": "q01"}


def pin(obj):
    return digest(encode(obj))


def predictions():
    if digest((ROOT / "sample-trace.psv").read_bytes()) != TRACE:
        raise ValueError("changed trace answers")
    result = {}
    for row in rows(ROOT, "sample-trace.psv", HEADER):
        key = row["id"]
        if key in result:
            raise ValueError("duplicate prediction")
        expected = dict(status=row["status"])
        for field in ("result", "numerator", "denominator", "upper"):
            if row[field] != "-":
                name = {"result": "value", "upper": "upper_weight"}.get(field, field)
                expected[name] = sample.q(row[field])
        if row["ranks"] != "-":
            expected["ranks"] = [int(n) for n in row["ranks"].split(",")]
            expected["contributors"] = list(row["ids"])
        elif row["ids"] != "-":
            expected["contributor"] = row["ids"]
        result[key] = expected
    return result


def compare(row, expected):
    actual = row["actual"]
    fields = {"value", "numerator", "denominator", "contributor", "contributors", "ranks", "upper_weight"}
    projection = {k: v for k, v in actual.items() if k in fields or k == "status"}
    # Zero-mass diagnostics are outside the second answer sheet.
    if row["request"]["op"] == "weighted-mean" and actual["status"] == "undefined" and (
            actual.get("reason") == "zero total weight"):
        if any(projection.pop(k, None) != sample.q("0") for k in ("numerator", "denominator")):
            raise ValueError("invalid zero-mass trace")
    if encode(projection) != encode(expected) or not row["matched"]:
        raise ValueError("independent sample trace mismatch")


def pool_witness(samples):
    """One synthetic partition consistent with w08. Never infer it from two means."""
    group = samples["controls"]["w08"]["request"]
    readings = dict(i="6", j="1", k="1", l="1", m="1")
    people = dict(profile=group["profile"], op="mean", frame=sample.reference("individuals"),
                  method=sample.reference("individual-mean"), eligible=list(readings), closed=True,
                  values={k: sample.q(v) for k, v in readings.items()}, scale="ratio", grain="individual",
                  unit="u", system=pin(samples["system"]))
    request = dict(profile=pooling.PROFILE, individual=pin(people), grouped=pin(group),
                   membership=dict(i="a", j="b", k="b", l="b", m="b"))
    actual = pooling.verify(encode(request), pin(request), encode(people), encode(group),
                            encode(samples["system"]))
    if (actual["status"] != "conditional" or actual["counts"] != {"a": 1, "b": 4}
            or any(actual[k] != samples["controls"]["w08"]["actual"][k]
                   for k in ("numerator", "denominator", "value"))):
        raise ValueError("unreconciled group evidence")
    return dict(scope="synthetic partition", control="w08", individual=people,
                request=request, actual=actual)


def membership_conflict():
    conflicting = enrollment("ab", "a")
    conflicting["sets"][0]["included"].append("b")
    try:
        execute("c", conflicting)
    except DataError as exc:
        if type(exc) is not DataError or str(exc) != "/sets/0: not a partition":
            raise
        diagnostic = str(exc)
    else:
        raise ValueError("accepted contradictory inclusion")
    # Separate input from a host reporting an unresolved membership.
    pending = enrollment("ab", "a")
    pending["sets"][0].update(excluded=[], pending=["b"])
    actual = execute("c", pending)
    if (actual["status"] != "insufficient" or actual["count_request"]["closed"] or
            "value" in actual or actual["population"]["sets"]["included"]["pending"] != ["b"]):
        raise ValueError("lost disputed membership")
    return dict(request=conflicting, diagnostic=diagnostic, pending=pending, actual=actual,
                scope="developer-population", status="matched")


def conflicts(samples):
    """Supplemental developer probes. No arithmetic meaning for a disputed input."""
    result = {}
    for op, key in FRONTIER.items():
        doc = deepcopy(samples["controls"][key]["request"])
        if op == "count":
            result[op] = membership_conflict()
            continue
        path = "weights" if op == "weighted-mean" else "values"
        gap = dict(status="conflicting", reason="opposed synthetic reports")
        doc[path]["a"] = gap
        raw = encode(doc)
        actual = summarize(raw, digest(raw), encode(samples["system"]))
        if (actual["status"] != "insufficient" or "value" in actual or actual["request"] != digest(raw)
                or actual["gaps"] != {"/" + path + "/a": gap}):
            raise ValueError("lost conflict")
        result[op] = dict(request=doc, actual=actual, scope="developer", status="matched")
    return result


def roles(op, branch, case):
    # A branch is not a proof of every scientific premise of the operation.
    basis, limits, host = [], [], []
    if branch == "supported":
        basis = MATH[op].split()
        limits = LIMITS[op].split()
        if op == "sum":
            # A reported sum alone cannot establish complete allocation.
            limits.append("aggregate-allocation")
        elif op == "weighted-mean" and case["request"]["weight_kind"] == "group-size":
            basis.append("aggregate-pooled-means")
        elif op == "median" and len(case["request"]["eligible"]) == 1:
            basis, limits = [], []
        elif op == "quantile":
            doc = case["request"]
            if len(doc["eligible"]) == 1 or doc["probability"] in (sample.q("0"), sample.q("1")):
                basis, limits = [], []  # explicit endpoint convention of this profile
            else:
                basis.append({"inverse-empirical": "hf-inverse", "jump-average": "hf-jump",
                              "linear-end-knots": "hf-linear"}[doc["estimator"]])
                if doc["estimator"] == "inverse-empirical":
                    limits.append("rank-ties")
                    if doc["probability"] == sample.q("1/2"):
                        limits.append("rank-pooling")
    elif branch == "unauthorized":
        host = ["guard-approval", "guard-refresh", "authority-historical", "authority-receipt"]
    elif branch == "unsupported":
        host = ["authority-extension"]
    elif branch == "missing":
        host = ["guard-exclusion"]
    elif branch == "counterexample" and op in ("count", "sum"):
        limits = ["finite-distinct"]
    elif branch == "malformed" and case.get("expected", {}).get("path") == "/scale":
        limits = LIMITS[op].split()
    return dict(mathematical_context=basis, limits=limits, host=host)


def evidence(names, eligibility):
    refs = {n: dict(kind="claim", id=n, revision=2 if n in SECOND else 1) for n in sorted(names)}
    basis = ReviewBasis()
    entries = basis.collect(refs.values())
    required = {(r["kind"], r["id"], r["revision"]) for entry in entries.values()
                if (r := entry["record"])["kind"] == "claim"}
    eligible, editions = eligibility
    if required - set(eligible):
        raise ValueError("ineligible sample premise")
    require_editions(editions, required)
    index = {}
    for name, ref in refs.items():
        location = basis.identity(ref)
        index[name] = dict(record=location, sha256=entries[location]["sha256"],
                           dependencies=sorted(basis.identity(k) for k in basis.edges[location]))
    return dict(index=index, records=entries, artifacts=basis.artifacts(entries),
                editions=[dict(item, claim=list(item["claim"])) for item in editions if item["claim"] in required])


def assemble(run, eligibility):
    samples = run["sample"]
    if (pin(samples) != REPLAY or pin(run["adverse"]) != operation_briefs.ADVERSE or
            pin(run["mixed_grants"]) != operation_briefs.MIXED_GRANTS or VERSION != "1.1.1"):
        raise ValueError("changed source replay")
    predicted = predictions()
    if predicted.keys() != samples["controls"].keys() or len(predicted) != 60:
        raise ValueError("prediction inventory")
    for key, row in samples["controls"].items():
        compare(row, predicted[key])
    receipts = dict(samples["controls"])
    receipts.update({"challenge/" + k: v for k, v in run["adverse"]["controls"].items()
                     if v["answer"]["operation"] in sample.SCOPE})
    receipts.update({"mixed-grant/" + k: run["mixed_grants"]["controls"][k] for k in sample.SCOPE})
    dossiers, names, seen = {}, set(), set()
    for op in sorted(sample.SCOPE):
        brief = run["briefs"]["op/" + op]
        branches = {}
        for branch in BRANCHES:
            entry = brief["branches"][branch]
            controls = {}
            for control in entry["controls"]:
                key = control["id"]
                row = receipts[key]
                if key.startswith("mixed-grant/"):
                    answer = row["pair"]["answer"]
                    route = answer["operation"], "unauthorized"
                elif key.startswith("challenge/"):
                    route = row["answer"]["operation"], row["answer"]["branch"]
                else:
                    route = row["request"]["op"], sample.BRANCH[row["expected"]["status"]]
                if key in seen or route != (op, branch) or row["matched"] is not True:
                    raise ValueError("incorrect sample binding")
                seen.add(key)
                proposed = roles(op, branch, row)
                names.update(n for group in proposed.values() for n in group)
                controls[key] = dict(receipt=pin(row), proposed=proposed)
            if not controls:
                raise ValueError("untested sample branch")
            branches[branch] = dict(requirement=entry["requirement"], controls=controls)
        dossiers[op] = dict(task=brief["task"], branches=branches, profile="docs/sample.md",
                            selection=None, protected_decision=None)
    if seen != receipts.keys() or len(seen) != 80:
        raise ValueError("unreconciled sample controls")
    files = ["research/sample_dossiers.py", "research/sample-trace.psv", "research/sample-dossiers.md",
             "research/adverse_controls.py", "research/mixed_grants.py", "research/check_eligibility.py",
             "research/reference_replay.py", "research/reference_inputs.py",
             "research/reference_inventory.py", "research/exposure_example.py",
             "measurement/pooling.py", "measurement/accounting.py", "tests/test_aggregate_methods.py",
             "tests/test_pooling.py", "tests/test_accounting.py", "tests/test_sample.py"]
    sources = dict(run["sources"])
    sources.update({k: digest((ROOT.parent / k).read_bytes()) for k in files})
    return dict(scope="proposal-only", policy=operation_briefs.POLICY, engine=VERSION,
                engine_commit=run["common"]["required_engine_commit"], sces=BUNDLE, cutoff=EDITION_LIMIT,
                sources=sources, system=samples["system"], predictions=predicted, receipts=receipts,
                evidence=evidence(names, eligibility), dossiers=dossiers, selected_branches=0,
                conflicts=conflicts(samples), pooled=pool_witness(samples),
                tested=len(seen), branches=len(dossiers)*len(BRANCHES))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    sys.stdout.buffer.write(encode(assemble(operation_briefs.report(), assess(ROOT.parent, Path(sys.argv[1])))))
