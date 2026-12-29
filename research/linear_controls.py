"""Synthetic mixed-unit calculations against independently fixed answers."""

import csv
from hashlib import sha256
from io import StringIO

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.linear import PROFILE, calculate
from measurement.covariance import PROFILE as COVARIANCE, propagate
from measurement.units import PROFILE as UNITS
from .ledger import ROOT
from .limits_example import pin, q

ORACLE = "79edeb06d3540850f7868e3ab12f4358cefe585e098aed60c85febb09830bf51"
BRANCH = dict(baseline="supported", zero="supported", missing="missing",
              malformed="malformed", transposed="counterexample", limit="unsupported")
OPS = ("component", "zip", "dot", "matmul")
SYSTEM = dict(profile=UNITS, edges=[], units={
    k: dict(kind=k, basis="synthetic", origin="absolute", dimension={k: q(1)})
    for k in ("s", "m", "kg")})


def request(op, scenario):
    axes = {"t": "s", "x": "m"}
    if scenario == "limit":
        axes.update({f"extra{i}": "s" for i in range(63)})

    def vector(t, x):
        return {k: dict(unit=u, value=q({"t": t, "x": x}.get(k, 0))) for k, u in axes.items()}

    factor = int(scenario != "zero")
    v = vector(3 * factor, 5 * factor)
    left = {"z": {k: dict(units=["kg", u], value=q({"t": 2, "x": -1}.get(k, 0)))
                  for k, u in axes.items()}}
    inputs = {"a": "kg", "b": "s"}
    right = {}
    for k, u in axes.items():
        row = {"t": (4, 3), "x": (1, 2)}.get(k, (0, 0))
        right[k] = {label: dict(units=[u, inputs[label]], value=q(n * factor))
                    for label, n in zip(inputs, row, strict=True)}
    if scenario == "missing":
        v["t"] = right["t"]["a"] = dict(missing="unavailable")
    elif scenario == "malformed":
        del v["x"], right["x"]
    elif scenario == "transposed":
        v["t"]["unit"], v["x"]["unit"] = "m", "s"
        right["t"]["a"]["units"].reverse()
    args = {"component": dict(vector=v, key="t"),
            "zip": dict(left=v, right=vector(1, -2), combine="subtract"),
            "dot": dict(left=left, vector=v, outputs={"z": "kg"}),
            "matmul": dict(left=left, right=right, inputs=inputs, outputs={"z": "kg"})}
    return dict(profile=PROFILE, op=op, axes=axes, system=digest(encode(SYSTEM)),
                evidence=pin("synthetic-linear"), **args[op])


def expected_value(op, answer):
    values = [q(int(n)) for n in answer.split(",")]
    if op == "component":
        x, = values
        return dict(unit="s", value=x)
    if op == "dot":
        x, = values
        return {"z": dict(unit="kg", value=x)}
    x, y = values
    if op == "zip":
        return {"t": dict(unit="s", value=x), "x": dict(unit="m", value=y)}
    return {"z": {"a": dict(units=["kg", "kg"], value=x),
                  "b": dict(units=["kg", "s"], value=y)}}


def execute(row):
    op, case, expected = (row[k] for k in ("operation", "scenario", "expected"))
    doc = request(op, case)
    raw = encode(doc)
    key = digest(raw)
    base = {"component": "/vector", "zip": "/left", "dot": "/vector", "matmul": "/right"}[op]
    cell = base + ("/t/a" if op == "matmul" else "/t")
    try:
        actual = calculate(raw, key, encode(SYSTEM))
    except (DataError, UnsupportedOperation) as exc:
        actual = dict(error=type(exc).__name__, diagnostic=str(exc))
        location = {"malformed": base, "transposed": cell, "limit": "/axes"}.get(case)
        matched = (expected == actual["error"] and location is not None
                   and str(exc).startswith(location + ":"))
    else:
        matched = (actual["request"] == key and actual["system"] == doc["system"]
                   and actual["op"] == op and actual["evidence"] == doc["evidence"]
                   and actual["evidence_status"] == "unverified")
        if expected == "missing":
            matched &= (actual["status"] == "insufficient" and "result" not in actual
                        and actual["gaps"] == {cell: "unavailable"})
        elif case in ("baseline", "zero"):
            matched &= (actual["status"] == "conditional" and actual["gaps"] == {}
                        and actual["result"] == expected_value(op, expected))
        else:
            matched = False
    return dict(request=doc, answer=row, actual=actual, matched=matched)


