"""Bounded rational arithmetic for the domain adapter, without scientific coercions."""

from fractions import Fraction
from math import gcd
import re

from commons_engine import DataError, UnsupportedOperation

BITS = 4096
STEPS = 1048576
EXPONENT = 4096
DIGITS = 1234


class Undefined(ArithmeticError):
    """Inputs exist but the requested mathematical value does not."""


def bounded(n):
    if abs(n).bit_length() > BITS:
        raise UnsupportedOperation("integer-bits")
    return n


def _integer(token):
    if len(token) - int(token.startswith("-")) > DIGITS:
        raise UnsupportedOperation("integer-bits")
    # Avoid dependence on host decimal conversion limits.
    value = 0
    for digit in token.removeprefix("-"):
        value = bounded(value * 10 + (ord(digit) - 48))
    return -value if token.startswith("-") else value


def decimal(value):
    if value == 0:
        return "0"
    digits = []
    n = abs(bounded(value))
    while n:
        n, digit = divmod(n, 10)
        digits.append(chr(48 + digit))
    return ("-" if value < 0 else "") + "".join(reversed(digits))


def parse_rational(raw):
    if type(raw) is not dict or set(raw) != {"numerator", "denominator"}:
        raise DataError("expected rational object")
    for field, pattern in (("numerator", r"0|-?[1-9][0-9]*"), ("denominator", r"[1-9][0-9]*")):
        if type(raw[field]) is not str or not re.fullmatch(pattern, raw[field]):
            raise DataError(f"invalid canonical {field}")
    n, d = _integer(raw["numerator"]), _integer(raw["denominator"])
    if d <= 0 or gcd(n, d) != 1:
        raise DataError("expected reduced form and positive denominator")
    return Fraction(n, d)


def render(q):
    if type(q) is not Fraction:
        raise DataError("exact rational required")
    return {"numerator": decimal(q.numerator), "denominator": decimal(q.denominator)}


class Arithmetic:
    """One request, shared across every dependency and subexpression."""

    def __init__(self):
        self.used = 0

    def charge(self):
        if self.used >= STEPS:
            raise UnsupportedOperation("scalar-steps")
        self.used += 1

    def apply(self, op, left, right=None):
        self.charge()
        if op not in ("abs", "add", "subtract", "multiply", "divide", "compare", "power"):
            raise UnsupportedOperation("arithmetic-operator")
        if type(left) is not Fraction or (op != "abs" and type(right) is not Fraction):
            raise DataError("expected exact rational operands")
        a, b = bounded(left.numerator), bounded(left.denominator)
        if op == "abs":
            if right is not None:
                raise DataError("abs is unary")
            return abs(left)
        c, d = bounded(right.numerator), bounded(right.denominator)
        if op == "power":
            if d != 1:
                raise DataError("integer exponent required")
            return self._power(left, c)
        if op == "multiply":
            return Fraction(bounded(a*c), bounded(b*d))
        if op == "divide":
            if not c:
                raise Undefined("division-by-zero")
            return Fraction(bounded(a*d), bounded(b*c))
        x, y = bounded(a*d), bounded(c*b)
        if op == "compare":
            return (x > y) - (x < y)
        return Fraction(bounded(x+y if op == "add" else x-y), bounded(b*d))

    def _power(self, base, exponent):
        if abs(exponent) > EXPONENT:
            raise UnsupportedOperation("power-exponent")
        if base == 0 and exponent <= 0:
            raise Undefined("zero-to-nonpositive-power")
        if exponent < 0:
            base = self.apply("divide", Fraction(1), base)
        result = Fraction(1)
        n = abs(exponent)
        while n:
            if n & 1:
                result = self.apply("multiply", result, base)
            n >>= 1
            if n:
                base = self.apply("multiply", base, base)
        return result


def stable_order(pairs, compare):
    """Fixed merge schedule. Equal values keep input order."""
    width = 1
    n = len(pairs)
    while width < n:
        merged = []
        for start in range(0, n, width * 2):
            i = start
            mid = j = min(start + width, n)
            end = min(start + 2*width, n)
            while i < mid and j < end:
                if compare(pairs[i], pairs[j]) <= 0:
                    merged.append(pairs[i])
                    i += 1
                else:
                    merged.append(pairs[j])
                    j += 1
            merged.extend(pairs[i:mid])
            merged.extend(pairs[j:end])
        pairs = merged
        width *= 2
    return pairs
