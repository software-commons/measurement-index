from fractions import Fraction
from itertools import product
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.linear import PROFILE, calculate
from measurement.exact import render
from measurement.units import PROFILE as UNIT_PROFILE


def q(x):
    return render(Fraction(x))


SYSTEM = encode(dict(profile=UNIT_PROFILE, edges=[], units={
    k: dict(kind=k, basis="example", dimension={k: q(1)}, origin="absolute")
    for k in ("s", "m", "kg")}))
AXES = {"time": "s", "length": "m"}
OUTPUTS = {"total": "kg"}
INPUTS = {"a": "kg", "b": "m", "c": "s"}


def request(op, **fields):
    return dict(profile=PROFILE, system=digest(SYSTEM), axes=AXES, op=op,
                evidence=dict(id="example", revision=1, sha256="a"*64), **fields)


def vector(t, d):
    return {"length": dict(unit="m", value=q(d)), "time": dict(unit="s", value=q(t))}


def table(rows, cols, values):
    return {a: {b: dict(units=[rows[a], cols[b]], value=q(x))
                for b, x in zip(cols, row, strict=True)}
            for a, row in zip(rows, values, strict=True)}


def run(doc):
    raw = encode(doc)
    return calculate(raw, digest(raw), SYSTEM)


class Linear(unittest.TestCase):
    def test_component(self):
        v = vector(3, 5)
        v["time"] = dict(missing="blocked")
        r = run(request("component", vector=v, key="length"))
        self.assertEqual(r["result"], dict(unit="m", value=q(5)))
        self.assertEqual(r["gaps"], {"/vector/time": "blocked"})
        self.assertEqual(run(request("component", vector=v, key="time"))["status"], "insufficient")
        v["time"] = dict(unit="m", value=q(4))
        with self.assertRaises(DataError):
            run(request("component", vector=v, key="length"))

    def test_zip(self):
        x = request("zip", left=vector(2, 4), right=vector(1, 7), combine="subtract")
        self.assertEqual(run(x)["result"], vector(1, -3))
        self.assertEqual(run(dict(x, combine="add"))["result"], vector(3, 11))
        with self.assertRaises(UnsupportedOperation):
            run(dict(x, combine="rank"))
        x["right"]["extra"] = x["right"].pop("time")
        with self.assertRaises(DataError):
            run(x)

    def test_dot(self):
        row = table(OUTPUTS, AXES, [["1/2", 5]])
        doc = request("dot", outputs=OUTPUTS, left=row, vector=vector(4, 3))
        self.assertEqual(run(doc)["result"]["total"], dict(unit="kg", value=q(17)))
        row["total"]["time"] = dict(missing="unknown")
        self.assertNotIn("result", run(dict(doc, vector=vector(0, 3))))
        row["total"]["time"] = dict(units=["s", "kg"], value=q(2))
        with self.assertRaises(DataError):
            run(doc)

    def test_composition(self):
        outputs = {"u": "m", "v": "kg"}
        for a, b, c in product(range(-1, 2), repeat=3):
            left = table(outputs, AXES, [[2, 3], [-1, 4]])
            right = table(AXES, INPUTS, [[a, b, c], [1, -2, 3]])
            doc = request("matmul", outputs=outputs, inputs=INPUTS, left=left, right=right)
            expected = table(outputs, INPUTS, [[2*a+3, 2*b-6, 2*c+9],
                                               [4-a, -8-b, 12-c]])
            self.assertEqual(run(doc)["result"], expected)
        with self.assertRaises(DataError):
            run(dict(doc, right=table(INPUTS, AXES, [[1, 2]]*3)))
        with self.assertRaises(DataError):
            calculate(encode(doc), "wrong", SYSTEM)
        with self.assertRaises(DataError):
            run(dict(doc, system="0"*64))
