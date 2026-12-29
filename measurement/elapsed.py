"""Conditional execution of the elapsed duration reference with typed quantity methods."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from . import definition, expression, method
from .exact import parse_rational
from .expression import fields, name, require
from .units import ONE

PROFILE = "measurement/elapsed-reference/1"
REFERENCE = "8420454265867be01210dc3a8bbb6fc43e9c0428cce1aea7970348d3cfd0f554"
SUPPORT = ("observation", "protocol", "clock", "assessment")
CHECKS = ("pairing", "alignment", "clock-policy")
POINTS = ("start", "stop")


def program(data, evidence):
    """Return a portable level-minus-level program with a difference result."""
    target = data["target"]
    operands = [{"parameter": p} for p in ("stop", "start")]
    scalar = dict(profile=expression.PROFILE, parameters=dict.fromkeys(POINTS, "rational"),
                  definitions={}, result=dict(op="subtract", args=operands))
    types = dict(instant=dict(unit=target, role="level", difference="span"),
                 span=dict(unit=target, role="difference"))
    parameters = {p: dict(type="instant", source=data[p]["unit"]) for p in POINTS}
    return dict(profile=method.PROFILE, system=data["system"], types=types, parameters=parameters,
                program=scalar, output="span", rules={"/result": dict(output="span", evidence=evidence)})


def _request(raw, expected):
    data = parse(raw)
    require(digest(encode(data)) == expected, "", "substituted duration request")
    fields(data, ("profile", "definition", "system", "target", "time", "support", "checks",
                  "endpoint", *POINTS), "")
    if name(data["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown duration profile")
    require(data["definition"] == REFERENCE, "/definition", "different duration revision")
    require(data["endpoint"] in ("end", "right-censor"), "/endpoint", "expected end or censor")
    fields(data["time"], ("axis", "kind", "basis"), "/time")
    for key, value in data["time"].items():
        name(value, "/time/" + key)
    fields(data["support"], SUPPORT, "/support")
    for key in SUPPORT:
        method.check_ref(data["support"][key], "/support/" + key)
    method.consistent_pins(data["support"].values())
    checks = CHECKS if data["endpoint"] == "end" else (*CHECKS, "continued-risk")
    fields(data["checks"], checks, "/checks")
    for key in checks:
        require(data["checks"][key] in ("verified", "violation", "unresolved", "unsupported"),
                "/checks/" + key, "unknown host finding")
    for key in POINTS:
        fields(data[key], ("unit", "value"), "/" + key)
    expression.bind(dict.fromkeys(POINTS, "rational"), {p: data[p]["value"] for p in POINTS})
    return data


def elapsed(reference, raw, expected, system, *, resolve_claim, resolve_support):
    """Require trusted request pin, role findings, evidence and local byte resolvers."""
    data = _request(raw, expected)
    checked = definition.inspect(reference, REFERENCE, owner="software-commons/measurement-index",
                                 namespace="reference", resolve=resolve_claim)
    origin, = (r["claim"] for r in checked["definition"]["evidence"] if r["claim"]["id"] == "timing-origin")
    plan = program(data, origin)
    source = encode(plan)
    identity = digest(source)
    types = method.Method(source, identity, system)
    unit = types.system.units[data["target"]]
    time = data["time"]
    require(unit.dimensions == ((time["axis"], ONE),) and unit.kind == time["kind"]
            and unit.basis == time["basis"], "/time", "outside admitted time coordinate")
    absent = []
    for role in SUPPORT:
        ref = data["support"][role]
        value = resolve_support(ref["id"], ref["revision"])
        if value is None:
            absent.append(role)
        else:
            require(type(value) is bytes and value and digest(value) == ref["sha256"],
                    "/support/" + role, "different support bytes")
    checks = data["checks"]
    report = dict(request=expected, definition=REFERENCE, system=data["system"], target=data["target"],
                  checks=checks, support=data["support"], missing=absent, unresolved=checked["unresolved"],
                  endpoint=data["endpoint"], plan=plan, method=identity, authority="conditional")
    if "unsupported" in checks.values():
        return dict(report, status="unsupported-interpretation")
    if absent or checked["unresolved"]:
        return dict(report, status="insufficient", reason="missing records")
    if "violation" in checks.values():
        return dict(report, status="invalid", reason="method violation")
    if "unresolved" in checks.values():
        return dict(report, status="insufficient", reason="unverified conditions")
    inputs = {key: dict(data[key], type="instant") for key in POINTS}
    result = method.derive(source, identity, system, encode(inputs))
    report["calculation"] = result
    if result["status"] != "known":
        return dict(report, status="insufficient", reason="unavailable coordinate")
    value = result["value"]
    if parse_rational(value) < 0:
        return dict(report, status="invalid", reason="reversed pair")
    if data["endpoint"] == "right-censor":
        return dict(report, status="insufficient", reason="right-censored", lower_bound=value)
    return dict(report, status="conditional", value=value)
