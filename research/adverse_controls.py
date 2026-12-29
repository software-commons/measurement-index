"""Adversarial examples for scalar meaning and frame integrity."""

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.expression import evaluate
from measurement.sample import summarize
from . import sample_controls as sample
from .ledger import ROOT, rows
from .scalar_controls import PROFILE, literal

ORACLE = "d079ca60daca0c2c1ec062a143990945f5c7d645a8d682445d8c3d63737d1347"
SCOPE = {
    "counterexample": "abs add and count eq ge gt if le lt multiply not or subtract sum",
    "malformed": "count max min",
    "unsupported": "count max mean median min sum weighted-mean",
}


def sheet():
    name = "challenge-oracle.psv"
    if digest((ROOT / name).read_bytes()) != ORACLE:
        raise ValueError("changed challenge answers")
    expected = {op + "-" + branch: (op, branch)
                for branch, members in SCOPE.items() for op in members.split()}
    answers = {}
    for row in rows(ROOT, name, "id operation branch scenario expected why"):
        if expected.pop(row["id"], None) != (row["operation"], row["branch"]):
            raise ValueError("unexpected challenge")
        answers[row["id"]] = row
    if expected:
        raise ValueError("missing challenges")
    return answers


def sample_case(row, bases):
    key, mutation = row["scenario"].split()
    doc = sample.request(bases[key])
    if doc["op"] != row["operation"]:
        raise ValueError("wrong sample operator")
    if mutation in ("duplicate-a", "duplicate-b"):
        doc["eligible"].append(mutation[-1])
    elif mutation == "closed-string":
        doc["closed"] = "true"
    elif mutation == "extra-z":
        doc["values"]["z"] = sample.q("0")
    elif mutation == "empty-id":
        doc["eligible"][0] = ""
        doc["values"][""] = doc["values"].pop("a")
    elif mutation == "future-profile":
        doc["profile"] = "measurement/sample/999"
    elif mutation == "future-grain":
        doc["grain"] = mutation
    else:
        raise ValueError("unknown sample challenge")
    system = None if doc["op"] == "count" else sample.SYSTEM
    raw = encode(doc)
    try:
        actual = summarize(raw, digest(raw), None if system is None else encode(system))
    except UnsupportedOperation as exc:
        actual = dict(error="unsupported", reason=str(exc))
    except DataError as exc:
        actual = dict(error="invalid", reason=str(exc))
    return dict(answer=row, request=doc, system=system, actual=actual,
                matched=actual.get("error") == row["expected"] and set(actual) == {"error", "reason"})


def scalar_case(row):
    params, inputs, args, gaps = {}, {}, [], []
    states = {"?B": "unknown", "!B": "conflicting", "~B": "failed"}
    for i, token in enumerate(row["scenario"].split()):
        if token in states:
            key = f"x{i}"
            params[key] = "boolean"
            reason = "observation failed" if token == "~B" else "control-" + key
            inputs[key] = dict(status=states[token], reason=reason)
            gaps.append(dict(path="/inputs/" + key, **inputs[key]))
            args.append(dict(parameter=key))
        else:
            kind, value = literal(token)
            args.append(dict(type=kind, literal=value))
    op = row["operation"]
    program = dict(profile=PROFILE, parameters=params, definitions={}, result=dict(op=op, args=args))
    visited = ["/result"] + [f"/result/args/{i}" for i in range(1 if op == "if" else len(args))]
    expected = dict(definition=digest(encode(program)), inputs=digest(encode(inputs)), steps=1,
                    gaps=gaps, visited=visited, nodes=len(args)+1)
    token = row["expected"]
    if token in ("~0", "!0"):
        gap, = gaps
        if gap["path"] != "/inputs/x0" or gap["status"] != states[token[0] + "B"]:
            raise ValueError("wrong diagnostic")
        expected.update(type="boolean", **gap)
    else:
        kind, value = literal(token)
        expected.update(type=kind, status="known", value=value)
    actual = evaluate(encode(program), encode(inputs))
    return dict(answer=row, program=program, inputs=inputs, expected=expected, actual=actual,
                matched=encode(expected) == encode(actual))


def report():
    if digest((ROOT / "sample-oracle.psv").read_bytes()) != sample.ORACLE:
        raise ValueError("changed sample controls")
    bases = {row["id"]: row for row in rows(ROOT, "sample-oracle.psv", sample.HEADER)}
    controls = {k: sample_case(row, bases) if row["operation"] in sample.SCOPE else scalar_case(row)
                for k, row in sheet().items()}
    return dict(controls=controls, tested=len(controls),
                failed=sum(not row["matched"] for row in controls.values()))
