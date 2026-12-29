"""Bind eight-case development runs to independent answer sheets."""

from hashlib import sha256

from .ledger import ROOT, rows


BRANCHES = ("supported", "supported", "counterexample", "missing", "malformed",
            "unsupported", "unauthorized", "conflict")


def request_pins(family, expected_digest, operations, extra=(), *, results=False):
    group = "result" if results else "request"
    raw = (ROOT / (family + "-" + group + "s.psv")).read_bytes()
    if sha256(raw).hexdigest() != expected_digest:
        raise ValueError(f"changed {family} {group} pins")
    header, *lines = raw.decode("ascii").splitlines()
    pins = dict(line.split("|") for line in lines)
    expected = {f + str(i) for f in operations for i in range(1, 9)} | set(extra)
    if header != "id|sha256" or len(lines) != len(pins) or set(pins) != expected:
        raise ValueError(f"invalid {family} {group} pins")
    return pins


def reviewed_replay(family, oracle, operations, request, execute, inputs, outputs, fingerprint,
                    *, additional=None):
    """Check exact independently reviewed examples alongside prospective expectations."""
    before = request_pins(family, inputs, operations)
    after = request_pins(family, outputs, operations, results=True)
    cases = {k: request(k) for k in before}
    if any(fingerprint(case) != before[k] for k, case in cases.items()):
        raise ValueError("changed " + family + " request")

    def matches(k, case, actual):
        return (fingerprint(case) == before[k] and fingerprint(actual) == after[k]
                and (additional is None or additional(k, case, actual) is True))

    return replay(family, oracle, operations, cases.__getitem__, execute, matches)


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
