"""Exact dimension products and affine unit graphs over resolved local identities."""

from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, pointer, require

PROFILE = "measurement/affine-units/1"
ZERO, ONE = Fraction(0), Fraction(1)
IDENTITY = (ONE, ZERO)


def dimension(raw, path="/dimension"):
    require(type(raw) is dict, path, "expected dimension map")
    if len(raw) > 64:
        raise UnsupportedOperation(f"{path}: dimension-axes")
    result = []
    for axis in sorted(raw):
        name(axis, path)
        exponent = parse_rational(raw[axis])
        require(exponent != 0, pointer(path, axis), "omit zero exponents")
        result.append((axis, exponent))
    return tuple(result)


def product(left, right, *, divide=False, arithmetic=None):
    """Compose dimensions only. This does not assign a quantity kind."""
    calc = arithmetic or Arithmetic()
    a, b = dict(dimension(left)), dict(dimension(right))
    result = {}
    for axis in sorted(set(a) | set(b)):
        exponent = calc.apply("subtract" if divide else "add",
                              a.get(axis, ZERO), b.get(axis, ZERO))
        if exponent:
            result[axis] = render(exponent)
    if len(result) > 64:
        raise UnsupportedOperation("dimension-axes")
    return result


def powered(raw, exponent, *, arithmetic=None):
    """Dimension of an integer power, without inferring admissibility of that power."""
    calc = arithmetic or Arithmetic()
    power = parse_rational(exponent)
    require(power.denominator == 1, "/power", "integer exponent required")
    result = {}
    for axis, original in dimension(raw):
        value = calc.apply("multiply", original, power)
        if value:
            result[axis] = render(value)
    return result


@dataclass(frozen=True)
class Unit:
    kind: str
    basis: str
    dimensions: tuple
    origin: str

    def compatible(self, other):
        return (self.kind, self.basis, self.dimensions) == (other.kind, other.basis, other.dimensions)


def unit(item, path):
    fields(item, ("kind", "basis", "dimension", "origin"), path)
    origin = name(item["origin"], path + "/origin")
    if origin not in ("absolute", "shifted"):
        raise UnsupportedOperation(f"{path}: unsupported origin")
    return Unit(name(item["kind"], path + "/kind"), name(item["basis"], path + "/basis"),
                dimension(item["dimension"], path + "/dimension"), origin)


def inverse(transform, calc):
    a, b = transform
    return calc.apply("divide", ONE, a), calc.apply("divide", -b, a)


def compose(first, second, calc):
    a, b = first
    c, d = second
    return (calc.apply("multiply", c, a),
            calc.apply("add", calc.apply("multiply", c, b), d))


