import unittest
from fractions import Fraction
from itertools import combinations, product

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.exact import Arithmetic, render
from measurement.temporal import PROFILE, coverage


def q(v):
    return render(Fraction(v))


def event(key, start, end, resource="A"):
    return dict(event=key, start=q(start), end=q(end), resource=resource, revision="1")


def example(*events):
    basis = dict(clock="local", unit="s", scope="job", period="day1", activity="active",
                 resource_kind="worker", identity_rule="log@1", effort_rule="distinct@1",
                 coverage_evidence="record@1")
    return dict(profile=PROFILE, basis=basis, events=list(events), missing={})


def check(doc):
    raw = encode(doc)
    return coverage(raw, digest(raw))


class Temporal(unittest.TestCase):
    def test_overlap(self):
        r = check(example(event("a", 0, 6), event("b", 4, 10, "B")))["known"]
        self.assertEqual(r["occupied"], q(10))
        self.assertEqual(r["effort"], q(12))
        self.assertEqual(r["span"], q(10))

    def test_subdivision(self):
        a = event("whole", 0, 10)
        r = check(example(a, event("nested", 1, 4), a))
        self.assertEqual(r["events"], 2)
        self.assertEqual(r["known"]["effort"], q(10))
        for b in (dict(a, revision="2"), dict(a, resource="B"), dict(a, end=q(11))):
            with self.assertRaises(DataError):
                check(example(a, b))

    def test_gap(self):
        x = example(event("a", "-1/3", 0), event("b", "1/3", 1))
        x["missing"]["other"] = "unavailable"
        r = check(x)
        self.assertEqual(r["status"], "insufficient")
        self.assertEqual(r["known"]["span"], q("4/3"))
        self.assertEqual(r["known"]["occupied"], q(1))
        x["missing"]["a"] = "blocked"
        with self.assertRaises(DataError):
            check(x)
        self.assertNotIn("span", check(example())["known"])

    def test_tick_oracle(self):
        edges = list(combinations(range(5), 2))
        for (a, b), (c, d), other in product(edges, edges, "AB"):
            x = example(event("a", a, b), event("b", c, d, other))
            ticks = {(t, "A") for t in range(a, b)} | {(t, other) for t in range(c, d)}
            r = check(x)["known"]
            self.assertEqual(r["occupied"], q(len({t for t, _ in ticks})))
            self.assertEqual(r["effort"], q(len(ticks)))
            self.assertEqual(r["span"], q(max(b, d) - min(a, c)))

    def test_invalid(self):
        for row in (event("a", 1, 1), event("a", 1, 0), dict(event("a", 0, 1), clock="other")):
            with self.assertRaises(DataError):
                check(example(row))
        with self.assertRaises(UnsupportedOperation):
            check(example(*([event("a", 0, 1)] * 4097)))


class ProcedureEvidence(unittest.TestCase):
    """Counterexamples for the synthetic timing-procedure-1 models."""

    def span(self, start, end):
        doc = example(event("pair", start, end))
        doc["basis"].update(unit="ms", clock="ideal", activity="elapsed")
        # A recorded interval can be zero. Occupancy requires positive support.
        result = render(Arithmetic().apply("subtract", Fraction(end), Fraction(start)))
        if start == end:
            with self.assertRaisesRegex(DataError, "positive duration"):
                check(doc)
        else:
            self.assertEqual(check(doc)["known"]["span"], result)
        return result

    def test_equal_readings_are_not_procedure_identity(self):
        first = self.span(5, 105)
        self.assertEqual(first, self.span(45, 145))
        self.assertNotEqual(first, self.span(45, 146))

    def test_affine_origin_and_scale(self):
        for x, y, a, s in product((-2, 0), (0, 3), (Fraction(1, 2), Fraction(2)),
                                  (Fraction(1, 3), Fraction(1))):
            ideal = self.span(s*x, s*y)
            for b, c in ((-3, -3), (3, 3), (3, 5)):
                recoded = self.span((a*x+b)*s/a, (a*y+c)*s/a)
                self.assertEqual(ideal == recoded, b == c)

    def test_floor_resolution(self):
        for h in (Fraction(1, 3), Fraction(1), Fraction(3, 2)):
            for x, y in combinations([Fraction(i, 4) for i in range(-8, 9)], 2):
                start, end = (x//h)*h, (y//h)*h
                self.assertEqual(self.span(start, end), q(end-start))
                self.assertLess(abs((end-start)-(y-x)), h)
            for denominator in (2, 100, 1000000):
                end = h*(1-Fraction(1, denominator))
                self.assertEqual(self.span(0, (end//h)*h), q(0))
                self.assertNotEqual(self.span(0, end), q(0))
