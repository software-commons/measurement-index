"""Synthetic alternatives and two weighting assumptions. No selection authority."""

from fractions import Fraction

from commons_engine import digest, encode
from measurement.composite import PROFILE, ROLES
from measurement.exact import render
from measurement.units import PROFILE as UNITS
from .limits_example import pin, q

SYSTEM = encode(dict(profile=UNITS, edges=[], units={
    "point": dict(kind="score", basis="example", dimension={}, origin="absolute")}))


def form(a, b):
    return {"total": {axis: dict(units=["point", "point"], value=render(Fraction(weight)))
                      for axis, weight in (("x", a), ("y", b))}}


def panel(owner, x, y):
    return dict(vector={axis: dict(unit="point", value=q(value))
                        for axis, value in (("x", x), ("y", y))},
                sources={axis: [pin(owner + "-" + axis)] for axis in ("x", "y")})


def example():
    return dict(profile=PROFILE, system=digest(SYSTEM), axes=dict(x="point", y="point"),
                outputs=dict(total="point"), evidence={k: pin(k) for k in ROLES},
                left=panel("a", 8, 2), right=panel("b", 2, 8),
                primary=form("3/4", "1/4"), alternative=form("1/4", "3/4"))
