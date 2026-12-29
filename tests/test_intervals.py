import itertools
import operator
import unittest

from commons_engine import DataError, UnsupportedOperation
from measurement.exact import Arithmetic
from measurement.intervals import interval, relation
from research.limits_example import exact, endpoint


def shapes():
    # Both exterior rays and every open cell contain at least two witnesses.
    # All endpoint equalities are represented as well.
    universe = set(range(-6, 7))
    for n in (-3, 0, 3):
        yield exact(n), {n}
        for closed in (False, True):
            edge = endpoint(n, closed)
            yield dict(kind="lower", lower=edge), {v for v in universe if v > n or closed and v == n}
            yield dict(kind="upper", upper=edge), {v for v in universe if v < n or closed and v == n}
    for a, b in itertools.combinations((-3, 0, 3), 2):
        for left, right in itertools.product((False, True), repeat=2):
            values = {v for v in universe if (v > a or left and v == a) and
                      (v < b or right and v == b)}
            yield dict(kind="interval", lower=endpoint(a, left), upper=endpoint(b, right)), values


class Relations(unittest.TestCase):
    def test_enumerated_truth(self):
        samples = [(interval(s, "", Arithmetic()), points) for s, points in shapes()]
        self.assertEqual(len(samples), 27)
        for (a, x), (b, y) in itertools.product(samples, repeat=2):
            for op in ("eq", "lt", "le", "gt", "ge", "in-range"):
                if op == "in-range":
                    outcomes = {i in y for i in x}
                else:
                    fn = getattr(operator, op)
                    outcomes = {fn(i, j) for i in x for j in y}
                expected = next(iter(outcomes)) if len(outcomes) == 1 else None
                self.assertIs(relation(op, a, b), expected, (op, a, b))

    def test_noncanonical(self):
        for data in (dict(kind="interval", lower=endpoint(2, True), upper=endpoint(1, True)),
                     dict(kind="interval", lower=endpoint(2, False), upper=endpoint(2, True)),
                     dict(kind="interval", lower=endpoint(1, True), upper=endpoint(1, True)),
                     dict(kind="lower", lower=endpoint(1, 1)),
                     dict(kind="upper", upper=None), dict(kind="exact", value=0)):
            with self.assertRaises(DataError):
                interval(data, "", Arithmetic())
        with self.assertRaises(UnsupportedOperation):
            interval(dict(kind="union"), "", Arithmetic())
