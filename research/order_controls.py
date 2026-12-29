"""Conditional in-range, guard and Pareto controls with a separate synthetic host."""

from copy import deepcopy

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement import limits, pareto
from .limits_example import endpoint, exact, pin
from .pareto_example import axis
from .scope_probe import fingerprint, probe, verified
from .series import replay

ORACLE = "6e923ec1abe921af5af024dc4c8800e25af8a0ecdf34e0a492a2e9e4752a4028"
OPS = dict(R="in-range", G="guard", P="pareto")
COMMON = ["measurement/intervals.py", "measurement/expression.py", "measurement/method.py",
          "measurement/units.py", "measurement/exact.py", "docs/observation-limits.md",
          "schemas/domain/observation-limits.schema.json", "schemas/domain/rational.schema.json"]
VECTORS = COMMON + ["measurement/pareto.py", "docs/pareto.md", "schemas/domain/pareto.schema.json"]
FILES = dict(R=COMMON + ["measurement/limits.py"], G=VECTORS, P=VECTORS)


def band(a, b, left=True, right=True):
    return dict(kind="interval", lower=endpoint(a, left), upper=endpoint(b, right))


def row(label, **values):
    return dict(subject=pin("subject-" + label), evidence=pin("source-" + label), values=values)


def gap(state="unobserved"):
    return dict(status=state, reason="lost record")


def reading(k):
    axes = dict(occurrence="completed", outcome="succeeded", acceptance="accepted",
                validity="valid", eligibility="eligible", coverage="complete",
                availability="observed", limit="exact")
    doc = dict(profile="measurement/observation-limits/99" if k == "R6" else limits.PROFILE,
               scope={p: pin(p) for p in limits.PINS}, axes=axes, operation="in-range",
               reference=band(1, 2, k != "R2", k != "R3"), reason="synthetic reading")
    if k == "R4":
        axes.update(availability="unobserved", limit="missing")
        doc["reason"] = "lost record"
    else:
        doc.update(receipt=pin("reading"), support=exact(2))
    if k in ("R2", "R8"):
        axes.update(availability="bounded", limit="interval-censored")
        doc["support"] = band(1, 2, False) if k == "R2" else band(2, 3)
    if k == "R5":
        del doc["reference"]["upper"]["included"]
    return doc


def request(k):
    if k.startswith("R"):
        return reading(k)
    axes = dict(x=axis("x", "maximize" if k == "P2" else "minimize"))
    if k.startswith("G"):
        axes["t"] = dict(axis("t", "constraint-only"),
                         guard=dict(rule=pin("guard"), allowed=dict(kind="upper", upper=endpoint(2, True))))
        entries = dict(a=row("a", x=exact(1), t=exact(2)), b=row("b", x=exact(2), t=exact(1)),
                       c=row("c", x=gap() if k == "G3" else exact(0),
                             t={"G2": band(1, 2, False), "G4": gap("unavailable"),
                                "G8": band(2, 3)}.get(k, exact(3))))
        if k == "G5":
            del entries["c"]["values"]["t"]
    else:
        axes["y"] = axis("y", "maximize")
        entries = dict(a=row("a", x=exact(1), y=exact(3)), b=row("b", x=exact(2), y=exact(2)))
        if k == "P3":
            entries["a"]["values"].update(x=band(1, 2), y=exact(2))
        if k in ("P4", "P8"):
            entries["b"]["values"]["y"] = gap() if k == "P4" else dict(
                status="conflicting", reason="incompatible reports")
        if k == "P5":
            del axes["x"]["preference"]
    return dict(profile="measurement/pareto/99" if k.endswith("6") else pareto.PROFILE,
                scope={p: pin(p) for p in pareto.SCOPE}, axes=axes, alternatives=entries)


def replacement(f, doc):
    new = deepcopy(doc)
    if f == "P":
        new["axes"]["x"]["preference"] = "maximize"
    else:
        allowed = new["reference"] if f == "R" else new["axes"]["t"]["guard"]["allowed"]
        allowed["upper"]["included"] = False
    return new


def reader(f):
    return limits if f == "R" else pareto


