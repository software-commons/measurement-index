"""Independent preimplementation expectations in research/release/pair-oracle.md."""

from fractions import Fraction as F
from unittest import TestCase
from unittest.mock import patch

from commons_engine import DataError, UnsupportedOperation
from measurement.covariance import _validate
from measurement.exact import Arithmetic, STEPS
from tests.test_covariance import case, run, value
from tests import test_method as method


H, S = 2**4094, 2**2047


def incomplete(a, b, c):
    return [[F(b), F(c), F(0)], [F(c), F(a), F(0)], [F(0), F(0), None]]


class PairLimits(TestCase):
    def test_cross_products_and_last_call(self):
        for a, b, c, expected, calls in (
            (4, 9, -5, None, 3), (4, 9, -6, None, 3), (4, 9, 7, DataError, 3),
            (0, 9, 0, None, 3), (H-1, 1, F(1, 2), None, 3),
            (H, 1, F(1, 2), UnsupportedOperation, 3),
            (F(1, 4), 1, S-1, DataError, 3), (F(1, 4), 1, S, UnsupportedOperation, 3),
            (F(S, 3), F(S, 3), F(-S, 3), UnsupportedOperation, 3),
            (H, 4, 1, UnsupportedOperation, 1), (1, 1, 2*S, UnsupportedOperation, 2),
        ):
            matrix = incomplete(a, b, c)
            meter = Arithmetic()
            for remaining in range(calls):
                meter.used = STEPS - remaining
                with self.assertRaisesRegex(UnsupportedOperation, "^scalar-steps$"):
                    _validate(matrix, meter)
                self.assertEqual(meter.used, STEPS)
            meter.used = STEPS - 3
            if expected:
                reason = "impossible covariance pair" if expected is DataError else "^integer-bits$"
                with self.assertRaisesRegex(expected, reason):
                    _validate(matrix, meter)
            else:
                _validate(matrix, meter)
            self.assertEqual(meter.used, STEPS - 3 + calls)

    def test_public_and_mirrored_gap(self):
        for n in (H-1, H):
            doc = case([[1, F(1, 2), 0], [F(1, 2), n, 0], [0, 0, 0]], [[1, 0, 0]])
            doc["covariance"]["x2"]["x2"] = dict(missing="absent")
            if n == H:
                with self.assertRaisesRegex(UnsupportedOperation, "^integer-bits$"):
                    run(doc)
            else:
                result = run(doc)
                self.assertEqual(result["gaps"], {"/covariance/x2/x2": "absent"})
                self.assertEqual(result["status"], "insufficient")
                self.assertNotIn("covariance", result)
        matrix = [[F(1)]*3 for _ in range(3)]
        matrix[0][2] = matrix[2][0] = None
        meter = Arithmetic()
        meter.used = STEPS - 5
        with self.assertRaisesRegex(UnsupportedOperation, "scalar-steps"):
            _validate(matrix, meter)
        meter.used = STEPS - 6
        _validate(matrix, meter)
        self.assertEqual(meter.used, STEPS)
        matrix = incomplete(H, 1, F(1, 2))
        matrix[2][2] = F(-1)
        with self.assertRaisesRegex(DataError, "negative variance"):
            _validate(matrix, meter)

    def test_complete_path(self):
        for cross, answer, steps in ((6, 1, 15), (-6, 25, 15), (0, 1, 12)):
            doc = case([[4 if cross else 0, cross], [cross, 9 if cross else 1]], [[1, -1]])
            meter = Arithmetic()
            with patch("measurement.covariance.Arithmetic", return_value=meter):
                self.assertEqual(value(run(doc)), answer)
            self.assertEqual(meter.used, steps)
        for matrix, reason, cost in (([[4, 7], [7, 9]], "negative pivot", 3),
                                     ([[1, 1, 0], [1, 1, 1], [0, 1, 1]], "zero pivot", 5)):
            meter = Arithmetic()
            with self.assertRaisesRegex(DataError, reason):
                _validate([list(map(F, row)) for row in matrix], meter)
            self.assertEqual(meter.used, cost)

    def test_power_identity(self):
        fixture = method.Methods()
        fixture.setUp()
        fixture.types["other"] = dict(fixture.types["time"])
        q = method.q
        for number in (q(7, 3), q(0)):
            inputs = {"x": method.quantity("time", "s", number)}
            expr = method.op("power", fixture.x, dict(literal=q(1), type="rational"))
            for output, factor in (("time", 1), ("time", 2), ("other", 1)):
                rule = method.signature(output, factor=q(factor))
                doc = fixture.method(expr, inputs, output, {"/result": rule})
                if output == "time" and factor == 1:
                    result = fixture.call(doc, inputs)
                    self.assertEqual((result["value"], result["steps"]), (number, 5))
                else:
                    with self.assertRaisesRegex(DataError, "identity power must preserve type and unit"):
                        fixture.call(doc, inputs)
