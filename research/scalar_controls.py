"""Reconstruct scalar control reports from a separate hand-calculated answer sheet."""

from copy import deepcopy
from hashlib import sha256
import json
from math import gcd
import re

from commons_engine import DataError, UnsupportedOperation, VERSION
from measurement.expression import evaluate
from .ledger import ROOT, build, rows

NUMERIC = "add subtract abs multiply divide power".split()
SCOPE = NUMERIC + "eq lt le gt ge and or not if".split()
HEADER = "id operation arguments result steps visits explanation"
PROFILE = "measurement/expression-scalar/1"


def wire(value):
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False,
                      ensure_ascii=False)
    return (text + "\n").encode()


def fingerprint(value):
    return sha256(wire(value)).hexdigest()


def literal(token):
    if token in ("T", "F"):
        return "boolean", token == "T"
    if not re.fullmatch(r"(?:0|-?[1-9][0-9]*)(?:/[1-9][0-9]*)?", token):
        raise ValueError("invalid control literal " + token)
    n, _, d = token.partition("/")
    if gcd(int(n), int(d or "1")) != 1:
        raise ValueError("unreduced control literal")
    return "rational", dict(numerator=n, denominator=d or "1")


def reconstruct(row):
    args, params, inputs, missing, kinds = [], {}, {}, {}, []
    for i, token in enumerate(row["arguments"].split()):
        if token in ("?B", "?Q", "!B", "!Q"):
            key = "x" + str(i)
            kind = params[key] = "boolean" if token[1] == "B" else "rational"
            inputs[key] = dict(status="unknown" if token[0] == "?" else "conflicting",
                               reason="control-" + key)
            missing[i] = dict(path="/inputs/" + key, **inputs[key])
            args.append(dict(parameter=key))
        else:
            kind, value = literal(token)
            args.append(dict(type=kind, literal=value))
        kinds.append(kind)
    op = row["operation"]
    doc = dict(profile=PROFILE, parameters=params, definitions={}, result=dict(op=op, args=args))
    order = list(map(int, row["visits"].split(",")))
    if not order or len(order) != len(set(order)) or not set(order) <= set(range(len(args))):
        raise ValueError("bad control visit")
    gaps = [missing[i] for i in order if i in missing]
    kind = (kinds[1] if op == "if" else
            "rational" if op in NUMERIC else "boolean")
    expected = dict(definition=fingerprint(doc), inputs=fingerprint(inputs), type=kind,
                    nodes=len(args)+1, steps=int(row["steps"]), gaps=gaps,
                    visited=["/result"] + [f"/result/args/{i}" for i in order])
    result = row["result"]
    if result in ("division-by-zero", "zero-to-nonpositive-power"):
        gaps.append(dict(status="undefined", path="/result", reason=result))
        expected.update(gaps[-1])
    elif re.fullmatch(r"[?!][0-2]", result):
        target = int(result[1])
        if target not in missing or target not in order or row["arguments"].split()[target][0] != result[0]:
            raise ValueError("invalid control propagation")
        expected.update(missing[target])
    else:
        actual_kind, value = literal(result)
        if actual_kind != kind:
            raise ValueError("control result type")
        expected.update(status="known", value=value)
    return doc, inputs, expected


def cases(root):
    inventory = build(root)
    seen, coverage = set(), {op: set() for op in SCOPE}
    for row in rows(root, "scalar-oracle.psv", HEADER):
        key, op = row["id"], row["operation"]
        if (key in seen or "/" in key or op not in coverage or
                inventory["op/" + op]["owner"] != "domain"):
            raise ValueError("unexpected control identity")
        seen.add(key)
        doc, inputs, expected = reconstruct(row)
        coverage[op].add(expected["status"])
        yield key, op, row["explanation"], doc, inputs, expected
    for op, states in coverage.items():
        if not {"known", "unknown", "conflicting"} <= states:
            raise ValueError("incomplete outcome controls for " + op)
        doc = dict(profile=PROFILE, parameters={}, definitions={}, result=dict(op=op, args=[]))
        future = deepcopy(doc)
        future["result"]["args"] = [dict(literal=True, type="boolean") for _ in range(
            3 if op == "if" else 1 if op in ("abs", "not") else 2)]
        future["result"]["args"][0]["type"] = "future"
        for prefix, reason, program, error, message in (
            ("arity", "Every scalar operator requires operands.", doc,
             "DataError", "/result: wrong arity"),
            ("type", "An unfamiliar scalar type prevents interpretation.", future,
             "UnsupportedOperation", "/result/args/0/literal: type future")
        ):
            yield prefix + "/" + op, op, reason, program, {}, dict(error=error, message=message)


def report(root=ROOT, reader=evaluate):
    results = []
    for key, op, reason, doc, inputs, expected in cases(root):
        try:
            actual = reader(wire(doc), wire(inputs))
        except (UnsupportedOperation, DataError) as error:
            actual = dict(error=type(error).__name__, message=str(error))
        results.append(dict(id=key, operation=op, explanation=reason, program=doc, inputs=inputs,
                            expected=expected, actual=actual, matched=wire(actual) == wire(expected)))
    paths = ["research/scalar-oracle.psv", "research/scalar_controls.py", "research/operations.psv",
             "docs/expressions.md", "docs/exact.md", "measurement/expression.py", "measurement/exact.py"]
    return dict(scope="development-only", engine=VERSION,
                sources={p: sha256((root.parent / p).read_bytes()).hexdigest() for p in paths},
                tested=len(results), failed=sum(not r["matched"] for r in results), controls=results)


if __name__ == "__main__":
    receipt = report()
    import sys
    sys.stdout.buffer.write(wire(receipt))
    raise SystemExit(int(bool(receipt["failed"])))
