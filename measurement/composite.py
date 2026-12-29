"""Compare two exact linear forms on the same pair of coordinate vectors."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from . import linear
from .exact import Arithmetic, parse_rational
from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins
from .proxy import DECISIONS, binding

PROFILE = "measurement/linear-sensitivity/1"
SIDES = ("left", "right")
FORMS = ("primary", "alternative")
ROLES = ("components", "coverage", "alignment", "compensation", "dependence", *FORMS)


def _coverage(doc):
    """Each contribution has one component per side. No version counts twice."""
    refs, overlaps = [], []
    budget = 4096
    for side in SIDES:
        panel = doc[side]
        path = "/" + side
        fields(panel, ("vector", "sources"), path)
        fields(panel["sources"], doc["axes"], path + "/sources")
        owners = {}
        for axis in sorted(doc["axes"]):
            items = panel["sources"][axis]
            at = pointer(path + "/sources", axis)
            require(type(items) is list and items, at, "expected nonempty contribution list")
            budget -= len(items)
            if budget < 0:
                raise UnsupportedOperation("contribution limit")
            for index, item in enumerate(items):
                loc = at + "/" + str(index)
                check_ref(item, loc)
                refs.append(item)
                for token in (("id", item["id"]), ("bytes", item["sha256"])):
                    first = owners.setdefault(token, loc)
                    if first != loc:
                        overlaps.append(dict(first=first, repeated=loc, by=token[0]))
    return refs, overlaps


def compare(raw, expected_digest, system_bytes, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected sensitivity digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unfamiliar sensitivity profile")
    fields(doc, ("profile", "system", "axes", "outputs", "evidence", *SIDES, *FORMS), "")
    require(type(doc["axes"]) is dict and doc["axes"], "/axes", "expected named axes")
    if len(doc["axes"]) > linear.LIMIT:
        raise UnsupportedOperation("axis limit")
    fields(doc["evidence"], ROLES, "/evidence")
    refs, overlaps = _coverage(doc)
    for role in ROLES:
        ref = doc["evidence"][role]
        check_ref(ref, "/evidence/" + role)
        refs.append(ref)
    consistent_pins(refs)
    require(type(decisions) is dict, "", "expected host decisions")
    keys = {k: binding(pin, k, doc["evidence"][k]) for k in ROLES}
    states = {k: decisions.get(v, "unresolved") for k, v in keys.items()}
    require(all(v in DECISIONS for v in states.values()), "", "unknown decision")
    calls, gaps, values = {}, {}, {}
    for form in FORMS:
        for side in SIDES:
            request = encode(dict(profile=linear.PROFILE, op="dot", axes=doc["axes"],
                                  system=doc["system"], outputs=doc["outputs"],
                                  left=doc[form], vector=doc[side]["vector"],
                                  evidence=doc["evidence"][form]))
            label = form + "/" + side
            calls[label] = digest(request)
            result = linear.calculate(request, calls[label], system_bytes)
            if result["gaps"]:
                gaps[label] = result["gaps"]
            else:
                value, = result["result"].values()
                values[label] = value
    report = dict(request=pin, calls=calls, bindings=keys, decisions=states,
                  overlaps=overlaps, gaps=gaps, authority="conditional")
    if "excluded" in states.values() or (overlaps and states["coverage"] == "supported"):
        return dict(report, outcome="invalid-comparison")
    if "unsupported" in states.values():
        return dict(report, outcome="unsupported-interpretation")
    if gaps or set(states.values()) != {"supported"}:
        return dict(report, outcome="insufficient-evidence")
    math = Arithmetic()
    signs = {form: math.apply("compare", *(parse_rational(values[form + "/" + side]["value"])
                                           for side in SIDES)) for form in FORMS}
    return dict(report, outcome="valid-comparison", values=values, signs=signs,
                reversal=signs["primary"] * signs["alternative"] == -1)
