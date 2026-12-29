from fractions import Fraction
from itertools import combinations_with_replacement
from statistics import median
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.exact import parse_rational, render
from measurement.sample import PROFILE, summarize
from measurement.units import PROFILE as UNITS


def q(x):
    return render(Fraction(x))


REF = dict(id="synthetic", revision=1, sha256="a"*64)
SYSTEM = encode(dict(profile=UNITS, edges=[], units={"s": dict(
    kind="time", basis="clock", origin="absolute", dimension={"t": q(1)})}))


def doc(op, data=(), **kwargs):
    ids = [str(i) for i in range(len(data))]
    x = dict(profile=PROFILE, op=op, closed=True, frame=REF, method=REF, eligible=ids)
    if op != "count":
        x.update(values=dict(zip(ids, map(q, data))), scale="ratio", grain="individual",
                 system=digest(SYSTEM), unit="s")
    if op == "sum":
        x.update(additivity=REF)
    if op == "weighted-mean":
        x.update(weight_kind="relative", weighting=REF)
    return dict(x, **kwargs)


def run(x):
    raw = encode(x)
    return summarize(raw, digest(raw), SYSTEM)


def value(x):
    return parse_rational(run(x)["value"])


def quant(data, p, method="inverse-empirical", **kwargs):
    return doc("quantile", data, probability=q(p), estimator=method, **kwargs)


