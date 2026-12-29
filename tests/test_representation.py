from fractions import Fraction
import unittest
from unittest.mock import patch

from commons_engine import DataError, UnsupportedOperation
from measurement.exact import render
from measurement.expression import PROFILE, Q
from research.representation_example import example


def q(value):
    return render(Fraction(value))


def term(op, *args):
    return dict(op=op, args=list(args))


def predicate(op, right):
    return dict(profile=PROFILE, parameters={"x": Q, "y": Q}, definitions={},
                result=term(op, dict(parameter="y"), right))


class Representation(unittest.TestCase):
    x = dict(parameter="x")
    values = dict(x=q(2), y=q(4))

    def test_truth_and_invariance_are_separate(self):
        for op, answer in [("gt", True), ("lt", False)]:
            r = example("interval", 3, -2, predicate(op, self.x), self.values)
            self.assertEqual(r["outcome"], "unchanged-here")
            self.assertIs(r["original"]["value"], answer)
            self.assertIs(r["recoded"]["value"], answer)
            self.assertEqual(r["transformed"], dict(x=q(4), y=q(10)))

    def test_same_inputs_and_two_admissible_maps(self):
        twice = predicate("eq", term("multiply", self.x, dict(type=Q, literal=q(2))))
        r = example("interval", 2, 0, twice, self.values)
        self.assertEqual(r["outcome"], "unchanged-here")
        r = example("interval", 1, 1, twice, self.values)
        self.assertEqual(r["outcome"], "counterexample")
        self.assertIs(r["original"]["value"], True)
        self.assertIs(r["recoded"]["value"], False)
        r = example("ratio", 1, 1, twice, self.values)
        self.assertEqual(r["outcome"], "inadmissible-change")
        self.assertNotIn("recoded", r)

    def test_unavailable_and_undefined(self):
        ratio = predicate("eq", term("divide", self.x, self.x))
        r = example("interval", 1, -2, ratio, self.values)
        self.assertEqual(r["recoded"]["status"], "undefined")
        self.assertEqual(r["outcome"], "insufficient-evidence")
        r = example("interval", 1, 0, ratio, dict(self.values, x=dict(status="unknown", reason="gap")))
        self.assertEqual(r["outcome"], "insufficient-evidence")
        self.assertEqual(r["missing"][0]["path"], "/inputs/x")
        r = example("ratio", 1, 1, ratio, dict(self.values, x=dict(status="unknown", reason="gap")))
        self.assertEqual(r["outcome"], "inadmissible-change")
        self.assertEqual(r["missing"][0]["reason"], "gap")

    def test_bounds(self):
        with self.assertRaisesRegex(DataError, "outside declared set"):
            example("interval", 1, 1, predicate("gt", self.x), self.values,
                    dict(kind="positive-set", values=[q(2)]))
        with self.assertRaisesRegex(DataError, "expected a predicate"):
            example("interval", 1, 1, predicate("add", self.x), self.values)

    def test_shared_budget(self):
        test = predicate("gt", self.x)
        r = example("interval", 3, -2, test, self.values)
        self.assertEqual(r["coordinate_steps"], 4)
        self.assertEqual(r["total_steps"], 4 + r["original"]["steps"] + r["recoded"]["steps"])
        with patch("measurement.exact.STEPS", r["total_steps"]):
            self.assertEqual(example("interval", 3, -2, test, self.values), r)
        with patch("measurement.exact.STEPS", r["total_steps"] - 1):
            with self.assertRaisesRegex(UnsupportedOperation, "scalar-steps"):
                example("interval", 3, -2, test, self.values)
