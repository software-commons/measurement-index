import unittest
from fractions import Fraction
from itertools import product

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.covariance import PROFILE, _validate, propagate
from measurement.exact import Arithmetic, parse_rational, render
from measurement.units import PROFILE as UNIT_PROFILE


def q(x):
    return render(Fraction(x))


SYSTEM = encode(dict(profile=UNIT_PROFILE, edges=[], units={
    k: dict(kind=k, basis="example", dimension={k: q(1)}, origin="absolute")
    for k in ("s", "m")}))
REF = dict(id="synthetic", revision=1, sha256="a" * 64)


def table(values, rows, cols):
    return {i: {j: dict(units=[rows[i], cols[j]], value=q(x))
                for j, x in zip(cols, row, strict=True)}
            for i, row in zip(rows, values, strict=True)}


def case(u, c):
    inputs = {f"x{i}": "s" for i in range(len(u))}
    outputs = {f"y{i}": "m" for i in range(len(c))}
    return dict(profile=PROFILE, inputs=inputs, outputs=outputs,
                system=digest(SYSTEM), model_evidence=REF, covariance_evidence=REF,
                linear=table(c, outputs, inputs), covariance=table(u, inputs, inputs))


def run(doc):
    raw = encode(doc)
    return propagate(raw, digest(raw), SYSTEM)


def value(result, i=0, j=0):
    return parse_rational(result["covariance"][f"y{i}"][f"y{j}"]["value"])


class Covariance(unittest.TestCase):
    def test_three_axis_principal_minors(self):
        for a, b, c in product(range(3), repeat=3):
            for x, y, z in product(range(-2, 3), repeat=3):
                det = a*b*c + 2*x*y*z - a*z*z - b*y*y - c*x*x
                ok = min(a*b-x*x, a*c-y*y, b*c-z*z, det) >= 0
                rows = ((a, x, y), (x, b, z), (y, z, c))
                matrix = [list(map(Fraction, row)) for row in rows]
                if ok:
                    _validate(matrix, Arithmetic())
                else:
                    with self.assertRaises(DataError):
                        _validate(matrix, Arithmetic())

    def test_difference_and_sum(self):
        for cov in (-6, -3, 0, 3, 6):
            report = run(case([[4, cov], [cov, 9]], [[1, -1], [1, 1]]))
            self.assertEqual(value(report), 13 - 2*cov)
            self.assertEqual(value(report, 1, 1), 13 + 2*cov)
            self.assertEqual(value(report, 0, 1), -5)
            self.assertEqual(report["evidence_status"], "unverified")

    def test_shared_and_zero(self):
        self.assertEqual(value(run(case([[2]], [[1], [-2]])), 0, 1), -4)
        for u in ([[0, 0], [0, 0]], [[1, 1], [1, 1]]):
            self.assertEqual(value(run(case(u, [[1, -1]]))), 0)

    def test_incomplete(self):
        x = case([[1, 0], [0, 1]], [[1, 1]])
        x["covariance"]["x0"]["x1"] = dict(missing="unknown")
        with self.assertRaises(DataError):
            run(x)
        x["covariance"]["x1"]["x0"] = dict(missing="unknown")
        r = run(x)
        self.assertEqual(r["status"], "insufficient")
        self.assertEqual(len(r["gaps"]), 2)
        self.assertNotIn("covariance", r)

    def test_known_contradiction_with_gap(self):
        x = case([[1, 2, 0], [2, 1, 0], [0, 0, 1]], [[1, 1, 1]])
        x["covariance"]["x2"]["x2"] = dict(missing="unavailable")
        with self.assertRaisesRegex(DataError, "impossible covariance pair"):
            run(x)

    def test_axis_boundary(self):
        for n in (63, 64, 65):
            identity = [[int(i == j) for j in range(n)] for i in range(n)]
            doc = case(identity, [[1]*n])
            if n <= 64:
                self.assertEqual(value(run(doc)), n)
            else:
                with self.assertRaises(UnsupportedOperation):
                    run(doc)

    def test_invalid(self):
        for u in ([[-1]], [[0, 1], [1, 1]], [[1, 0], [1, 1]], [[1, 2], [2, 1]],
                  [[1, 1, 0], [1, 1, 1], [0, 1, 1]], [[1, 1, 1], [1, 1, -1], [1, -1, 1]]):
            with self.assertRaises(DataError):
                run(case(u, [[1]*len(u)]))
        x = case([[1]], [[1]])
        x["linear"]["y0"]["x0"]["units"].reverse()
        with self.assertRaises(DataError):
            run(x)
        x["profile"] = "implicit"
        with self.assertRaises(UnsupportedOperation):
            run(x)

    def test_empirical_oracle(self):
        # Compute moments of transformed centered points directly.
        for a, b, c, d in product(range(-1, 2), repeat=4):
            points = [(a, b), (-a, -b), (c, d), (-c, -d)]
            def moment(i, j, data):
                return Fraction(sum(p[i]*p[j] for p in data), len(data))
            u = [[moment(i, j, points) for j in range(2)] for i in range(2)]
            r = run(case(u, [[1, 2], ["1/3", -1]]))
            outputs = [(x + 2*y, Fraction(x, 3) - y) for x, y in points]
            for i, j in product(range(2), repeat=2):
                self.assertEqual(value(r, i, j), moment(i, j, outputs))
