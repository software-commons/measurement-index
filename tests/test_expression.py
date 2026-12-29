from fractions import Fraction
from itertools import product
import unittest

from commons_engine import DataError, UnsupportedOperation, encode
from measurement.exact import render
from measurement.expression import B, Q, PROFILE, STATES, Compiler, Evaluation, bind, evaluate


def q(n, d=1):
    return {"literal": render(Fraction(n, d)), "type": Q}


def b(x):
    return {"literal": x, "type": B}


def op(symbol, *args):
    return {"op": symbol, "args": list(args)}


def program(root, params=None, defs=None):
    return {"profile": PROFILE, "parameters": params or {}, "definitions": defs or {}, "result": root}


def run(root, params=None, values=None, defs=None):
    return evaluate(encode(program(root, params, defs)), encode(values or {}))


BAD = op("divide", q(1), q(0))
UNKNOWN = {"status": "unknown", "reason": "not established"}


class Expressions(unittest.TestCase):
    def test_capability_precedence(self):
        x = {"parameter": "x"}
        too_large = op("power", x, q(4097))
        expr = op("and", b(False), op("eq", too_large, q(1)))
        for value in (UNKNOWN, q(1)["literal"]):
            with self.assertRaisesRegex(UnsupportedOperation, "power-exponent"):
                run(expr, {"x": Q}, {"x": value})
            compiled = Compiler(program(too_large, {"x": Q}))
            execution = Evaluation(bind(compiled.parameters, {"x": value}))
            with self.assertRaisesRegex(UnsupportedOperation, "power-exponent"):
                execution.visit(compiled.root)
            self.assertEqual(execution.arithmetic.used, 1)
        skipped = run(op("if", b(True), q(1), too_large), {"x": Q}, {"x": UNKNOWN})
        self.assertEqual(skipped["value"], q(1)["literal"])
        for expr in ({"op": "future", "args": {}}, {"op": "future", "args": [], "mode": "x"}):
            with self.assertRaises(UnsupportedOperation):
                run(expr)
        with self.assertRaises(UnsupportedOperation):
            evaluate(encode({"profile": "next", "body": {}}), encode({}))

    def test_dependency_expansion(self):
        ratio = op("divide", {"parameter": "n"}, q(1000))
        decl = {"dose": ratio, "square": op("power", {"dependency": "dose"}, q(2))}
        result = run(op("add", {"dependency": "square"}, {"dependency": "dose"}),
                     {"n": Q}, {"n": q(125)["literal"]}, decl)
        self.assertEqual(result["value"], q(9, 64)["literal"])
        self.assertEqual(result["nodes"], 12)
        self.assertEqual(result["visited"].count("/definitions/dose"), 2)
        self.assertEqual(result["steps"], 6)

    def test_conditionals(self):
        yes = op("if", b(True), q(1), BAD)
        report = run(yes)
        self.assertEqual(report["gaps"], [])
        self.assertNotIn("/result/args/2", report["visited"])
        self.assertEqual(report["value"], q(1)["literal"])
        no = run(op("if", b(False), q(1), BAD))
        self.assertEqual(no["status"], "undefined")
        self.assertEqual(no["reason"], "division-by-zero")
        with self.assertRaisesRegex(DataError, "inconsistent conditional"):
            run(op("if", b(True), q(1), b(False)))
        with self.assertRaisesRegex(DataError, "undeclared"):
            run(op("if", b(True), q(1), {"dependency": "missing"}))
        with self.assertRaises(UnsupportedOperation):
            run(op("if", b(True), q(1), op("future", q(1))))

    def test_availability(self):
        for status in STATES:
            result = run(op("if", {"parameter": "gate"}, BAD, BAD),
                         {"gate": B}, {"gate": dict(UNKNOWN, status=status)})
            self.assertEqual(result["status"], status)
            self.assertEqual(result["visited"], ["/result", "/result/args/0"])
            self.assertNotIn("value", result)
            self.assertEqual(result["path"], "/inputs/gate")
        zero = run(q(0))
        self.assertEqual(zero["status"], "known")

    def test_three_valued_logic(self):
        for a, c in product((True, False, None), repeat=2):
            params = {"x": B, "y": B}
            inputs = {"x": a if a is not None else UNKNOWN, "y": c if c is not None else UNKNOWN}
            x, y = {"parameter": "x"}, {"parameter": "y"}
            both = run(op("and", x, y), params, inputs)
            either = run(op("or", x, y), params, inputs)
            self.assertEqual(both.get("value"), False if False in (a, c) else
                             None if None in (a, c) else True)
            self.assertEqual(either.get("value"), True if True in (a, c) else
                             None if None in (a, c) else False)
            self.assertEqual(len(both["gaps"]), (a, c).count(None))
            self.assertEqual(run(op("not", x), params, inputs).get("value"),
                             None if a is None else not a)

    def test_declaration_controls(self):
        for expr in (op("add", b(False), q(1)), op("eq", b(True), q(1)),
                     op("abs", q(1), q(2)), op("power", q(1), q(1, 2)),
                     {"parameter": "x"}, b(1), {"op": "abs", "args": [], "code": "noop"}):
            with self.assertRaises(DataError) as caught:
                run(expr)
            self.assertNotIsInstance(caught.exception, UnsupportedOperation)
        with self.assertRaisesRegex(DataError, "circular"):
            run({"dependency": "a"}, defs={"a": {"dependency": "b"}, "b": {"dependency": "a"}})
        with self.assertRaisesRegex(DataError, "unreachable"):
            run(q(1), defs={"unused": q(2)})
        with self.assertRaisesRegex(DataError, "/inputs"):
            run(q(1), {"load": Q})
        with self.assertRaisesRegex(DataError, "/inputs/a~1b~0"):
            run(q(1), {"a/b~": B}, {"a/b~": 1})
        with self.assertRaises(DataError):
            evaluate(encode(program(q(1))), b'{"x":1,"x":2}')

    def test_exact_predicates(self):
        for symbol, expected in (("lt", True), ("le", True), ("eq", False),
                                 ("gt", False), ("ge", False)):
            self.assertIs(run(op(symbol, q(1, 3), q(334, 1000)))["value"], expected)
        self.assertTrue(run(op("eq", b(True), b(True)))["value"])
        self.assertEqual(run(op("abs", q(-2)))["value"], q(2)["literal"])

    def test_limits(self):
        long_name = "é" * 512
        self.assertTrue(run({"parameter": long_name}, {long_name: B}, {long_name: True})["value"])
        with self.assertRaisesRegex(UnsupportedOperation, "token-bytes"):
            run(q(1), {long_name+"x": B})
        expr = b(True)
        for _ in range(31):
            expr = op("not", expr)
        self.assertEqual(run(expr)["nodes"], 32)
        with self.assertRaisesRegex(UnsupportedOperation, "expanded-depth"):
            run(op("not", expr))
        defs = {"0": b(True)}
        for i in range(1, 11):
            ref = {"dependency": str(i-1)}
            defs[str(i)] = op("and", ref, ref)
        root = {"dependency": "10"}
        self.assertEqual(run(root, defs=defs)["nodes"], 4094)
        root = op("not", op("not", root))
        self.assertEqual(run(root, defs=defs)["nodes"], 4096)
        with self.assertRaisesRegex(UnsupportedOperation, "expanded-nodes"):
            run(op("not", root), defs=defs)