class Sample(unittest.TestCase):
    def test_no_conflicting_pins_even_with_gaps(self):
        for op, key in (("count", "frame"), ("sum", "additivity"),
                        ("weighted-mean", "weighting"), ("mean", "method")):
            x = doc(op, [1], closed=False)
            if op == "weighted-mean":
                x["weights"] = {"0": q(1)}
            x[key] = dict(REF, sha256="b"*64)
            with self.assertRaisesRegex(DataError, "conflicting identity"):
                run(x)

    def test_group_quantiles_destroy_information(self):
        # Each group has size three. The pairs of group medians agree in both worlds.
        for a, b, pooled in [([0, 0, 0], [0, 10, 10], 0), ([0, 0, 10], [10, 10, 10], 10)]:
            medians = [value(quant(g, "1/2")) for g in (a, b)]
            self.assertEqual(medians, [0, 10])
            self.assertEqual(value(quant(a+b, "1/2")), pooled)
            self.assertNotEqual(sum(medians)/2, pooled)
            for op in ("mean", "weighted-mean", "median", "quantile"):
                x = quant(medians, "1/2") if op == "quantile" else doc(op, medians)
                if op == "weighted-mean":
                    x["weights"] = {"0": q(3), "1": q(3)}
                with self.assertRaisesRegex(DataError, "group quantiles"):
                    run(dict(x, grain="group-quantile"))

    def test_tied_spread_and_tail(self):
        data = [0, 1, 1, 10]
        for estimator, width in [("inverse-empirical", 1), ("jump-average", 5),
                                 ("linear-end-knots", Fraction(5, 2))]:
            spread = value(quant(data, "3/4", estimator)) - value(quant(data, "1/4", estimator))
            self.assertEqual(spread, width)
        self.assertEqual(value(doc("mean", data)), 3)
        self.assertEqual(value(doc("median", data)), 1)
        self.assertEqual(value(doc("max", data)) - value(doc("min", data)), 10)

    def test_empty_and_closed(self):
        for op in ("sum", "count"):
            self.assertEqual(value(doc(op)), 0)
        for op in ("min", "max", "mean", "median"):
            self.assertEqual(run(doc(op))["status"], "undefined")
        for op, result in zip(("count", "min", "max", "sum", "mean"), (3, 2, 8, 12, 4)):
            x = doc(op, [2, 8, 2])
            self.assertEqual(value(x), result)
            self.assertEqual(run(dict(x, closed=False))["status"], "insufficient")
            with self.assertRaises(DataError):
                run(dict(x, eligible=["0", "0", "2"]))

    def test_membership(self):
        x = doc("mean", [1, 2, 3])
        del x["values"]["1"]
        x["values"]["2"] = dict(status="censored", reason="deadline")
        r = run(x)
        self.assertEqual(r["status"], "insufficient")
        self.assertNotIn("value", r)
        self.assertEqual(r["gaps"]["/values/2"]["status"], "censored")
        self.assertEqual(r["gaps"]["/values/1"]["status"], "unobserved")
        x["values"]["not-listed"] = q(1)
        with self.assertRaises(DataError):
            run(x)

    def test_weighting(self):
        x = doc("weighted-mean", [6, 1], weights={"0": q(1), "1": q(4)},
                grain="group-mean", weight_kind="group-size")
        self.assertEqual(value(x), 2)
        self.assertEqual(value(doc("mean", [6, 1])), Fraction(7, 2))
        self.assertNotIn("value", run(dict(x, weights={"1": q(4)})))
        for w in (0, -1, "1/2"):
            with self.assertRaises(DataError):
                run(dict(x, weights={"0": q(w), "1": q(4)}))
        self.assertEqual(run(doc("weighted-mean", [1], weights={"0": q(0)}))["status"],
                         "undefined")
        with self.assertRaises(DataError):
            run(doc("mean", [6, 1], grain="group-mean"))
        with self.assertRaises(UnsupportedOperation):
            run(quant([2, 3], "1/2", grain="subgroup-p95"))

    def test_rank_conventions(self):
        data = [10, 1, 28, 4]
        for method, expected in [("inverse-empirical", 1), ("jump-average", "5/2"),
                                 ("linear-end-knots", "13/4")]:
            self.assertEqual(value(quant(data, "1/4", method)), Fraction(expected))
            for p, answer in [(0, 1), (1, 28)]:
                self.assertEqual(value(quant(data, p, method)), answer)
                self.assertEqual(value(quant([5], p, method)), 5)
            self.assertEqual(value(quant([5], "1/2", method)), 5)
        self.assertEqual(value(doc("median", data)), 7)
        self.assertEqual(value(quant(data, "1/2")), 4)
        self.assertEqual(run(quant([1, 2, 2], "1/2"))["contributors"], ["1", "1"])

    def test_ordinal_and_unsupported(self):
        self.assertEqual(value(quant([2, 4], "1/2", scale="ordinal-code")), 2)
        with self.assertRaises(DataError):
            run(quant([2, 4], "1/2", "linear-end-knots", scale="ordinal-code"))
        with self.assertRaises(DataError):
            run(doc("sum", [2, 4], scale="interval"))
        for p in (-1, 2):
            with self.assertRaises(DataError):
                run(quant([2], p))
        with self.assertRaises(UnsupportedOperation):
            run(quant([2], "1/2", "automatic"))

    def test_extreme_jump(self):
        data = [0]*19 + [20]
        jump = Fraction(19, 20)
        offset = Fraction(1, 10**30)
        for method, result in (("inverse-empirical", 0), ("jump-average", 10),
                               ("linear-end-knots", 1)):
            self.assertEqual(value(quant(data, jump, method)), result)
            self.assertEqual(value(quant(data, "9/10", method)), 0)
            for sign in (-1, 1):
                near = jump + sign*offset
                expected = 1 + 380*sign*offset if method == "linear-end-knots" else (0 if sign < 0 else 20)
                self.assertEqual(value(quant(data, near, method)), expected)

    def test_monotone_recoding(self):
        for method in ("inverse-empirical", "jump-average", "linear-end-knots"):
            original = value(quant([1, 3], "1/2", method))
            transformed = value(quant([1, 27], "1/2", method))
            self.assertEqual(value(quant([2, 4], "1/2", method)), original + 1)
            if method == "inverse-empirical":
                self.assertEqual(transformed, original**3)
            else:
                self.assertEqual((original**3, transformed), (8, 14))

    def test_inverse_by_counting(self):
        for n in range(1, 6):
            for data in combinations_with_replacement(range(3), n):
                self.assertEqual(value(doc("median", data)), Fraction(median(data)))
                for i in range(1, 2*n + 1):
                    p = Fraction(i, 2*n)
                    expected = min(x for x in data if sum(y <= x for y in data) >= n*p)
                    self.assertEqual(value(quant(data, p)), expected)
                    self.assertLess(sum(y < expected for y in data), n*p)

    def test_independent_rank_grid(self):
        # Match the separate cumulative-crossing review on its complete grid.
        cases = excess = 0
        for n in range(2, 8):
            for data in combinations_with_replacement([-1, 0, 2], n):
                cubes = [v**3 for v in data]
                for i in range(1, 2*n):
                    p = Fraction(i, 2*n)
                    result = run(quant(data, p))
                    rank = (i + 1)//2
                    self.assertEqual(result["ranks"], [rank, rank])
                    selected = parse_rational(result["value"])
                    weak = sum(v <= selected for v in data)
                    self.assertLess(sum(v < selected for v in data), n*p)
                    self.assertGreaterEqual(weak, n*p)
                    self.assertEqual(value(quant(cubes, p)), selected**3)
                    excess += weak > rank
                    cases += 1
        self.assertEqual((cases, excess), (1138, 756))
