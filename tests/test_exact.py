from fractions import Fraction as Q
from itertools import product
from operator import add, sub, mul, truediv
import unittest

from commons_engine import DataError, UnsupportedOperation
from measurement.exact import Arithmetic, BITS, STEPS, Undefined, parse_rational, render


class Exact(unittest.TestCase):
    def test_encoding(self):
        for n in (0, -1, 1, (1 << (BITS-1))-1, (1 << BITS)-1, 1-(1 << BITS)):
            for value in [Q(n), Q(1, abs(n) or 1)]:
                raw = render(value)
                self.assertEqual(parse_rational(raw), value)
                self.assertEqual(raw["numerator"], str(value.numerator))
                self.assertEqual(raw["denominator"], str(value.denominator))

    def test_invalid_forms(self):
        for x, y in [("0","2"), ("1","0"), ("-0","1"), ("2","4"), ("1","-2"),
                     ("+1","1"), ("1","01"), ("1.0","1"), ("２","3"),
                     ("1\n","2"), (1,"1"), (True,"1"), ("9"*1300,"-1")]:
            with self.subTest(pair=(x, y)), self.assertRaises(DataError) as caught:
                parse_rational(dict(numerator=x, denominator=y))
            self.assertNotIsInstance(caught.exception, UnsupportedOperation)
        for value in (1.0, True, 3, "1", None):
            with self.assertRaises(DataError):
                render(value)

    def test_small_field_operations(self):
        sample = {Q(n, d) for n in range(-5, 6) for d in range(1, 5)}
        calc = Arithmetic()
        for x, y in product(sample, repeat=2):
            for op, fn in [("add", add), ("subtract", sub), ("multiply", mul), ("divide", truediv)]:
                if y or op != "divide":
                    self.assertEqual(calc.apply(op, x, y), fn(x, y))
            self.assertEqual(calc.apply("compare", x, y), (x > y) - (x < y))
            self.assertEqual(calc.apply("abs", x), abs(x))
        for x, n in product(sample, range(-6, 7)):
            if x or n > 0:
                self.assertEqual(calc.apply("power", x, Q(n)), x**n)

    def test_fault_classes(self):
        calc = Arithmetic()
        for op, x, y in [("divide", Q(1), Q(0)), ("power", Q(0), Q(-1)), ("power", Q(0), Q(0))]:
            with self.assertRaises(Undefined):
                calc.apply(op, x, y)
        for op, x, y in [("abs", Q(1), Q(0)), ("power", Q(1), Q(1,2)), ("add", Q(1), True)]:
            with self.assertRaises(DataError):
                calc.apply(op, x, y)
        with self.assertRaises(UnsupportedOperation):
            calc.apply("log", Q(1))

    def test_intermediate_bound(self):
        calc = Arithmetic()
        for n in (str(1 << BITS), "9"*5000):
            with self.assertRaisesRegex(UnsupportedOperation, "integer-bits"):
                parse_rational(dict(numerator=n, denominator="1"))
        large = Q(1 << (BITS-1), 3)
        with self.assertRaisesRegex(UnsupportedOperation, "integer-bits"):
            calc.apply("subtract", large, large)
        self.assertEqual(calc.apply("power", Q(2), Q(4095)), 1 << 4095)
        self.assertEqual(calc.apply("power", Q(-1), Q(-4096)), 1)
        with self.assertRaisesRegex(UnsupportedOperation, "power-exponent"):
            calc.apply("power", Q(1), Q(4097))

    def test_shared_budget(self):
        calc = Arithmetic()
        self.assertEqual(calc.apply("power", Q(2), Q(-3)), Q(1, 8))
        self.assertEqual(calc.used, 5)
        calc.used = STEPS - 2
        calc.apply("abs", Q(1))
        calc.apply("abs", Q(1))
        with self.assertRaisesRegex(UnsupportedOperation, "scalar-steps"):
            calc.apply("abs", Q(1))
