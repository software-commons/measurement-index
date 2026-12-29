"""Conditional method, applicability and comparison scenarios. No active grants."""

from copy import deepcopy
from fractions import Fraction

from commons_engine import DataError, UnsupportedOperation, encode, parse
from measurement import context, proxy
from measurement.exact import Arithmetic, parse_rational, render
from measurement.method import derive
from measurement.units import PROFILE, UnitSystem
from .composite_example import method
from .limits_example import pin, q
from .scope_probe import fingerprint, probe, verified
from .series import request_pins, reviewed_replay

ORACLE = "4f1c967a508ffa72c6a1bc76441d86a7ccccf7197986c53771a5c28208e4ddcd"
OPS = dict(M="validate-method", A="applicability", C="assess")
REQUESTS = "c0e2be8c8c1ab4d090bef5aac111197237b4d33adb65336c5cc517f06e9c456f"
RESULTS = "4729544cdecb7cacfe1d427731fd48e30e8a99444b7cd05fc4ca43b443cd75b0"
COMMON = ["measurement/exact.py", "measurement/expression.py", "schemas/domain/rational.schema.json"]
CONTEXT = COMMON + ["measurement/context.py", "docs/context.md", "schemas/domain/context-rule.schema.json"]
UNITS = ["measurement/units.py", "docs/units.md", "schemas/domain/unit-system.schema.json"]
FILES = dict(M=COMMON + UNITS + ["measurement/method.py", "docs/quantity-methods.md",
                                "schemas/domain/quantity-method.schema.json",
                                "schemas/domain/expression.schema.json", "docs/expressions.md"],
             A=CONTEXT + UNITS + ["measurement/proxy.py", "measurement/method.py",
                                  "docs/proxy.md", "schemas/domain/proxy.schema.json"],
             C=CONTEXT + UNITS)


def composite(k):
    system, doc = method(Fraction(1, 3) if k == "M2" else Fraction(1, 2))
    rules = doc["rules"]
    if k == "M3":
        doc["program"]["result"]["args"][0]["args"][1]["args"][0]["op"] = "add"
    elif k == "M4":
        del rules["/result"]
    elif k == "M5":
        rules["/unused"] = deepcopy(rules["/result"])
    elif k == "M6":
        doc["profile"] = "measurement/quantity-method/99"
    elif k == "M8":
        rules["/result/args/0/args/1/args/1"]["evidence"]["sha256"] = "0" * 64
    values = {axis + "-" + key: dict(type=axis, unit=axis, value=q(n))
              for axis, value in (("x", 2), ("y", 8))
              for key, n in (("value", value), ("low", 0), ("high", 10))}
    return dict(method=doc, pin=fingerprint(doc), system=system, values=values)


def pair(k):
    meanings = ["denominator", "load", "method"]
    conditions = {key: dict(meaning=key, relation="same-label",
                            requires=["load"] if key == "method" else []) for key in meanings}
    labels = dict(load="burst" if k == "A2" else "steady", denominator="attempts", method="wall")
    left, right = labels.copy(), labels.copy()
    if k in ("A4", "C4"):
        right["load"] = dict(status="unknown", reason="no load record")
    if k in ("A4", "C8"):
        right["method"] = "cpu"
    if k in ("A6", "A8"):
        right["denominator"] = "successes"
    if k in ("A5", "C5"):
        key = "load" if k == "A5" else "denominator"
        del left[key], right[key]
    if k in ("A6", "C6"):
        meanings.remove("load" if k == "A6" else "method")
    scope = dict(operation=OPS[k[0]], use="synthetic")
    rule = dict(profile=context.PROFILE, **scope, conditions=conditions)
    case = dict(rule=rule, pin=fingerprint(rule), understood=meanings,
                request=dict(**scope, left=left, right=right))
    if k.startswith("C"):
        units = {u: dict(kind="duration", basis="example", dimension={"time": q(1)},
                         origin="absolute") for u in ("ms", "s")}
        edge = {"from": "ms", "to": "s", "factor": render(Fraction(1, 1000)), "offset": q(0)}
        system = dict(profile=PROFILE, units=units, edges=[edge])
        case.update(system=system, source="s" if k == "C1" else "ms", target="s",
                    value=q({"C1": 2, "C3": 2001}.get(k, 1500)), limit=q(2))
    return case


def indicator():
    scope = {name: pin(name) for name in proxy.SCOPE}
    claims = {name: pin(name) for name in proxy.PREMISES}
    doc = dict(profile=proxy.PROFILE, requested=scope, validated=deepcopy(scope),
               direct=dict(observation=pin("observation"), claim=pin("direct")),
               claims=claims, alternatives={}, limitations="synthetic setting only")
    direct = {k: scope[k] for k in ("indicator", "method", "population", "context")}
    direct["observation"] = doc["direct"]["observation"]
    warrant = fingerprint(dict(scope, claims=claims, alternatives={}, limitations=doc["limitations"]))
    decisions = {fingerprint(dict(scope=warrant, premise=n, claim=c)):
                 "excluded" if n == "relationship" else "supported" for n, c in claims.items()}
    decisions[fingerprint(dict(scope=direct, premise="direct", claim=pin("direct")))] = "supported"
    return dict(proxy=doc, pin=fingerprint(doc), decisions=decisions)


def request(k):
    if k.endswith("7"):
        return dict(original=request(k[0] + "1"), replacement=request(k[0] + "2"))
    if k.startswith("M"):
        return composite(k)
    return indicator() if k == "A3" else pair(k)


def evaluate(raw):
    case = parse(raw)
    if "method" in case:
        return derive(encode(case["method"]), case["pin"], encode(case["system"]), encode(case["values"]))
    if "proxy" in case:
        return proxy.assess(encode(case["proxy"]), case["pin"], decisions=case["decisions"])
    match = context.match(encode(case["rule"]), case["pin"], encode(case["request"]),
                          understood=set(case["understood"]))
    result = dict(context=match)
    if "system" in case and match["outcome"] == "valid-comparison":
        arithmetic = Arithmetic()
        conversion = UnitSystem(encode(case["system"])).convert(
            case["value"], case["source"], case["target"], "difference", arithmetic=arithmetic)
        result["conversion"] = conversion
        if conversion["status"] == "known":
            result["le"] = arithmetic.apply("compare", parse_rational(conversion["value"]),
                                             parse_rational(case["limit"])) <= 0
    return result


def contract(f):
    return dict(operation=OPS[f], files=FILES[f], output="conditional")


def execute(k, case):
    if k.endswith("7"):
        return probe(contract(k[0]), case["original"], case["replacement"], evaluate)
    try:
        return evaluate(encode(case))
    except UnsupportedOperation as err:
        return dict(error="unsupported", reason=str(err))
    except DataError as err:
        return dict(error="invalid", reason=str(err))


def boundary(k):
    if k.endswith("7"):
        return "historical-scope"
    if k == "A3":
        return "proxy-applicability"
    return {"M": "quantity-method", "A": "context", "C": "context-and-units"}[k[0]]


def check_scope(k, case, actual):
    return not k.endswith("7") or verified(contract(k[0]), case["original"], case["replacement"], actual)


def matches(k, case, actual):
    inputs = request_pins("binding", REQUESTS, OPS)
    outputs = request_pins("binding", RESULTS, OPS, results=True)
    return (fingerprint(case) == inputs[k] and fingerprint(actual) == outputs[k]
            and check_scope(k, case, actual))


def report():
    return reviewed_replay("binding", ORACLE, OPS, request, execute, REQUESTS, RESULTS,
                           fingerprint, additional=check_scope)
