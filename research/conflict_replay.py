"""Supplement the frozen proposals with separately predicted disputed inputs."""

from copy import deepcopy
import sys

from commons_engine import DataError, VERSION, digest, encode
from measurement.covariance import propagate
from measurement.linear import calculate
from measurement.sample import summarize
from . import linear_controls as linear, sample_controls as sample, sample_dossiers
from .ledger import ROOT
from .reference_inputs import enrollment
from .reference_replay import execute
from .scalar_controls import fingerprint, wire

PREDICTIONS = "5539a9a4bc111aac234c95ba01bd553479b3b28e6a0b1935bbe096769c9e9f31"
CROSS = ("/covariance/a/b", "/covariance/b/a")
PATHS = dict(component=("/vector/t",), dot=("/vector/t",), zip=("/left/t",),
             matmul=("/right/t/a",), covariance=CROSS, propagate=CROSS)
REASON = "conflicting reports"


def count():
    contradiction = enrollment("abcd", "bcd")
    contradiction["sets"][0]["included"].insert(0, "a")
    try:
        execute("c", contradiction)
    except DataError as exc:
        diagnostic = str(exc)
    else:
        raise ValueError("accepted overlapping members")
    pending = enrollment("abcd", "bcd")
    pending["sets"][0].update(excluded=[], pending=["a"])
    actual = execute("c", pending)
    frame = actual["population"]["sets"]["included"]
    projection = actual["count_request"]
    if (frame != dict(included=list("bcd"), pending=["a"]) or projection["closed"] is not False
            or projection["eligible"] != list("bcd") or actual["status"] != "insufficient"
            or "value" in actual or actual["request"] != fingerprint(projection)):
        raise ValueError("lost unresolved member")
    # Deliberately discard unresolved membership to demonstrate the caller's obligation.
    lossy = dict(projection, closed=True)
    raw = encode(lossy)
    isolated = summarize(raw, digest(raw))
    if (isolated["status"] != "conditional" or isolated["request"] != digest(raw)
            or isolated["value"] != dict(numerator="3", denominator="1")):
        raise ValueError("changed projection consequence")
    return dict(contradiction=contradiction, diagnostic=diagnostic, pending=pending, actual=actual,
                lossy=lossy, isolated=isolated, boundary="population-before-count")


def coordinate(op, baseline):
    doc = deepcopy(baseline)
    reader = propagate if op in ("covariance", "propagate") else calculate
    paths = PATHS[op]
    for path in paths:
        *prefix, key = path[1:].split("/")
        cursor = doc
        for part in prefix:
            cursor = cursor[part]
        cursor[key] = dict(missing=REASON)
    system = encode(linear.SYSTEM)
    raw = encode(doc)
    actual = reader(raw, digest(raw), system)
    reference = "model" if op in ("covariance", "propagate") else "request"
    if (actual[reference] != digest(raw) or actual["system"] != digest(system)
            or actual["status"] != "insufficient" or actual["gaps"] != dict.fromkeys(paths, REASON)
            or {"covariance", "value", "result"} & actual.keys()):
        raise ValueError("incorrect conflict withholding " + op)
    return dict(baseline=baseline, request=doc, actual=actual, boundary="reason-only")


def report():
    if VERSION != "1.1.1" or digest((ROOT / "conflict-predictions.md").read_bytes()) != PREDICTIONS:
        raise ValueError("changed conflict basis")
    samples = sample.report()
    existing = sample_dossiers.conflicts(samples)
    cases = {"count": count()}
    for op, key in sample_dossiers.FRONTIER.items():
        if op == "count":
            continue
        field = "weights" if op == "weighted-mean" else "values"
        before = samples["controls"][key]["request"]
        expected = deepcopy(before)
        expected[field]["a"] = dict(status="conflicting", reason="opposed synthetic reports")
        row = existing[op]
        actual = row["actual"]
        if (expected != row["request"] or expected["op"] != op or
                actual["status"] != "insufficient" or "value" in actual or
                actual["gaps"] != {"/" + field + "/a": expected[field]["a"]}):
            raise ValueError("changed sample conflict " + op)
        cases[op] = dict(baseline=before, request=expected, actual=actual,
                         original=fingerprint(row), boundary="typed-sample-gap")
    for op in PATHS:
        build = linear.request if op in linear.OPS else linear.covariance_request
        cases[op] = coordinate(op, build(op, "baseline"))
    if len(cases) != 14:
        raise ValueError("incomplete conflict supplement")
    return dict(scope="supplement-only", predictions=PREDICTIONS, engine=VERSION, cases=cases,
                systems=dict(sample=samples["system"], coordinate=linear.SYSTEM),
                source=digest((ROOT / "conflict_replay.py").read_bytes()))


if __name__ == "__main__":
    sys.stdout.buffer.write(wire(report()))
