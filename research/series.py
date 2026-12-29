"""Bind eight-case development runs to independent answer sheets."""

from hashlib import sha256

from .ledger import ROOT, rows


BRANCHES = ("supported", "supported", "counterexample", "missing", "malformed",
            "unsupported", "unauthorized", "conflict")


def request_pins(family, expected_digest, operations, extra=()):
    raw = (ROOT / (family + "-requests.psv")).read_bytes()
    if sha256(raw).hexdigest() != expected_digest:
        raise ValueError("changed " + family + " request pins")
    header, *lines = raw.decode("ascii").splitlines()
    pins = dict(line.split("|") for line in lines)
    expected = {f + str(i) for f in operations for i in range(1, 9)} | set(extra)
    if header != "id|sha256" or len(lines) != len(pins) or set(pins) != expected:
        raise ValueError("invalid " + family + " request pins")
    return pins


def replay(family, oracle, operations, request, execute, matches):
    name = family + "-oracle.psv"
    if sha256((ROOT / name).read_bytes()).hexdigest() != oracle:
        raise ValueError("changed " + family + " answer sheet")
    expected = {f + str(i): (op, branch) for f, op in operations.items()
                for i, branch in enumerate(BRANCHES, 1)}
    answers = list(rows(ROOT, name, "id operation branch scenario expected why"))
    for row in answers:
        if expected.pop(row["id"], None) != (row["operation"], row["branch"]):
            raise ValueError("unexpected " + family + " case")
    if expected:
        raise ValueError("missing " + family + " case")
    controls = {}
    for row in answers:
        k = row["id"]
        case = request(k)
        actual = execute(k, case)
        controls[family + "-" + k] = dict(answer=row, request=case, actual=actual,
                                           matched=matches(k, case, actual) is True)
    return dict(tested=len(controls), failed=sum(not c["matched"] for c in controls.values()),
                controls=controls)
