"""Conditional elapsed support from an ideal, common, uniform floor grid."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, require
from .method import check_ref, consistent_pins

PROFILE = "measurement/elapsed-grid/1"
PINS = ("clock", "unit", "window", "protocol", "receipt", "alignment")


def support(raw, expected_digest):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected grid digest")
    require(type(doc) is dict and "profile" in doc, "", "missing grid profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown grid profile")
    fields(doc, ("profile", "stage", "step", "ticks", *PINS), "")
    for key in PINS:
        check_ref(doc[key], "/" + key)
    consistent_pins([doc[key] for key in PINS])
    stage = name(doc["stage"], "/stage")
    if stage not in ("floor-endpoints", "floor-duration"):
        raise UnsupportedOperation("/stage: unknown rounding rule")
    step, ticks = (parse_rational(doc[k]) for k in ("step", "ticks"))
    require(step > 0, "/step", "expected positive grid step")
    require(ticks >= 0 and ticks.denominator == 1, "/ticks", "expected nonnegative integer")
    math = Arithmetic()
    indicated = math.apply("multiply", ticks, step)
    inclusive = stage == "floor-duration" or not ticks
    low = indicated if inclusive else math.apply("subtract", indicated, step)
    high = math.apply("add", indicated, step)
    return dict(request=pin, authority="conditional", evidence_status="unverified",
                support=dict(kind="interval", lower=dict(value=render(low), included=inclusive),
                             upper=dict(value=render(high), included=False)))
