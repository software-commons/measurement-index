"""Conditional execution of six scoped finite references. No admission or publication."""

from fractions import Fraction

from commons_engine import UnsupportedOperation, digest, encode, parse

from . import definition, exposure, judgment, population, sample
from .exact import render
from .expression import fields, name, require
from .method import check_ref, consistent_pins

PROFILE = "measurement/finite-reference/1"
# Exact shared methods only. Other owners can use the underlying profiles independently.
DEFINITIONS = {
    "eligible-count": "3c8eb5f151075e7a6c21dea6baff1243ac4e88eb1cb39d22ba95a8e6f62c2b75",
    "proportion": "f78578d25aa3ddff0bc8b64ebd30957e0c13c598a3c94f9df5df567c94764f82",
    "exposure-rate": "21fc2dcf9ab9e27e46442ca505b65ef93ba2b2baec25c294dd00d31e9a1afe7d",
    "sample-mean": "b685fa72e5dfa41a3e1cfc1dae941970543bf4d9c6d0a97918663964b2d715aa",
    "empirical-quantile": "8320160289fea4a3ec1e1595eb88c07cdee7c195878d1356121f72f131990425",
    "ordered-judgment": "7a223a8bcc3f2c0275d33c365bfbffd94db45c29693d1238eee4b457ed88957e",
}
CHECKS = {
    "eligible-count": ("grain", "identity", "eligibility"),
    "proportion": ("grain", "identity", "eligibility", "ascertainment"),
    "exposure-rate": ("identity", "enrollment", "clock", "risk", "unit"),
    "sample-mean": ("identity", "quantity", "unit", "equal-weighting"),
    "empirical-quantile": ("identity", "quantity", "unit", "ordering"),
    "ordered-judgment": ("identity", "validated-use", "training", "administration"),
}


def pin(value):
    return digest(encode(value))


def _membership(key, data):
    fields(data, ("population", "select"), "/input")
    doc = data["population"]
    selector = name(data["select"], "/input/select")
    frame = population.account(encode(doc), pin(doc))
    if key == "proportion":
        require(selector in frame["proportions"], "/input/select", "unknown proportion")
        answer = frame["proportions"][selector]
        return dict(answer, population=frame["population"], closure=frame["closure"],
                    sets={k: frame["sets"][k] for k in (answer["numerator"], answer["denominator"])}), []
    require(selector in frame["sets"], "/input/select", "unknown population")
    members = frame["sets"][selector]
    count = len(members["included"])
    closed = frame["closure"]["closed"]
    report = dict(population=frame["population"], closure=frame["closure"], selection=selector,
                  members=members, listed=count, pending=len(members["pending"]))
    if not closed or members["pending"]:
        return dict(report, status="insufficient"), []
    return dict(report, status="conditional", value=render(Fraction(count))), []


def _panel(data):
    fields(data, ("row", "manual", "use"), "/input")
    row = data["row"]
    require(type(row) is dict and "rubric" in row, "/input/row", "missing rubric")
    rubric, order = judgment._rubric(encode(data["manual"]), row["rubric"])
    require(rubric["scale"] == "ordinal", "/manual/scale", "expected ordered rubric")
    result = judgment._ratings(row, rubric, "/input/row")
    raters = list(row["panel"].values())
    refs = [rubric[k] for k in ("manual", "instructions", "training", "monitoring",
                               "construct", "population", "validity", "administration", "scoring")]
    refs.extend(row[k] for k in ("observation", "population", "administration"))
    refs.extend(raters)
    if name(data["use"], "/input/use") != rubric["use"]:
        result["mismatches"].append("use")
    result["positions"] = {k: order[v] for k, v in result["ratings"].items()}
    category = result.pop("category", None)
    if result["mismatches"]:
        return dict(result, status="insufficient", reason="outside validated scope"), refs
    if result["conflict"]:
        return dict(result, status="conflict"), refs
    if result["gaps"]:
        return dict(result, status="insufficient"), refs
    return dict(result, status="conditional", value=category), refs


def _calculate(key, data):
    if key in ("eligible-count", "proportion"):
        return _membership(key, data)
    if key == "ordered-judgment":
        return _panel(data)
    if key == "exposure-rate":
        report = exposure.rate(encode(data), pin(data))
        return report, list(data["basis"].values())
    fields(data, ("request", "system"), "/input")
    doc = data["request"]
    op = "mean" if key == "sample-mean" else "quantile"
    require(type(doc) is dict and doc.get("op") == op and doc.get("grain") == "individual",
            "/input/request", "wrong reference statistic or grain")
    require(doc.get("scale") in ("interval", "ratio"), "/scale", "numeric coordinate required")
    if op == "quantile":
        require(doc.get("estimator") == "inverse-empirical", "/estimator", "different estimator")
    return sample.summarize(encode(doc), pin(doc), encode(data["system"])), [doc["frame"], doc["method"]]


def evaluate(reference, raw, expected, *, resolve_claim, resolve_support):
    """The trusted host establishes correspondence, rights and scientific applicability."""
    data = parse(raw)
    require(pin(data) == expected, "", "different finite request")
    fields(data, ("profile", "reference", "definition", "input", "assessment", "checks"), "")
    key = name(data["reference"], "/reference")
    if name(data["profile"], "/profile") != PROFILE or key not in DEFINITIONS:
        raise UnsupportedOperation("unknown finite reference profile or method")
    require(data["definition"] == DEFINITIONS[key], "/definition", "different reference edition")
    reviewed = definition.inspect(reference, DEFINITIONS[key], owner="software-commons/measurement-index",
                                  namespace="reference", resolve=resolve_claim)
    require(reviewed["definition"]["id"] == key, "/reference", "different reference")
    checks = data["checks"]
    fields(checks, CHECKS[key], "/checks")
    for state in checks.values():
        require(state in ("verified", "unresolved", "violation", "unsupported"),
                "/checks", "unknown host finding")
    check_ref(data["assessment"], "/assessment")
    result, refs = _calculate(key, data["input"])
    refs.append(data["assessment"])
    consistent_pins(refs)
    unique = {(ref["id"], ref["revision"]): ref for ref in refs}
    missing = []
    for identity in sorted(unique):
        ref = unique[identity]
        source = resolve_support(*identity)
        if source is None:
            missing.append(ref)
        else:
            require(type(source) is bytes and source and digest(source) == ref["sha256"],
                    "/support", "different supporting bytes")
    report = dict(request=expected, definition=DEFINITIONS[key], reference=key, checks=checks,
                  assessment=data["assessment"], missing=missing, unresolved=reviewed["unresolved"],
                  authority="conditional")
    if "unsupported" in checks.values():
        return dict(report, status="unsupported-interpretation")
    if missing or reviewed["unresolved"]:
        return dict(report, status="insufficient", reason="missing records")
    if "violation" in checks.values():
        return dict(report, status="invalid", reason="method violation")
    if "unresolved" in checks.values():
        return dict(report, status="insufficient", reason="unverified conditions")
    return dict(report, result=result, status=result["status"])
