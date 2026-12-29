"""One observation and one declared reference on a common scalar basis."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic
from .expression import fields, name, require
from .intervals import OPERATIONS, interval, relation
from .method import check_ref, consistent_pins

PROFILE = "measurement/observation-limits/1"
PINS = ("observation", "event", "origin", "clock", "unit", "quantity", "population",
        "protocol", "mechanism", "assumptions", "treatment", "eligibility_rule", "timeline")
PREMISES = ("authority", "observation-scope", "endpoint-support", "applicability",
            "compatibility", "analysis-rule")
AXES = {
    "occurrence": ("not-attempted", "blocked", "started", "aborted", "interrupted", "completed"),
    "outcome": ("pending", "failed", "succeeded", "unknown", "inapplicable"),
    "acceptance": ("accepted", "rejected", "pending", "inapplicable", "unknown"),
    "validity": ("valid", "invalid", "unresolved"),
    "eligibility": ("eligible", "excluded", "inapplicable", "unresolved"),
    "coverage": ("complete", "partial", "truncated", "unknown"),
    "availability": ("observed", "bounded", "unknown", "unavailable", "unobserved", "ambiguous", "conflicting", "inapplicable", "undefined", "absent", "untested", "disproven"),
    "limit": ("exact", "partial", "left-censored", "right-censored", "interval-censored", "missing"),
}
SHAPES = {"right-censored": ("lower",), "left-censored": ("upper",),
          "interval-censored": ("interval",), "partial": ("lower", "upper", "interval"),
          "exact": ("exact",)}


def binding(request, premise):
    return digest(encode(dict(request=request, premise=premise)))


def _observation(doc, math):
    axes = doc["axes"]
    fields(axes, AXES, "/axes")
    for k, values in AXES.items():
        require(name(axes[k], "/axes/" + k) in values, "/axes/" + k, "unknown state")
    if axes["occurrence"] in ("not-attempted", "blocked"):
        require(axes["outcome"] in ("unknown", "inapplicable"), "/axes/outcome",
                "no attempt outcome without an attempt")
    limit = axes["limit"]
    available = axes["availability"]
    if limit == "missing":
        require(available not in ("observed", "bounded"), "/axes", "missing support")
        require("support" not in doc and "receipt" not in doc, "/support",
                "missing value cannot carry numeric evidence")
        return None
    require(available == ("observed" if limit == "exact" else "bounded"),
            "/axes", "limit and availability disagree")
    require("support" in doc and "receipt" in doc, "/support", "support and receipt required")
    check_ref(doc["receipt"], "/receipt")
    value = interval(doc["support"], "/support", math)
    require(doc["support"]["kind"] in SHAPES[limit], "/support", "wrong censoring direction")
    return value


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected request digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown limits profile")
    optional = [k for k in ("receipt", "support") if k in doc]
    fields(doc, ("profile", "scope", "axes", "reason", "operation", "reference", *optional), "")
    name(doc["reason"], "/reason")
    fields(doc["scope"], PINS, "/scope")
    for key in PINS:
        check_ref(doc["scope"][key], "/scope/" + key)
    op = name(doc["operation"], "/operation")
    if op not in OPERATIONS:
        raise UnsupportedOperation("/operation: unknown relation")
    math = Arithmetic()
    target = interval(doc["reference"], "/reference", math)
    value = _observation(doc, math)
    refs = list(doc["scope"].values())
    if value is not None:
        refs.append(doc["receipt"])
    consistent_pins(refs)
    require(type(decisions) is dict, "", "expected host decisions")
    review = {}
    for key in PREMISES:
        status = decisions.get(binding(pin, key), "unresolved")
        require(status in ("supported", "excluded", "unresolved", "conflicting",
                           "unsupported"), key, "invalid review")
        review[key] = status
    axes = doc["axes"]
    result = dict(request=pin, axes=axes, reason=doc["reason"], review=review)
    states = set(review.values())
    if ("excluded" in states or axes["validity"] == "invalid"
            or axes["eligibility"] in ("excluded", "inapplicable")
            or axes["availability"] in ("inapplicable", "undefined")):
        return dict(result, outcome="invalid-comparison")
    if "unsupported" in states:
        return dict(result, outcome="unsupported-interpretation")
    if (value is None or states != {"supported"} or axes["validity"] != "valid"
            or axes["eligibility"] != "eligible"):
        return dict(result, outcome="insufficient-evidence")
    answer = relation(op, value, target, math)
    if answer is None:
        return dict(result, outcome="insufficient-evidence", ambiguity="mixed-truth")
    return dict(result, outcome="valid-comparison", value=answer)
