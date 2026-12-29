"""Synthetic two-axis method. Only the example defines the weights and reference bands."""

from fractions import Fraction

from commons_engine import digest, encode

from measurement.exact import render
from measurement.expression import PROFILE as SCALAR
from measurement.method import PROFILE, derive
from measurement.units import PROFILE as UNITS
from .limits_example import pin, q


def method(weight=Fraction(1, 2)):
    if type(weight) is not Fraction or not 0 < weight < 1:
        raise ValueError("this example requires two strictly positive weights")
    units = {"one": dict(kind="score", basis="example", dimension={}, origin="absolute")}
    types = {"score": dict(unit="one", role="amount")}
    arguments, rules, terms = {}, {}, []
    for i, (axis, coefficient) in enumerate((("x", weight), ("y", 1 - weight))):
        units[axis] = dict(kind=axis, basis="example", dimension={axis: q(1)}, origin="absolute")
        types[axis] = dict(unit=axis, role="level", difference=axis + "-delta")
        types[axis + "-delta"] = dict(unit=axis, role="difference")
        value, low, high = [axis + "-" + label for label in ("value", "low", "high")]
        for k in (value, low, high):
            arguments[k] = dict(type=axis, source=axis)
        root = f"/result/args/{i}"
        ratio = root + "/args/1"
        rules[root] = dict(output="score", factor=q(1), evidence=pin(f"{axis}-weight-{coefficient}"))
        rules[ratio] = dict(output="score", factor=q(1), evidence=pin(axis + "-normalization"))
        parts = []
        for j, k in enumerate((value, high)):
            rules[ratio + f"/args/{j}"] = dict(output=axis + "-delta", evidence=pin(axis + "-diff"))
            parts.append(dict(op="subtract", args=[dict(parameter=k), dict(parameter=low)]))
        terms.append(dict(op="multiply", args=[dict(type="rational", literal=render(coefficient)),
                                               dict(op="divide", args=parts)]))
    rules["/result"] = dict(output="score", evidence=pin("compensation"))
    system = dict(profile=UNITS, units=units, edges=[])
    program = dict(profile=SCALAR, parameters=dict.fromkeys(arguments, "rational"),
                   definitions={}, result=dict(op="add", args=terms))
    definition = dict(profile=PROFILE, system=digest(encode(system)), program=program,
                      parameters=arguments, types=types, rules=rules, output="score")
    return system, definition


def evaluate(x, y, weight=Fraction(1, 2), *, x_high=10):
    if any(type(n) is not int for n in (x, y, x_high)) or x_high < 0:
        raise ValueError("expected integer coordinates and ordered reference limits")
    system, definition = method(weight)
    data = {}
    for k, value in (("x", x), ("y", y)):
        for key, n in (("value", value), ("low", 0), ("high", x_high if k == "x" else 10)):
            data[k + "-" + key] = dict(type=k, unit=k, value=q(n))
    raw = encode(definition)
    return derive(raw, digest(raw), encode(system), encode(data))
