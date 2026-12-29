"""Cross two known scalar requests under one synthetic historical grant."""

from commons_engine import digest, encode, parse
from measurement.expression import evaluate
from . import scalar_controls as scalar
from .ledger import ROOT, rows
from .scope_probe import probe, verified

ORACLE = "527f8ecef34b623db21554537fe41c3cdfdf7784737ee508e21fa5cd595ccae7"
SCALAR = "da32005194afffa6800b1605fd8e7fc12c7454029cee0d0d7500e1bb814d3eaa"
FILES = ["measurement/exact.py", "measurement/expression.py", "docs/exact.md",
         "docs/expressions.md", "schemas/domain/expression.schema.json",
         "schemas/domain/rational.schema.json", "research/scalar_grants.py"]


def pairs():
    name = "scalar-grant-oracle.psv"
    if (digest((ROOT / name).read_bytes()) != ORACLE or
            digest((ROOT / "scalar-oracle.psv").read_bytes()) != SCALAR):
        raise ValueError("changed scalar grant basis")
    available = {}
    for key, op, _, program, inputs, answer in scalar.cases(ROOT):
        if answer.get("status") == "known":
            if key in available:
                raise ValueError("duplicate scalar case")
            available[key] = (op, dict(program=program, inputs=inputs), answer)
    pending = set(scalar.SCOPE)
    result = {}
    for row in rows(ROOT, name, "operation original replacement why"):
        op = row["operation"]
        if op not in pending:
            raise ValueError("unexpected scalar grant")
        pending.remove(op)
        first, original, expected = available[row["original"]]
        second, replacement, alternate = available[row["replacement"]]
        if first != op or second != op or encode(original) == encode(replacement):
            raise ValueError("invalid scalar substitution")
        result[op] = dict(answer=row, original=original, replacement=replacement,
                          expected=expected, alternate=alternate)
    if pending:
        raise ValueError("missing scalar grant")
    return result


def contract(op):
    return dict(operation=op, files=FILES, output="typed-scalar")


def execute(op, pair):
    visits = []

    def calculate(raw):
        visits.append(digest(raw))
        request = parse(raw)
        program = request["program"]
        if program["result"]["op"] != op:
            raise ValueError("different scalar operation")
        return evaluate(encode(program), encode(request["inputs"]))

    result = probe(contract(op), pair["original"], pair["replacement"], calculate)
    return dict(replay=result, visits=visits)


def matches(op, pair, actual):
    replay = actual["replay"]
    return (actual["visits"] == [digest(encode(pair["original"]))]
            and verified(contract(op), pair["original"], pair["replacement"], replay)
            and encode(replay["calculation"]) == encode(pair["expected"]))


def report():
    controls = {}
    for op, pair in pairs().items():
        actual = execute(op, pair)
        controls[op] = dict(pair=pair, actual=actual, matched=matches(op, pair, actual))
    return dict(controls=controls, tested=len(controls),
                failed=sum(not row["matched"] for row in controls.values()))
