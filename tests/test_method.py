from fractions import Fraction as Q
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.exact import render
from measurement.expression import PROFILE as SCALAR
from measurement.method import derive, PROFILE
from measurement.units import PROFILE as UNITS


def q(n, d=1):
    return render(Q(n, d))


def unit(kind, dimension, origin="absolute"):
    return dict(kind=kind, dimension=dimension, origin=origin, basis="example/v1")


def parameter(key):
    return {"parameter": key}


def op(code, *args):
    return {"op": code, "args": list(args)}


def signature(output, **extra):
    return dict(output=output, evidence=dict(id="test", revision=1, sha256="b"*64), **extra)


def quantity(kind, unit, value):
    return {"type": kind, "unit": unit, "value": value}


class Methods(unittest.TestCase):
    def setUp(self):
        self.system = dict(profile=UNITS, units={
            "K": unit("temperature", {"Θ": q(1)}),
            "C": unit("temperature", {"Θ": q(1)}, "shifted"),
            "m": unit("length", {"L": q(1)}),
            "s": unit("duration", {"T": q(1)}),
            "m/s": unit("speed", {"L": q(1), "T": q(-1)}),
            "one": unit("ratio", {}), "count": unit("event-count", {})},
            edges=[{"from": "K", "to": "C", "factor": q(1), "offset": q(-27315, 100)}])
        self.types = {"temp": dict(unit="C", role="level", difference="delta"),
                      "delta": dict(unit="C", role="difference"),
                      "length": dict(unit="m", role="amount"),
                      "time": dict(unit="s", role="amount"),
                      "speed": dict(unit="m/s", role="amount"),
                      "ratio": dict(unit="one", role="amount"),
                      "count": dict(unit="count", role="amount")}
        self.x, self.y = parameter("x"), parameter("y")

    def method(self, root, inputs, output, rules=None):
        params = {k: dict(type=v["type"], source=v["unit"]) for k, v in inputs.items()}
        program = dict(profile=SCALAR, parameters={k: "rational" for k in inputs},
                       result=root, definitions={})
        return dict(profile=PROFILE, system=digest(encode(self.system)), types=self.types,
                    parameters=params, program=program, output=output,
                    rules={"/result": signature(output)} if rules is None else rules)

    def call(self, obj, inputs):
        raw = encode(obj)
        return derive(raw, digest(raw), encode(self.system), encode(inputs))

    def binary(self, code, x, y, output, **extra):
        inputs = {"x": x, "y": y}
        rules = {"/result": signature(output, **extra)}
        return self.call(self.method(op(code, self.x, self.y), inputs, output, rules), inputs)

    def test_levels_and_differences(self):
        point = quantity("temp", "K", q(29315, 100))
        other = quantity("temp", "C", q(5))
        change = quantity("delta", "K", q(3))
        result = self.binary("subtract", point, other, "delta")
        self.assertEqual(result["value"], q(15))
        self.assertEqual(result["role"], "difference")
        self.assertEqual(result["authority"], "conditional")
        self.assertEqual(result["evidence_status"], "unverified")
        self.assertEqual(result["conversions"][0]["offset"], q(-27315, 100))
        for a, b in [(point, change), (change, point)]:
            self.assertEqual(self.binary("add", a, b, "temp")["value"], q(23))
        self.assertEqual(self.binary("subtract", point, change, "temp")["value"], q(17))
        self.assertTrue(self.binary("gt", point, other, "boolean")["value"])
        self.assertEqual(self.binary("divide", change, change, "ratio", factor=q(1))["value"], q(1))
        with self.assertRaisesRegex(DataError, "coordinate level"):
            self.binary("divide", point, other, "ratio", factor=q(1))
        for a, b, code, output in [(point, other, "add", "temp"), (change, point, "subtract", "delta"),
                                   (point, other, "subtract", "temp"), (point, change, "eq", "boolean")]:
            with self.assertRaises(DataError):
                self.binary(code, a, b, output)

    def test_rate_and_guarded_division(self):
        length, time = quantity("length", "m", q(7)), quantity("time", "s", q(2))
        speed = self.binary("divide", length, time, "speed", factor=q(1))
        self.assertEqual(speed["value"], q(7, 2))
        self.assertEqual(speed["unit"], "m/s")
        zero = quantity("time", "s", q(0))
        undefined = self.binary("divide", length, zero, "speed", factor=q(1))
        self.assertEqual(undefined["status"], "undefined")
        self.assertNotIn("value", undefined)
        for invalid in ("length", "ratio"):
            with self.assertRaisesRegex(DataError, "dimension mismatch"):
                self.binary("divide", length, time, invalid, factor=q(1))
        with self.assertRaisesRegex(DataError, "inadmissible"):
            self.binary("add", length, time, "length")
        with self.assertRaisesRegex(DataError, "incompatible comparison"):
            self.binary("eq", quantity("count", "count", q(2)), quantity("ratio", "one", q(2)), "boolean")

    def test_unselected_rule_and_conversion(self):
        self.system["units"]["other"] = unit("length", {"L": q(1)})
        inputs = {"x": quantity("length", "m", q(9)), "y": quantity("length", "other", q(3))}
        root = op("if", {"literal": True, "type": "boolean"}, self.x, op("abs", self.y))
        doc = self.method(root, inputs, "length")
        with self.assertRaisesRegex(DataError, "missing operation rule"):
            self.call(doc, inputs)
        doc["rules"]["/result/args/2"] = signature("length")
        result = self.call(doc, inputs)
        self.assertEqual(result["value"], q(9))
        self.assertEqual(len(result["conversions"]), 1)
        root["args"][0]["literal"] = False
        self.assertEqual(self.call(doc, inputs)["status"], "unavailable")

    def test_explicit_unit_factor_and_dependency(self):
        self.system["units"]["cm2"] = unit("area", {"L": q(2)})
        self.types["area"] = dict(unit="cm2", role="amount")
        inputs = {"x": quantity("length", "m", q(3))}
        square = op("power", self.x, {"literal": q(2), "type": "rational"})
        rules = {"/definitions/a": signature("area", factor=q(10000)),
                 "/result": signature("area")}
        root = op("add", {"dependency": "a"}, {"dependency": "a"})
        doc = self.method(root, inputs, "area", rules)
        doc["program"]["definitions"]["a"] = square
        result = self.call(doc, inputs)
        self.assertEqual(result["value"], q(180000))
        self.assertEqual(result["unit"], "cm2")
        self.assertEqual(result["visited"].count("/definitions/a"), 2)
        self.assertEqual(len(result["bindings"]), 2)
        rules["/definitions/a"]["factor"] = q(-1)
        with self.assertRaisesRegex(DataError, "positive unit factor"):
            self.call(doc, inputs)

    def test_change_of_coordinate(self):
        for a, b in ((1, 0), (3, 41), (7, -13)):
            self.system["edges"][0].update(factor=q(a), offset=q(b))
            x = quantity("temp", "K", q(12))
            y = quantity("temp", "K", q(10))
            self.assertEqual(self.binary("subtract", x, y, "delta")["value"], q(2*a))
            self.assertTrue(self.binary("gt", x, y, "boolean")["value"])
            with self.assertRaisesRegex(DataError, "coordinate level"):
                self.binary("divide", x, y, "ratio", factor=q(1))

    def test_scalar_rescaling(self):
        inputs = {"x": quantity("time", "s", q(3))}
        factor = {"literal": q(2), "type": "rational"}
        for code, expected in (("multiply", q(6)), ("divide", q(3, 2)), ("power", None)):
            root = op(code, self.x, factor)
            rules = {"/result": signature("time", factor=q(1))}
            doc = self.method(root, inputs, "time", rules)
            if expected:
                self.assertEqual(self.call(doc, inputs)["value"], expected)
            else:
                with self.assertRaisesRegex(DataError, "dimension mismatch"):
                    self.call(doc, inputs)
        doc["program"]["result"]["args"][1]["literal"] = q(1)
        rules["/result"]["factor"] = q(2)
        with self.assertRaisesRegex(DataError, "identity power"):
            self.call(doc, inputs)

    def test_repeated_dependency_preserves_semantic_role(self):
        self.types["position"] = dict(unit="m", role="level", difference="displacement")
        self.types["displacement"] = dict(unit="m", role="difference")
        ref = {"dependency": "point"}
        for kind, role in (("length", "amount"), ("position", "level")):
            inputs = {"x": quantity(kind, "m", q(8))}
            doc = self.method(op("eq", ref, ref), inputs, "boolean")
            doc["program"]["definitions"]["point"] = self.x
            result = self.call(doc, inputs)
            self.assertIs(result["value"], True)
            self.assertEqual(len(result["conversions"]), 2)
            for entry in result["conversions"]:
                self.assertEqual(entry["role"], "level")
                self.assertEqual(entry["declared_role"], role)
                self.assertEqual(entry["semantic_type"], kind)

    def test_pins_types_and_evidence(self):
        inputs = {"x": quantity("length", "m", q(-1))}
        doc = self.method(op("abs", self.x), inputs, "length")
        with self.assertRaisesRegex(DataError, "method digest"):
            derive(encode(doc), "0"*64, encode(self.system), encode(inputs))
        with self.assertRaisesRegex(DataError, "unit system digest"):
            self.call(dict(doc, system="9"*64), inputs)
        with self.assertRaisesRegex(DataError, "input type or unit"):
            self.call(doc, {"x": quantity("time", "s", q(1))})
        doc["rules"]["/result"]["evidence"]["revision"] = True
        with self.assertRaisesRegex(DataError, "revision"):
            self.call(doc, inputs)
        self.types["bad"] = dict(unit="C", role="amount")
        with self.assertRaisesRegex(DataError, "common zero"):
            self.call(doc, inputs)
        self.types["bad"]["role"] = "ordered"
        with self.assertRaises(UnsupportedOperation):
            self.call(doc, inputs)
