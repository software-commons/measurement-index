from fractions import Fraction as Q
from random import Random
import unittest

from commons_engine import DataError, UnsupportedOperation, encode
from measurement.exact import render
from measurement.units import PROFILE, UnitSystem, product


def q(n, d=1):
    return render(Q(n, d))


def item(kind="temperature", basis="thermodynamic", origin="absolute", axes=None):
    return {"kind": kind, "basis": basis, "origin": origin,
            "dimension": {"Θ": q(1)} if axes is None else axes}


def edge(x, y, factor=q(1), offset=q(0)):
    return {"from": x, "to": y, "factor": factor, "offset": offset}


def graph(units, *edges):
    return UnitSystem(encode({"profile": PROFILE, "units": units, "edges": list(edges)}))


class Units(unittest.TestCase):
    def test_generated_coordinate_systems(self):
        rng = Random(2895)
        for _ in range(35):
            # Each coordinate is a direct function of an external scalar t.
            coordinates = {str(i): (Q(rng.randint(1, 14), rng.randint(1, 8)),
                                    Q(rng.randint(-9, 9), 7)) for i in range(9)}
            units = {k: item("distance", "synthetic", "shifted", {"L": q(1)})
                     for k in coordinates}
            edges = []
            for i in range(9):
                for j in ((i+1) % 9, (i+3) % 9):
                    a, b = coordinates[str(i)]
                    c, d = coordinates[str(j)]
                    edges.append(edge(str(i), str(j), render(c/a), render(d - c*b/a)))
            rng.shuffle(edges)
            system = graph(units, *edges)
            for x, (a, b) in coordinates.items():
                for y, (c, d) in coordinates.items():
                    t = Q(rng.randint(-84, 84), 11)
                    for role, source, expected in [("level", a*t+b, c*t+d),
                                                   ("difference", a*t, c*t)]:
                        result = system.convert(render(source), x, y, role)
                        self.assertEqual(result["value"], render(expected))
            bad = rng.choice(edges)
            a, b = coordinates[bad["from"]]
            c, d = coordinates[bad["to"]]
            bad["offset"] = render(d - c*b/a + Q(1, 999999937))
            with self.assertRaisesRegex(DataError, "inconsistent conversion cycle"):
                graph(units, *edges)

    def setUp(self):
        self.units = {"kelvin": item(), "celsius": item(origin="shifted"),
                      "half": item(origin="shifted")}
        self.first = edge("kelvin", "celsius", offset=q(-27315, 100))
        self.second = edge("celsius", "half", q(2), q(10))

    def test_translation_derivations(self):
        from measurement.exact import Arithmetic, Undefined, parse_rational
        system = graph(self.units, self.first)

        def translated(n, role="level"):
            return parse_rational(system.convert(render(n), "kelvin", "celsius", role)["value"])

        for x, y, delta, midpoint, ratio in (
            (300, 280, 20, Q(337, 20), Q(537, 137)),
            (280, 300, -20, Q(337, 20), Q(137, 537)),
            (300, 300, 0, Q(537, 20), Q(1)),
            (300, Q(5463, 20), Q(537, 20), Q(537, 40), None),
        ):
            a, b = translated(Q(x)), translated(Q(y))
            apply = Arithmetic().apply
            self.assertEqual(apply("subtract", a, b), delta)
            self.assertEqual(translated(Q(x-y), "difference"), delta)
            self.assertEqual(apply("divide", apply("add", a, b), Q(2)), midpoint)
            self.assertEqual(translated(Q(x+y, 2)), midpoint)
            if ratio is None:
                with self.assertRaises(Undefined):
                    apply("divide", a, b)
            else:
                self.assertEqual(apply("divide", a, b), ratio)
                self.assertEqual(ratio == Q(x, y), x == y)

    def test_level_and_interval(self):
        system = graph(self.units, self.first, self.second)
        for role, expected in (("level", q(0)), ("difference", q(27315, 100))):
            report = system.convert(q(27315, 100), "kelvin", "celsius", role)
            self.assertEqual(report["value"], expected)
        result = system.convert(q(27415, 100), "kelvin", "half", "level")
        self.assertEqual(result["value"], q(12))
        self.assertEqual(result["source_path"], [])
        self.assertEqual(result["target_path"], [0, 1])
        self.assertEqual(system.convert(q(12), "half", "kelvin", "level")["value"], q(27415, 100))
        self.assertEqual(system.convert(q(12), "half", "kelvin", "difference")["value"], q(6))
        self.assertEqual(system.convert(q(-1), "half", "half", "level")["value"], q(-1))

    def test_cycles_and_reference_zero(self):
        direct = edge("kelvin", "half", q(2), q(-5363, 10))
        for edges in [(direct, self.first, self.second), (self.first, self.second, direct)]:
            system = graph(self.units, *edges)
            self.assertEqual(system.convert(q(12), "half", "kelvin", "level")["value"], q(27415, 100))
        for field in ("factor", "offset"):
            with self.assertRaises(DataError):
                graph(self.units, self.first, self.second, {**direct, field: q(3)})
        with self.assertRaisesRegex(DataError, "absolute zero"):
            graph({**self.units, "half": item()}, self.first, self.second)
        for invalid in (q(0), q(-1)):
            with self.assertRaisesRegex(DataError, "positive"):
                graph(self.units, {**self.first, "factor": invalid})

    def test_quantity_kind_and_basis(self):
        axes = {"M": q(1), "L": q(2), "T": q(-2)}
        energy = item("energy", "physical", axes=axes)
        torque = item("torque", "physical", axes=axes)
        cases = [(energy, torque), (item("ratio", "x", axes={}), item("count", "x", axes={})),
                 (item(), item(basis="other"))]
        for left, right in cases:
            units = {"a": left, "b": right}
            result = graph(units).convert(q(3), "a", "b", "level")
            self.assertEqual(result["status"], "incompatible")
            self.assertNotIn("value", result)
            with self.assertRaisesRegex(DataError, "incompatible"):
                graph(units, edge("a", "b"))
        with self.assertRaisesRegex(DataError, "multiple dimensions"):
            graph({"a": energy, "b": item("energy", "physical", axes={})})
        result = graph(self.units).convert(q(1), "kelvin", "celsius", "level")
        self.assertEqual(result["status"], "insufficient-evidence")
        self.assertNotIn("value", result)

    def test_exponents(self):
        speed = product({"L": q(1)}, {"T": q(1)}, divide=True)
        self.assertEqual(speed, {"L": q(1), "T": q(-1)})
        self.assertEqual(product(speed, speed, divide=True), {})
        self.assertEqual(product({"L": q(1, 2)}, {"L": q(1, 2)}), {"L": q(1)})
        with self.assertRaises(DataError):
            product({"L": q(0)}, {})
        axes = {str(i): q(1) for i in range(64)}
        self.assertEqual(product(axes, {}), axes)
        with self.assertRaisesRegex(UnsupportedOperation, "dimension-axes"):
            product(axes, {"extra": q(1)})

    def test_closed_roles(self):
        system = graph(self.units, self.first)
        for key, role in (("no-unit", "level"), ("kelvin", "log")):
            with self.assertRaises(DataError):
                system.convert(q(1), key, "celsius", role)
        with self.assertRaises(UnsupportedOperation):
            graph({"u": item(origin="log")})
        with self.assertRaises(TypeError):
            system.transforms["kelvin"] = (Q(0), Q(0))

    def test_prefix_exponent(self):
        length = item("length", "physical", axes={"L": q(1)})
        system = graph({"cm": length, "m": length}, edge("cm", "m", q(1, 100)))
        for n, expected in ((3, q(1, 1000000)), (-1, q(100)), (0, q(1))):
            result = system.power_factor("cm", "m", q(n))
            self.assertEqual(result["factor"], expected)
            self.assertEqual(result["dimension"], {"L": q(n)} if n else {})
        with self.assertRaisesRegex(DataError, "shifted level"):
            graph(self.units, self.first).power_factor("celsius", "kelvin", q(2))
        with self.assertRaisesRegex(DataError, "integer exponent"):
            system.power_factor("cm", "m", q(1, 2))