class UnitSystem:
    """Validate a complete local table before exposing any conversion."""

    def __init__(self, raw, *, arithmetic=None):
        data = parse(raw)
        require(type(data) is dict and "profile" in data, "", "missing unit profile")
        if name(data["profile"], "/profile") != PROFILE:
            raise UnsupportedOperation("/profile: unknown unit profile")
        fields(data, ("profile", "units", "edges"), "")
        units, edges = data["units"], data["edges"]
        require(type(units) is dict and units, "/units", "nonempty unit table required")
        require(type(edges) is list, "/edges", "expected ordered list")
        if len(units) > 4096 or len(edges) > 65536:
            raise UnsupportedOperation("unit-graph-size")
        self.pin = digest(encode(data))
        self.units = {name(k, "/units"): unit(units[k], pointer("/units", k)) for k in sorted(units)}
        dimensions = {}
        for key, value in self.units.items():
            require(dimensions.setdefault(value.kind, value.dimensions) == value.dimensions,
                    pointer("/units", key), "one kind cannot have multiple dimensions")
        graph = {k: [] for k in self.units}
        calc = arithmetic or Arithmetic()
        for i, edge in enumerate(edges):
            path = pointer("/edges", i)
            fields(edge, ("from", "to", "factor", "offset"), path)
            x, y = name(edge["from"], path), name(edge["to"], path)
            require(x in graph and y in graph, path, "unknown unit")
            require(self.units[x].compatible(self.units[y]), path, "incompatible units")
            a = parse_rational(edge["factor"])
            b = parse_rational(edge["offset"])
            require(a > ZERO, path, "positive conversion factor required")
            graph[x].append((y, (a, b), i))
            graph[y].append((x, inverse((a, b), calc), i))
        self.roots = {}
        self.transforms = {}
        self.parents = {}
        # Prefer an absolute root so a path between two true zeros cannot hide a translation.
        for root in sorted(graph, key=lambda k: (self.units[k].origin != "absolute", k)):
            if root in self.roots:
                continue
            self.roots[root] = root
            self.transforms[root] = IDENTITY
            queue = deque([root])
            while queue:
                here = queue.popleft()
                for there, edge, i in graph[here]:
                    candidate = compose(self.transforms[here], edge, calc)
                    if self.units[there].origin == "absolute":
                        require(candidate[1] == ZERO, pointer("/edges", i), "absolute zero displaced")
                    if there in self.roots:
                        require(candidate == self.transforms[there], pointer("/edges", i),
                                "inconsistent conversion cycle")
                    else:
                        self.roots[there] = root
                        self.transforms[there] = candidate
                        self.parents[there] = (here, i)
                        queue.append(there)
        self.units = MappingProxyType(self.units)
        self.transforms = MappingProxyType(self.transforms)
        self.parents = MappingProxyType(self.parents)
        self.roots = MappingProxyType(self.roots)
        self.validation_steps = calc.used

    def path(self, key):
        order = []
        while key in self.parents:
            key, i = self.parents[key]
            order.append(i)
        return list(reversed(order))

    def power_factor(self, source, target, exponent, *, arithmetic=None):
        """Factor for two powers of linear units. May not be used for shifted levels."""
        calc = arithmetic or Arithmetic()
        power = parse_rational(exponent)
        require(power.denominator == 1, "/power", "integer exponent required")
        for key in (source, target):
            require(name(key, "/unit") in self.units, "/unit", "unknown unit")
            require(self.units[key].origin == "absolute", "/unit", "shifted level in product")
        report = self.convert(render(ONE), source, target, "level", arithmetic=calc)
        report["exponent"] = render(power)
        del report["input"]
        if report["status"] == "known":
            factor = parse_rational(report.pop("value"))
            report["base_factor"] = report.pop("factor")
            report["factor"] = render(calc.apply("power", factor, power))
            report["dimension"] = powered(
                {k: render(v) for k, v in self.units[source].dimensions}, exponent, arithmetic=calc)
        return report

    def convert(self, value, source, target, role, *, arithmetic=None):
        calc = arithmetic or Arithmetic()
        x = parse_rational(value)
        for key in (source, target):
            require(name(key, "/unit") in self.units, "/unit", "unknown unit")
        require(role in ("level", "difference"), "/role", "expected level or difference")
        left, right = self.units[source], self.units[target]
        report = {"system": self.pin, "from": source, "to": target, "role": role,
                  "input": render(x), "authority": "conditional"}
        if not left.compatible(right):
            return dict(report, status="incompatible", reason="kind-dimension-or-basis")
        if self.roots[source] != self.roots[target]:
            return dict(report, status="insufficient-evidence", reason="no-conversion-path")
        if source == target:
            factor, offset = IDENTITY
        else:
            factor, offset = compose(inverse(self.transforms[source], calc),
                                     self.transforms[target], calc)
        if role == "difference":
            offset = ZERO
        result = calc.apply("add", calc.apply("multiply", factor, x), offset)
        return dict(report, status="known", value=render(result), factor=render(factor),
                    offset=render(offset), root=self.roots[source],
                    source_path=self.path(source), target_path=self.path(target))
