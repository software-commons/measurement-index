"""Conditional identity of resolved measurement targets, separate from observation reuse."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .context import PROFILE as MATCH, match
from .expression import fields, name, require
from .method import check_ref, consistent_pins

PROFILE = "measurement/target/1"
ROLES = ("object", "property", "valueDomain", "conditions", "population",
         "boundary", "inclusion", "exclusion", "estimand")
FORMS = ("quantity", "classification")


def _descriptor(raw, expected, side, pins, meanings):
    doc = parse(raw)
    require(digest(encode(doc)) == expected, "/" + side, "unexpected target digest")
    path = "/" + side
    require(type(doc) is dict and "profile" in doc, path, "missing target profile")
    if name(doc["profile"], path + "/profile") != PROFILE:
        raise UnsupportedOperation(path + "/profile: unknown target profile")
    fields(doc, ("profile", "form", *ROLES), path)
    form = name(doc["form"], path + "/form")
    if form not in FORMS:
        raise UnsupportedOperation(path + "/form: unsupported target form")
    values = {"form": form}
    for role in ROLES:
        value = doc[role]
        if type(value) is dict and "status" in value:
            # The common matcher checks exact gap fields and state vocabulary.
            values[role] = value
            continue
        check_ref(value, path + "/" + role)
        pins.append(value)
        pin = digest(encode(value))
        values[role] = pin
        meanings[role].add((form, role, pin))
    return values


def compare(left, left_pin, right, right_pin, *, understood):
    """Host understands (form, role, canonical reference digest) triples."""
    pins = []
    meanings = {role: set() for role in ROLES}
    a = _descriptor(left, left_pin, "left", pins, meanings)
    b = _descriptor(right, right_pin, "right", pins, meanings)
    consistent_pins(pins)
    require(type(understood) in (set, frozenset), "/understood", "expected host capability set")
    operation = "strict-target-identity"
    use = "same target specification"
    conditions = {role: dict(meaning=PROFILE + "/" + role, relation="same-label",
                             requires=[] if role == "form" else ["form"])
                  for role in ("form", *ROLES)}
    supported = {entry["meaning"] for role, entry in conditions.items()
                 if role == "form" or meanings[role] <= understood}
    rule = encode(dict(profile=MATCH, operation=operation, use=use, conditions=conditions))
    request = encode(dict(operation=operation, use=use, left=a, right=b))
    report = match(rule, digest(rule), request, understood=supported)
    return dict(report, targets={"left": left_pin, "right": right_pin},
                observation_compatibility="not-assessed", computation="not-requested")
