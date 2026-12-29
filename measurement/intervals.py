"""Exact rational sets for incomplete scalar observations."""

from dataclasses import dataclass
from fractions import Fraction

from commons_engine import UnsupportedOperation

from .exact import Arithmetic, parse_rational
from .expression import fields, name, require

OPERATIONS = ("eq", "lt", "le", "gt", "ge", "in-range")


@dataclass(frozen=True)
class Endpoint:
    value: Fraction
    included: bool


@dataclass(frozen=True)
class Interval:
    lower: Endpoint | None
    upper: Endpoint | None


def endpoint(obj, path):
    fields(obj, ("value", "included"), path)
    require(type(obj["included"]) is bool, path, "boolean inclusion required")
    return Endpoint(parse_rational(obj["value"]), obj["included"])


def interval(obj, path, math):
    """No infinity sentinel. Missing sides are structural, never unknown data."""
    require(type(obj) is dict and "kind" in obj, path, "missing support kind")
    kind = name(obj["kind"], path + "/kind")
    if kind == "exact":
        fields(obj, ("kind", "value"), path)
        point = Endpoint(parse_rational(obj["value"]), True)
        return Interval(point, point)
    keys = {"lower": ("lower",), "upper": ("upper",), "interval": ("lower", "upper")}
    if kind not in keys:
        raise UnsupportedOperation(path + ": unsupported set")
    fields(obj, ("kind", *keys[kind]), path)
    lo = endpoint(obj["lower"], path + "/lower") if "lower" in obj else None
    hi = endpoint(obj["upper"], path + "/upper") if "upper" in obj else None
    if lo and hi:
        require(math.apply("compare", lo.value, hi.value) < 0, path,
                "ordered, distinct endpoints required, use exact for a singleton")
    return Interval(lo, hi)


def _before(left, right, weak, math):
    if left.upper is None or right.lower is None:
        return False
    a, b = left.upper, right.lower
    order = math.apply("compare", a.value, b.value)
    return order < 0 or (order == 0 and (weak or not (a.included and b.included)))


def _inside(inner, outer, orientation, math):
    if outer is None:
        return True
    if inner is None:
        return False
    order = orientation * math.apply("compare", inner.value, outer.value)
    return order > 0 or (order == 0 and (outer.included or not inner.included))


def relation(op, left, right, math=None):
    """All pairs true, all pairs false, or mixed. Membership uses a fixed set."""
    if math is None:
        math = Arithmetic()
    if op in ("gt", "ge"):
        left, right = right, left
        op = "lt" if op == "gt" else "le"
    if op in ("lt", "le"):
        if _before(left, right, op == "le", math):
            return True
        if _before(right, left, op == "lt", math):
            return False
        return None
    if op not in ("eq", "in-range"):
        raise UnsupportedOperation("unknown relation")
    if _before(left, right, False, math) or _before(right, left, False, math):
        return False
    if op == "eq":
        if left.lower == left.upper == right.lower == right.upper:
            return True
    elif (_inside(left.lower, right.lower, 1, math)
          and _inside(left.upper, right.upper, -1, math)):
        return True
    return None
