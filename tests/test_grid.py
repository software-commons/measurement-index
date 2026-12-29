import unittest
from fractions import Fraction

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.grid import support
from research.grid_example import example
from research.limits_example import example as observation, endpoint, pin, q
from tests.test_limits import check, decisions


def read(doc, expected=None):
    raw = encode(doc)
    return support(raw, expected or digest(raw))


class Grid(unittest.TestCase):
    def test_two_stages(self):
        doc = example()
        row = observation()
        row["axes"]["limit"] = "partial"
        row.update(operation="lt", reason="one tick", support=read(doc)["support"])
        self.assertNotIn("value", check(row))
        self.assertEqual(row["support"], dict(kind="interval", lower=endpoint(0, False),
                                             upper=endpoint(20, False)))
        doc["stage"] = "floor-duration"
        row["support"] = read(doc)["support"]
        self.assertIs(check(row)["value"], False)
        prior = decisions(row)
        row["scope"]["origin"] = pin("shifted")
        self.assertNotIn("value", check(row, prior))

    def test_fractional_grid(self):
        doc = example()
        doc["step"] = dict(numerator="1", denominator="10")
        for ticks in range(4):
            doc["ticks"] = q(ticks)
            bounds = read(doc)["support"]
            for key, value, flag in (("lower", max(0, ticks-1), ticks == 0),
                                     ("upper", ticks+1, False)):
                r = bounds[key]["value"]
                self.assertEqual(Fraction(int(r["numerator"]), int(r["denominator"])),
                                 Fraction(value, 10))
                self.assertIs(bounds[key]["included"], flag)

    def test_invalid_or_unsupported(self):
        doc = example()
        for changes in (dict(step=q(0)), dict(ticks=q(-1)),
                        dict(ticks=dict(numerator="1", denominator="2")),
                        dict(alignment=dict(pin("clock"), sha256="f"*64))):
            with self.assertRaises(DataError):
                read(dict(doc, **changes))
        with self.assertRaises(UnsupportedOperation):
            read(dict(doc, stage="nearest"))
        with self.assertRaises(DataError):
            read(dict(doc, window=pin("other")), read(doc)["request"])
