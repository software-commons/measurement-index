"""Exercise inert descriptions against independent expectations."""

import csv
from hashlib import sha256
from io import StringIO

from commons_engine import DataError, digest, encode
from measurement.specialist import (CONTRACT, OPERATIONS, PORT, PREMISES, PROFILE, QUESTIONS,
                                    binding, inspect)
from .ledger import ROOT
from .limits_example import pin

ORACLE = "5740e7531bc2c295a41593f5aaf678364c54a02f4e68d95cc0b925505c9a5c30"
BRANCH = dict(baseline="supported", adverse="counterexample", missing="missing",
              conflict="conflict", malformed="malformed", feature="unsupported")


def sheet():
    raw = (ROOT / "specialist-oracle.psv").read_bytes()
    if sha256(raw).hexdigest() != ORACLE:
        raise ValueError("changed specialist answers")
    rows = csv.DictReader(StringIO(raw.decode("utf-8")), delimiter="|", quoting=csv.QUOTE_NONE)
    if rows.fieldnames != "operation scenario premise state expected reason".split():
        raise ValueError("unexpected columns")
    pending = {(op, scenario) for op in OPERATIONS for scenario in BRANCH}
    for row in rows:
        key = (row["operation"], row["scenario"])
        if key not in pending or None in row or not all(row.values()):
            raise ValueError("invalid specialist case")
        pending.remove(key)
        yield row
    if pending:
        raise ValueError("missing specialist case")


def descriptor(op):
    def refs(role, names):
        return {k: pin(f"{op}/{role}/{k}") for k in names}

    return dict(profile=PROFILE, operation=op, contract=refs("contract", CONTRACT),
                inputs={"argument": refs("argument", PORT)}, outputs={"result": refs("result", PORT)},
                features=refs("feature", ["language"]),
                assumptions={"condition": refs("assumption", ("condition", "evidence",
                                                               "challenge", "failure"))},
                questions={k: refs(k, names) for k, names in QUESTIONS.items()})


def execute(row):
    scenario = row["scenario"]
    doc = descriptor(row["operation"])
    if scenario == "malformed":
        del doc["outputs"]["result"]["unit"]
    feature = digest(encode(doc["features"]["language"]))
    understood = set() if scenario == "feature" else {feature}
    premises = [*PREMISES, *("question/" + k for k in QUESTIONS), "assumption/condition"]
    states = dict.fromkeys(premises, "supported")
    key = row["premise"]
    if scenario in ("adverse", "missing", "conflict"):
        if key not in states:
            raise ValueError("unknown premise")
        states[key] = row["state"]
    elif (key, row["state"]) != ("-", "-"):
        raise ValueError("unexpected intervention")
    raw = encode(doc)
    request = digest(raw)
    decisions = {binding(request, k): v for k, v in states.items()}
    try:
        actual = inspect(raw, request, understood=understood, decisions=decisions)
    except DataError as error:
        actual = dict(interpretation="DataError", diagnostic=str(error))
        valid = scenario == "malformed" and "/outputs/result" in str(error)
    else:
        valid = (scenario != "malformed" and actual["request"] == request
                 and actual["descriptor"] == doc and actual["review"] == states
                 and actual["missing"] == ([] if understood else ["language"])
                 and actual["computation"] == "unsupported-computation"
                 and actual["admission"] == "inspection-only"
                 and set(actual) == {"interpretation", "computation", "admission", "review",
                                     "missing", "descriptor", "declared_applicable", "request"}
                 and set(actual["declared_applicable"]) == set(QUESTIONS))
    return dict(answer=row, descriptor=doc, digest=request, decisions=decisions,
                understood=sorted(understood), actual=actual,
                matched=valid and actual["interpretation"] == row["expected"])


def report():
    controls = {f"op/{r['operation']}/{r['scenario']}": execute(r) for r in sheet()}
    return dict(controls=controls, tested=len(controls), oracle=ORACLE,
                failed=sum(not c["matched"] for c in controls.values()))
