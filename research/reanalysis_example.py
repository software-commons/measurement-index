"""Reconstruct two analyses of one immutable pair of synthetic readings."""

from fractions import Fraction

from commons_engine import digest, encode
from measurement.reanalysis import PROFILE, ROLES
from .composite_example import evaluate, method
from .limits_example import pin, q


def at(day):
    return f"2025-03-{day:02d}T12:00:00Z"


def source(key, value, when):
    return dict(id=key, revision=1, sha256=digest(encode(dict(id=key, value=value, collected=when))))


def example(revised=False):
    weight = Fraction(3, 4) if revised else Fraction(1, 2)
    system, formula = method(weight)
    rev = 2 if revised else 1
    refs = {k: pin(f"review-{k}-{rev}") for k in ROLES}
    refs["method"] = dict(id="normalized", revision=rev, sha256=digest(encode(formula)))
    inputs = {}
    for axis, reading in (("x", 8), ("y", 2)):
        for suffix, n in (("value", reading), ("low", 0), ("high", 10)):
            key = axis + "-" + suffix
            stamp = at(2) if suffix == "value" else None
            value = dict(unit=axis, type=axis, value=q(n))
            inputs[key] = dict(source=source(key, value, stamp), value=value,
                               role="observation" if stamp else "parameter", collected=stamp)
    record = dict(profile=PROFILE, id="calculation", revision=rev,
                  calculation=digest(encode(evaluate(8, 2, weight))),
                  purpose="exploratory" if revised else "planned-summary",
                  activity="recalculation" if revised else "initial", refs=refs, inputs=inputs,
                  times=dict(registered=at(5 if revised else 1), selected=at(5 if revised else 1),
                             access=at(3), cutoff=at(2), computed=at(6 if revised else 4)))
    return record, formula, system


def bundle(parts):
    record, formula, system = map(encode, parts)
    return record, digest(record), formula, system
