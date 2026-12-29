"""Conditional order relative to a reference and a separately supplied region."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic
from .expression import fields, name, require
from .intervals import interval, relation
from .method import check_ref, consistent_pins

PROFILE = "measurement/orientation/1"
SCOPE = ("measure", "unit", "interpretation", "region", "use")
# Sign of the interpreted difference from the anchor on either side.
SIGNS = {"increasing": (-1, 1), "decreasing": (1, -1),
         "peak": (-1, -1), "trough": (1, 1)}


def describe(raw, expected_digest, *, understood):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected orientation digest")
    require(type(doc) is dict and "profile" in doc, "", "missing orientation profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unsupported orientation profile")
    fields(doc, ("profile", "scope", "shape", "anchor", "band", "support"), "")
    scope = doc["scope"]
    fields(scope, SCOPE, "/scope")
    for key in SCOPE:
        check_ref(scope[key], "/scope/" + key)
    consistent_pins(scope.values())
    shape = name(doc["shape"], "/shape")
    calc = Arithmetic()
    anchor = interval(doc["anchor"], "/anchor", calc)
    require(doc["anchor"]["kind"] == "exact", "/anchor", "expected exact anchor")
    band = interval(doc["band"], "/band", calc)
    support = interval(doc["support"], "/support", calc)
    require(type(understood) in (set, frozenset), "/understood", "expected host bindings")
    report = dict(request=pin, authority="conditional", preference="not-assessed")
    if shape not in SIGNS or pin not in understood:
        return dict(report, outcome="unsupported-interpretation")
    possible = []
    for op, label, sign in zip(("lt", "eq", "gt"), ("below", "at", "above"),
                               (SIGNS[shape][0], 0, SIGNS[shape][1]), strict=True):
        if relation(op, support, anchor, calc) is not False:
            possible.append(dict(position=label, sign=sign))
    inside = relation("in-range", support, band, calc)
    signs = {item["sign"] for item in possible}
    result = "determinate" if len(signs) == 1 and inside is not None else "partial"
    return dict(report, outcome=result, possible=possible, inside=inside, steps=calc.used,
                sign=next(iter(signs)) if len(signs) == 1 else None)
