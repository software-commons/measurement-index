"""Development controls for finite scalar computation. No current authority."""

from decimal import Decimal

from commons_engine import DataError, UnsupportedOperation, encode, parse
from measurement import exact, expression
from .scope_probe import fingerprint, probe, verified
from .series import replay, request_pins

OPS = dict(B="budget", P="precision")
SOURCES = ["measurement/exact.py", "measurement/expression.py", "docs/exact.md",
           "docs/expressions.md", "schemas/domain/rational.schema.json",
           "schemas/domain/expression.schema.json"]
FILES = dict.fromkeys(OPS, SOURCES)
LIMIT = 1_048_576
REQUESTS = "7a0e1980d7e49af3843865eacaaf68951d32a9499f1cfdf942ef3e173526fb50"
ORACLE = "b53cf3cb09ebc3d40c0899f52c3e868620f861647e20ffa3c2a2b3f733f4181d"
H = 1 << 4094
M = (1 << 4096) - 1


def q(n, d=1):
    # Format independent integer fixtures without invoking the reader's renderer.
    return dict(numerator=str(Decimal(n)), denominator=str(Decimal(d)))


def literal(n, d=1):
    return dict(type="rational", literal=q(n, d))


def request(k):
    if k in ("B2", "B3"):
        return dict(op="abs", operand=q(-3, 2), calls=LIMIT, continuation=k == "B3")
    if k in ("B1", "B7"):
        return dict(op="power", args=[q(3, 2), q(-5)])
    if k == "P1":
        return dict(op="abs", args=[q(-M)])
    if k in ("P2", "P6", "P7"):
        return dict(op="multiply", args=[q(1, 2*H if k == "P6" else H), q(1, 2)])
    if k == "P3":
        return dict(op="subtract", args=[q(H, 5), q(H, 5)])
    parameters, inputs = {}, {}
    if k.endswith(("4", "8")):
        parameters["x"] = "rational"
        inputs["x"] = (dict(status="unobserved", reason="no reading") if k.endswith("4")
                       else dict(status="conflicting", reason="readings disagree"))
        x = dict(parameter="x")
        op, args = ("abs", [x]) if k[0] == "B" else ("multiply", [x, literal(1, 2)])
    else:
        op, args = {"B5": ("abs", []), "B6": ("sqrt", [literal(2)]),
                    "P5": ("power", [literal(2), literal(1, 2)])}[k]
    return dict(program=dict(profile=expression.PROFILE, parameters=parameters, definitions={},
                             result=dict(op=op, args=args)), inputs=inputs)


def replacement(f):
    if f == "B":
        return dict(op="power", args=[q(5, 2), q(-5)])
    return dict(op="multiply", args=[q(1, H), q(1, 3)])


def contract(f):
    return dict(operation=OPS[f], files=FILES[f], output="charged-rational",
                scalar="power" if f == "B" else "multiply")


def scalar(raw):
    case = parse(raw)
    meter = exact.Arithmetic()
    operands = [exact.parse_rational(arg) for arg in case["args"]]
    try:
        value = meter.apply(case["op"], *operands)
    except UnsupportedOperation as error:
        return dict(steps=meter.used, error=type(error).__name__, detail=str(error),
                    category="unsupported-computation")
    return dict(value=exact.render(value), steps=meter.used)


def evaluate(case):
    try:
        compiled = expression.Compiler(case["program"])
    except (DataError, UnsupportedOperation) as error:
        return dict(stage="compile", error=type(error).__name__, detail=str(error), steps=0)
    execution = expression.Evaluation(expression.bind(compiled.parameters, case["inputs"]))
    return expression.execute(compiled, execution, case["program"], case["inputs"])


def boundary(case):
    """Execute B2 and its immediate continuation B3 on a single fresh meter."""
    meter = exact.Arithmetic()
    operand = exact.parse_rational(case["operand"])
    first = meter.used
    correct = 0
    for i in range(1, case["calls"] + 1):
        last = meter.apply(case["op"], operand)
        if last.numerator == 3 and last.denominator == 2 and meter.used == i:
            correct += 1
    before = dict(initial=first, steps=meter.used, verified=correct, last=exact.render(last))
    try:
        extra = dict(value=exact.render(meter.apply(case["op"], operand)))
    except UnsupportedOperation as error:
        extra = dict(error=type(error).__name__, detail=str(error), category="unsupported-computation")
    return before, dict(extra, prefix=fingerprint(before), steps=meter.used, attempt=case["calls"] + 1)


def expected(k, case):
    if k in ("B1", "B7"):
        return dict(value=q(32, 243), steps=6)
    if k == "B2":
        return dict(initial=0, verified=1048576, steps=1048576, last=q(3, 2))
    if k == "B3":
        return dict(prefix=fingerprint(expected("B2", case)), steps=1048576, attempt=1048577,
                    error="UnsupportedOperation", category="unsupported-computation", detail="scalar-steps")
    if k == "P1":
        return dict(value=q(4*H - 1), steps=1)
    if k in ("P2", "P7"):
        return dict(value=q(1, 1 << 4095), steps=1)
    if k in ("P3", "P6"):
        return dict(error="UnsupportedOperation", category="unsupported-computation", detail="integer-bits",
                    steps=1)
    if k in ("B5", "B6", "P5"):
        reason = {"B5": "wrong arity", "B6": "unsupported operator sqrt",
                  "P5": "power requires a literal integer exponent"}[k]
        return dict(stage="compile", steps=0, detail="/result: " + reason,
                    error="UnsupportedOperation" if k == "B6" else "DataError")
    gap = dict(status="unobserved" if k.endswith("4") else "conflicting", path="/inputs/x",
               reason="no reading" if k.endswith("4") else "readings disagree")
    visited = ["/result", "/result/args/0"]
    if k[0] == "P":
        visited.append("/result/args/1")
    return dict(**gap, gaps=[gap], definition=fingerprint(case["program"]), inputs=fingerprint(case["inputs"]),
                type="rational", steps=1, visited=visited, nodes=len(visited))


def pins():
    return request_pins("bounds", REQUESTS, OPS, ("B7-new", "P7-new"))


def matches(k, case, actual, reviewed=None):
    if reviewed is None:
        reviewed = pins()
    if fingerprint(case) != reviewed[k]:
        return False
    if k.endswith("7"):
        if fingerprint(actual["replacement"]) != reviewed[k + "-new"]:
            return False
        if not verified(contract(k[0]), case, replacement(k[0]), actual):
            return False
        actual = actual["calculation"]
    return encode(actual) == encode(expected(k, case))


def report():
    reviewed = pins()
    cases = {k: replacement(k[0]) if k.endswith("-new") else request(k) for k in reviewed}
    if any(fingerprint(data) != reviewed[k] for k, data in cases.items()):
        raise ValueError("changed bounds request")
    run = {}

    def execute(k, case):
        if k in ("B2", "B3"):
            if encode(case) != encode(dict(op="abs", operand=q(-3, 2), calls=1048576,
                                           continuation=k == "B3")):
                raise ValueError("invalid shared budget request")
            if not run:
                run["B2"], run["B3"] = boundary(case)
            return run["B3" if case["continuation"] else "B2"]
        if k.endswith("7"):
            return probe(contract(k[0]), case, cases[k + "-new"], scalar)
        if "program" in case:
            return evaluate(case)
        return scalar(encode(case))

    return replay("bounds", ORACLE, OPS, cases.__getitem__, execute,
                  lambda k, case, actual: matches(k, case, actual, reviewed))