COV_ORACLE = "e4f354b4264550db08070ac881d2f89fc6f328e99e501d6f814dc2a77fd51e13"
COV_BRANCH = dict(baseline="supported", singular="supported", missing="missing",
                  asymmetric="malformed", indefinite="counterexample", profile="unsupported")


def covariance_request(op, scenario):
    axes = {"a": "s", "b": "m"}
    outputs = {"u": "s", "v": "m"} if op == "covariance" else {"u": "kg", "v": "kg"}

    def matrix(rows, cols, numbers):
        return {r: {c: dict(units=[rows[r], cols[c]], value=q(n))
                    for c, n in zip(cols, row, strict=True)}
                for r, row in zip(rows, numbers, strict=True)}

    cross = {"singular": 6, "indefinite": 7}.get(scenario, 1)
    upper = 2 if scenario == "asymmetric" else cross
    covariance = matrix(axes, axes, ((4, upper), (cross, 9)))
    if scenario == "missing":
        covariance["a"]["b"] = covariance["b"]["a"] = dict(missing="unavailable")
    rows = ((1, 0), (0, 1)) if op == "covariance" else ((2, 1), (1, -1))
    return dict(profile="future" if scenario == "profile" else COVARIANCE,
                system=digest(encode(SYSTEM)), inputs=axes, outputs=outputs,
                covariance=covariance, linear=matrix(outputs, axes, rows),
                model_evidence=pin("synthetic-model"), covariance_evidence=pin("synthetic-input"))


def execute_covariance(row):
    op, case, expected = (row[k] for k in ("operation", "scenario", "expected"))
    doc = covariance_request(op, case)
    raw = encode(doc)
    key = digest(raw)
    try:
        actual = propagate(raw, key, encode(SYSTEM))
    except (DataError, UnsupportedOperation) as exc:
        actual = dict(error=type(exc).__name__, diagnostic=str(exc))
        path = "/profile" if case == "profile" else "/covariance"
        matched = expected == actual["error"] and str(exc).startswith(path + ":")
    else:
        outputs = doc["outputs"]
        matched = (actual["model"] == key and actual["system"] == doc["system"]
                   and actual["outputs"] == outputs and actual["evidence_status"] == "unverified")
        if expected == "missing":
            matched &= (actual["status"] == "insufficient" and "covariance" not in actual
                        and actual["gaps"] == {"/covariance/a/b": "unavailable",
                                               "/covariance/b/a": "unavailable"})
        elif case in ("baseline", "singular"):
            numbers = [int(n) for n in expected.split(",")]
            cells = {a: {b: dict(units=[outputs[a], outputs[b]], value=q(numbers[2*i+j]))
                         for j, b in enumerate(outputs)} for i, a in enumerate(outputs)}
            matched &= (len(numbers) == 4 and actual["status"] == "conditional"
                        and actual["gaps"] == {} and actual["covariance"] == cells)
        else:
            matched = False
    return dict(request=doc, answer=row, actual=actual, matched=matched)


def _cases(name, expected, ops, branches, run):
    raw = (ROOT / f"{name}-oracle.psv").read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("changed answer sheet " + name)
    rows = csv.DictReader(StringIO(raw.decode("utf-8")), delimiter="|", quoting=csv.QUOTE_NONE)
    controls = {}
    pending = {(op, case) for op in ops for case in branches}
    for row in rows:
        op, case = row["operation"], row["scenario"]
        if (op, case) not in pending or not all(row.values()) or None in row:
            raise ValueError("invalid linear case")
        pending.remove((op, case))
        controls[f"op/{op}/{case}"] = dict(run(row), branch=branches[case], source=name)
    if pending:
        raise ValueError("incomplete linear inventory")
    return controls


def report():
    controls = _cases("linear", ORACLE, OPS, BRANCH, execute)
    controls.update(_cases("covariance", COV_ORACLE, ("covariance", "propagate"),
                           COV_BRANCH, execute_covariance))
    return dict(controls=controls, tested=len(controls), system=SYSTEM,
                oracles=dict(linear=ORACLE, covariance=COV_ORACLE),
                failed=sum(not c["matched"] for c in controls.values()))
