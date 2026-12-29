"""Explicit synthetic cases for typed calculation, conversion and scope substitution."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from commons_engine import Approval, DataError, UnsupportedOperation, digest, encode
from measurement.expression import PROFILE as PROGRAM_TYPE
from measurement.method import PROFILE, derive
from measurement.quantity_access import PROFILE as ACCESS, reviewed_derive
from measurement.units import PROFILE as UNITS, UnitSystem
from .ledger import ROOT, rows
from .limits_example import pin, q
from .product_example import (COMPUTATIONS, SEMANTICS, PROGRAM, SYSTEM, entry, example,
                              external, project, write)

ORACLE = "e204c3b9d15b555f9b1632915890e5129131999f4b7e364125bf448ab15d4098"
OPS = dict(D="derive", P="parameter", L="literal", R="dependency", C="convert")
BRANCHES = ("supported", "supported", "counterexample", "missing", "malformed",
            "unsupported", "unauthorized", "conflict")
REPLAY = "2026-01-01T10:00:00Z"


def edge(a, b, scale, shift):
    return {"from": a, "to": b, "factor": q(scale), "offset": q(shift)}


def units(k):
    target = "s"*1025 if k == "C6" else "S"
    table = {key: dict(kind="other" if key == "K" else "synthetic", basis="fixture",
                       dimension={"axis": q(1)}, origin="shifted" if key == target else "absolute")
             for key in ("A", "B", target, "U", "K")}
    edges = [edge("B", "A", 2, 0), edge("A", target, 0 if k == "C5" else 2, 5)]
    if k == "C8":
        edges.append(edge("B", target, 4, 6))
    return dict(profile=UNITS, units=table, edges=edges), target


def request(k):
    system, target = units(k)
    if k[0] == "C" and k != "C7":
        return dict(system=system, args=[q(0 if k == "C2" else 3), "A",
                                         {"C3": "K", "C4": "U"}.get(k, target),
                                         "difference" if k == "C2" else "level"])
    unit = "S" if k == "C7" else "A"
    types = dict(level=dict(unit=unit, role="level", difference="delta"),
                 delta=dict(unit=unit, role="difference"), amount=dict(unit="A", role="amount"))
    params, values, rules, defs = {}, {}, {}, {}

    def variable(label, n, kind="amount", source="A", state=None):
        params[label] = dict(type=kind, source=source)
        value = q(n) if not state else dict(status=state, reason=(
            "disagreement" if state == "conflicting" else "pending"))
        values[label] = dict(type=kind, unit=source, value=value)
        return dict(parameter=label)

    def op(code, *args, pointer="/result", output="amount"):
        rules[pointer] = dict(output=output, evidence=pin("fixture" + pointer))
        if code == "multiply":
            rules[pointer]["factor"] = q(1)
        return dict(op=code, args=list(args))

    state = {4: "unobserved", 8: "conflicting"}.get(int(k[1]))
    output = "amount"
    if k[0] == "D":
        left = variable("x", 4 if k == "D2" else 9, "level", state=state if k == "D8" else None)
        right = variable("y", 4, "level", state=state if k == "D4" else None)
        output = "level" if k == "D3" else "delta"
        root = op({"D3": "add", "D6": "futureSubtract"}.get(k, "subtract"), left, right, output=output)
        if k == "D5":
            rules.clear()
    elif k[0] == "P":
        root = variable("x"*1025 if k == "P6" else "x", 0 if k == "P2" else 3,
                        source="S" if k == "P3" else "B", state="unknown" if k == "P4" else state)
        if k == "P5":
            del values["x"]["unit"]
    elif k[0] == "L":
        scalar = q(0) if k in ("L2", "L8") else dict(numerator="3", denominator="2")
        literal = dict(type="futureScalar" if k == "L6" else "rational",
                       literal=q(4) if k == "L3" else scalar)
        if k == "L5":
            literal["unit"] = "A"
        root = op("add" if k == "L3" else "multiply", literal, variable("x", 4, state=state))
    elif k[0] == "R":
        x = variable("x", 3 if k in ("R1", "R7") else 2, state=state)
        d = dict(dependency="d")
        if k in ("R1", "R7"):
            defs["d"] = op("add", x, x, pointer="/definitions/d")
            root = op("add", d, d)
        elif k in ("R2", "R6"):
            root = x
            for i in range(31 if k == "R2" else 32):
                defs[str(i)] = root
                root = dict(dependency=str(i))
        elif k == "R3":
            defs["d"] = d
            root = op("if", dict(type="boolean", literal=True), x, d)
        else:
            defs["d"] = x
            root = dict(d, unit="A") if k == "R5" else d
    else:
        output = "level"
        root = variable("x", 3, "level")
    program = dict(profile=PROGRAM_TYPE, parameters=dict.fromkeys(params, "rational"),
                   definitions=defs, result=root)
    method = dict(profile=PROFILE, system=digest(encode(system)), parameters=params,
                  types=types, output=output, rules=rules, program=program)
    return dict(system=system, method=method, inputs=values)


def _approved(path, owner, body, parent=None):
    profile, bodies = example(parent, owner)
    key = PROGRAM if parent else SYSTEM
    bodies[key] = body
    old = profile["records"][key]
    profile["records"][key] = entry(old["kind"], body, old["links"])
    doc, files = project(owner, profile, bodies)
    doc["evidence"]["fixture"]["status"] = "supported"
    package = write(path, owner, doc, files)
    receipt = dict(status="approved", engine="1.1.1", dataset=owner, edition=doc["edition"],
                   document=package.sha256, policy="1"*64, report="2"*64, review="3"*64,
                   until="2026-02-01T00:00:00Z", evidence=digest(encode(doc["evidence"])))
    receipt["from"] = "2025-12-01T00:00:00Z"
    raw = encode(receipt)
    return replace(package, approval=Approval(raw, expected_sha256=digest(raw), replay_at=REPLAY)), receipt


def substitute(k, case):
    with TemporaryDirectory() as folder:
        base, first = _approved(Path(folder), "units", case["system"])
        child, second = _approved(Path(folder), "formula", case["method"], external(base, "units"))
        args = dict(inputs=[base, child], key=PROGRAM, reader=pin("quantity-reader"),
                    use="fixture-" + k, semantics=SEMANTICS, computations=COMPUTATIONS, replay_at=REPLAY)
        raw = encode(case["inputs"])
        pending = reviewed_derive(raw=raw, **args)
        decision = dict(profile=ACCESS, scope=pending["scope_sha256"], decision="approved",
                        review=pin("synthetic-scientific-decision"), until=first["until"])
        decision["from"] = first["from"]
        grant = encode(decision)
        args.update(decision=grant, trusted=digest(grant))
        before = reviewed_derive(raw=raw, **args)
        who = "y" if k == "D7" else "x"
        value = {"D7": 3, "P7": 5, "L7": 8, "R7": 4, "C7": 4}[k]
        changed = dict(case["inputs"])
        changed[who] = dict(changed[who], value=q(value))
        after = reviewed_derive(raw=encode(changed), **args)
    return dict(before=before, after=after, replacement=changed, decision=decision,
                receipts=[first, second])


def execute(k, case):
    if k.endswith("7"):
        return substitute(k, case)
    try:
        system = encode(case["system"])
        if "args" in case:
            return UnitSystem(system).convert(*case["args"])
        raw = encode(case["method"])
        return derive(raw, digest(raw), system, encode(case["inputs"]))
    except (UnsupportedOperation, DataError) as error:
        return dict(error=type(error).__name__, detail=str(error))


ERRORS = {
    "D3": "/result: inadmissible additive signature",
    "D5": "/result: missing operation rule",
    "D6": "/result: unsupported operator futureSubtract",
    "P3": "/parameters/x: shifted input cannot supply an amount",
    "P5": "/inputs/x: expected exactly type, unit, value",
    "P6": "/parameters: token-bytes",
    "L3": "/result: scalar coercion",
    "L5": "/result/args/0: expected exactly literal, type",
    "L6": "/result/args/0/literal: type futureScalar",
    "R3": "/definitions/d: circular dependency",
    "R5": "/result: expected exactly dependency",
    "R6": "/definitions/0: expanded-depth",
    "C5": "/edges/1: positive conversion factor required",
    "C6": "/units: token-bytes",
    "C8": "/edges/2: inconsistent conversion cycle",
}
FIRST = dict(D=5, P=6, L=6, R=12, C=11)


def matches(k, case, result):
    if k in ERRORS:
        return result == dict(error="UnsupportedOperation" if k.endswith("6") else "DataError",
                              detail=ERRORS[k])
    family, n = k
    r = result
    if n == "7":
        before, after = r["before"], r["after"]
        new = digest(encode(r["replacement"]))
        old = digest(encode(case["inputs"]))
        who, amount = dict(D=("y", 3), P=("x", 5), L=("x", 8), R=("x", 4), C=("x", 4))[family]
        revised = dict(case["inputs"])
        revised[who] = dict(revised[who], value=q(amount))
        if revised != r["replacement"] or len(r["receipts"]) != 2:
            return False
        packages = [dict(owner=p["dataset"], document=p["document"], receipt=digest(encode(p)))
                    for p in r["receipts"]]
        for attempt, inputs in ((before, old), (after, new)):
            if not (attempt["mode"] == "historical" and attempt["inputs"] == inputs
                    and attempt["evaluated_at"] == "2026-01-01T10:00:00+00:00"
                    and attempt["scope"]["packages"] == packages
                    and attempt["scope_sha256"] == digest(encode(attempt["scope"]))):
                return False
        if not (before["admission"] == "historical" and before["outcome"] == "known"
                and not before["issues"] and before["scope"]["inputs"] == old != new
                and before["decision"] == after["decision"] == digest(encode(r["decision"]))
                and before["scope_sha256"] == r["decision"]["scope"]
                and after["scope"] == dict(before["scope"], inputs=new)
                and after["admission"] == "withheld" and after["outcome"] == "unauthorized"
                and after["issues"] == [dict(reason="different-scope")]
                and "calculation" not in after and "value" not in after):
            return False
        r = before["calculation"]
    if r.get("authority") != "conditional" or r.get("system") != digest(encode(case["system"])):
        return False
    if "args" in case:
        if [r[x] for x in ("input", "from", "to", "role")] != case["args"]:
            return False
        if n in "34":
            return ("value" not in r and (r["status"], r["reason"]) ==
                    (("incompatible", "kind-dimension-or-basis") if n == "3" else
                     ("insufficient-evidence", "no-conversion-path")))
        if r["factor"] != q(2) or r["offset"] != q(5 if n == "1" else 0):
            return False
    else:
        if not (r["definition"] == digest(encode(case["method"]))
                and r["inputs"] == digest(encode(case["inputs"]))
                and r["evidence_status"] == "unverified"
                and r["unit"] == ("S" if family == "C" else "A")
                and r["role"] == {"D": "difference", "C": "level"}.get(family, "amount")):
            return False
        if family == "L" and "/result/args/0" not in r["visited"]:
            return False
        if k in ("R1", "R7") and (r["visited"].count("/definitions/d") != 2 or r["nodes"] != 9):
            return False
        if k == "R2" and r["nodes"] != 32:
            return False
        if n in "48":
            status = "conflicting" if n == "8" else "unknown" if k == "P4" else "unobserved"
            gap = dict(status=status, path="/inputs/y" if k == "D4" else "/inputs/x",
                       reason="disagreement" if n == "8" else "pending")
            return "value" not in r and r["gaps"] == [gap] and all(r[a] == b for a, b in gap.items())
        if family in "PC":
            step, = r["conversions"]
            if (step["declared_role"] != r["role"] or step["semantic_type"] != r["output"]
                    or step["input"] != case["inputs"]["x"]["value"] or step["value"] != r["value"]):
                return False
            if (step["from"], step["to"], step["factor"], step["offset"]) != (
                    ("B", "A", q(2), q(0)) if family == "P" else ("A", "S", q(2), q(5))):
                return False
        if r["gaps"]:
            return False
    value = FIRST[family] if n in "17" else 2 if k == "R2" else 0
    return r["status"] == "known" and r["value"] == q(value)


def report():
    if sha256((ROOT / "quantity-oracle.psv").read_bytes()).hexdigest() != ORACLE:
        raise ValueError("changed quantity answer sheet")
    controls = {}
    expected = {f + str(i): (op, branch) for f, op in OPS.items()
                for i, branch in enumerate(BRANCHES, 1)}
    for row in rows(ROOT, "quantity-oracle.psv", "id operation branch scenario expected why"):
        k = row["id"]
        if expected.pop(k, None) != (row["operation"], row["branch"]):
            raise ValueError("unexpected quantity case")
        case = request(k)
        actual = execute(k, case)
        controls["quantity-" + k] = dict(answer=row, request=case, actual=actual,
                                         matched=matches(k, case, actual))
    if expected:
        raise ValueError("missing quantity case")
    return dict(tested=len(controls), failed=sum(not c["matched"] for c in controls.values()),
                controls=controls)