def decisions(f, case):
    key = fingerprint(case)
    return {fingerprint(dict(request=key, premise=p)): "supported" for p in reader(f).PREMISES}


def contract(f, host):
    return dict(operation=OPS[f], files=FILES[f], profile=reader(f).PROFILE,
                premises=fingerprint(host), output=dict(R="value", G="guards", P="frontier")[f])


def execute(k, case):
    f = k[0]
    host = decisions(f, case)

    def evaluate(raw):
        return reader(f).assess(raw, digest(raw), decisions=host)

    if k.endswith("7"):
        return probe(contract(f, host), case, replacement(f, case), evaluate)
    try:
        return evaluate(encode(case))
    except (DataError, UnsupportedOperation) as error:
        return dict(error=type(error).__name__, detail=str(error))


ERRORS = {
    "R5": "/reference/upper: expected exactly value, included",
    "R6": "/profile: unknown limits profile",
    "G5": "/alternatives/c/values: expected exactly t, x",
    "P5": "/axes/x: expected exactly measure, unit, direction, preference",
    "G6": "/profile: unknown comparison",
    "P6": "/profile: unknown comparison",
}


def envelope(f, case):
    result = dict(request=fingerprint(case), axes=case["axes"],
                  review=dict.fromkeys(reader(f).PREMISES, "supported"))
    if f == "R":
        return dict(result, reason=case["reason"])
    return dict(result, alternatives=case["alternatives"])


def screening(k, base):
    pending = k in ("G4", "G8")
    pair = dict(left="a", right="b", axes=dict(x="left"), result="left-dominates")
    guards = dict(a=dict(t=True), b=dict(t=True), c=dict(t=None if pending else k == "G2"))
    if k == "G2":
        pairs = [pair] + [dict(left=x, right="c", axes=dict(x="right"), result="right-dominates")
                          for x in "ab"]
        return dict(base, guards=guards, pairs=pairs, omitted={}, included=list("abc"),
                    frontier=["c"], basis="entire-roster", outcome="valid-comparison")
    omission = dict(reason="incomplete" if pending else "constraint-violation",
                    missing={"G3": ["x"], "G4": ["t"]}.get(k, []),
                    unresolved=["t"] if pending else [], failed=[] if pending else ["t"])
    return dict(base, guards=guards, pairs=[pair], omitted=dict(c=omission), included=list("ab"),
                frontier=["a"], basis="complete-eligible-subset",
                outcome="insufficient-evidence" if pending else "valid-comparison")


def expected(k, case):
    base = envelope(k[0], case)
    if k[0] == "G":
        return screening(k, base)
    if k[0] == "R":
        if k == "R4":
            return dict(base, outcome="insufficient-evidence")
        if k == "R8":
            return dict(base, outcome="insufficient-evidence", ambiguity="mixed-truth")
        return dict(base, outcome="valid-comparison", value=k != "R3")
    base.update(guards=dict(a={}, b={}))
    if k in ("P4", "P8"):
        omission = dict(reason="incomplete", missing=["y"], unresolved=[], failed=[])
        return dict(base, included=["a"], omitted=dict(b=omission), pairs=[],
                    outcome="insufficient-evidence", reason="incomplete")
    pair = dict(left="a", right="b", axes=dict(x="left", y="left"), result="left-dominates")
    base.update(pairs=[pair], omitted={}, included=list("ab"))
    if k == "P3":
        pair.update(axes=dict(x="left-or-equal", y="equal"), result="unresolved")
        return dict(base, outcome="insufficient-evidence")
    if k == "P2":
        pair.update(axes=dict(x="right", y="left"), result="trade-off")
    return dict(base, frontier=list("ab") if k == "P2" else ["a"],
                outcome="valid-comparison", basis="entire-roster")


def matches(k, case, actual):
    if k in ERRORS:
        return actual == dict(error="UnsupportedOperation" if k.endswith("6") else "DataError",
                              detail=ERRORS[k])
    f = k[0]
    if k.endswith("7"):
        spec = contract(f, decisions(f, case))
        if not verified(spec, case, replacement(f, case), actual):
            return False
        actual = actual["calculation"]
    return encode(actual) == encode(expected(k, case))


def report():
    return replay("order", ORACLE, OPS, request, execute, matches)
