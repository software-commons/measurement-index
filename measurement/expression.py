"""Static checking and deterministic evaluation of the scalar expression profile."""

from dataclasses import dataclass
from fractions import Fraction

from commons_engine import DataError, UnsupportedOperation, digest, encode, parse

from .exact import EXPONENT, Arithmetic, Undefined, parse_rational, render

PROFILE = "measurement/expression-scalar/1"
MAX_DEPTH = 32
MAX_NODES = 4096
MAX_TOKEN_BYTES = 1024
Q, B = "rational", "boolean"
STATES = frozenset(("unknown", "unobserved", "inapplicable", "undefined", "excluded",
                    "failed", "ambiguous", "conflicting", "censored", "unavailable"))
ARITHMETIC = ("add", "subtract", "multiply", "divide", "power", "abs")
RELATIONS = ("eq", "lt", "le", "gt", "ge")
LOGIC = ("not", "and", "or")
ARITY = {op: 2 for op in (*ARITHMETIC, *RELATIONS, *LOGIC)}
ARITY.update({"if": 3, "not": 1, "abs": 1})


def require(condition, path, message):
    if not condition:
        raise DataError(f"{path}: {message}")


def name(value, path):
    require(type(value) is str and value.strip(), path, "expected nonempty identifier")
    if len(value.encode("utf-8")) > MAX_TOKEN_BYTES:
        raise UnsupportedOperation(f"{path}: token-bytes")
    return value


def pointer(base, key):
    return base + "/" + str(key).replace("~", "~0").replace("/", "~1")


def fields(obj, expected, path):
    require(type(obj) is dict and obj.keys() == set(expected), path,
            f"expected exactly {', '.join(expected)}")


def scalar(kind, raw, path):
    if kind == B:
        require(type(raw) is bool, path, "expected boolean")
        return raw
    if kind != Q:
        raise UnsupportedOperation(f"{path}: type {kind}")
    try:
        return parse_rational(raw)
    except DataError as error:
        raise type(error)(f"{path}: {error}") from error


@dataclass(frozen=True)
class Node:
    op: str
    kind: str
    path: str
    args: tuple = ()
    value: object = None


@dataclass(frozen=True)
class Missing:
    status: str
    reason: str
    path: str


class Compiler:
    def __init__(self, document):
        require(type(document) is dict and "profile" in document, "", "missing profile")
        if name(document["profile"], "/profile") != PROFILE:
            raise UnsupportedOperation("/profile: unknown expression profile")
        fields(document, ("profile", "parameters", "definitions", "result"), "")
        self.parameters = document["parameters"]
        self.definitions = document["definitions"]
        for key, table in (("parameters", self.parameters), ("definitions", self.definitions)):
            require(type(table) is dict, "/" + key, "expected object")
            if len(table) > MAX_NODES:
                raise UnsupportedOperation(f"/{key}: declaration-count")
            for k in table:
                name(k, "/" + key)
        for key in sorted(self.parameters):
            path = pointer("/parameters", key)
            if name(self.parameters[key], path) not in (Q, B):
                raise UnsupportedOperation(f"{path}: unsupported parameter type")
        self.count = 0
        self.used = set()
        self.root = self.compile(document["result"], "/result", (), 1)
        require(self.used == self.definitions.keys(), "/definitions", "unreachable declaration")

    def compile(self, obj, path, stack, depth):
        if depth > MAX_DEPTH:
            raise UnsupportedOperation(f"{path}: expanded-depth")
        self.count += 1
        if self.count > MAX_NODES:
            raise UnsupportedOperation(f"{path}: expanded-nodes")
        require(type(obj) is dict, path, "expected expression")
        if "literal" in obj:
            fields(obj, ("literal", "type"), path)
            kind = name(obj["type"], path + "/type")
            return Node("literal", kind, path, value=scalar(kind, obj["literal"], path + "/literal"))
        if "parameter" in obj:
            fields(obj, ("parameter",), path)
            key = name(obj["parameter"], path)
            require(key in self.parameters, path, "undeclared parameter")
            return Node("parameter", self.parameters[key], path, value=key)
        if "dependency" in obj:
            fields(obj, ("dependency",), path)
            key = name(obj["dependency"], path)
            require(key in self.definitions, path, "undeclared dependency")
            require(key not in stack, path, "circular dependency")
            self.used.add(key)
            target = pointer("/definitions", key)
            child = self.compile(self.definitions[key], target, stack + (key,), depth+1)
            return Node("dependency", child.kind, path, (child,), key)
        require("op" in obj, path, "expected operator")
        op = name(obj["op"], path + "/op")
        if op not in ARITY:
            raise UnsupportedOperation(f"{path}: unsupported operator {op}")
        fields(obj, ("op", "args"), path)
        raw = obj["args"]
        require(type(raw) is list, path + "/args", "expected array")
        require(len(raw) == ARITY[op], path, "wrong arity")
        children = tuple(self.compile(arg, pointer(path + "/args", i), stack, depth+1)
                         for i, arg in enumerate(raw))
        kinds = tuple(child.kind for child in children)
        if op == "if":
            require(kinds[0] == B and kinds[1] == kinds[2], path, "inconsistent conditional")
            kind = kinds[1]
        elif op == "eq":
            require(kinds[0] == kinds[1], path, "inconsistent equality operands")
            kind = B
        else:
            expected = B if op in LOGIC else Q
            require(all(x == expected for x in kinds), path, f"expected {expected} operands")
            kind = Q if op in ARITHMETIC else B
        if op == "power":
            exponent = children[1]
            require(exponent.op == "literal" and exponent.value.denominator == 1,
                    path, "power requires a literal integer exponent")
        return Node(op, kind, path, children)


def bind(parameters, values):
    fields(values, sorted(parameters), "/inputs")
    bound = {}
    for key in sorted(parameters):
        path = pointer("/inputs", key)
        raw = values[key]
        if type(raw) is dict and "status" in raw:
            fields(raw, ("status", "reason"), path)
            require(name(raw["status"], path) in STATES, path, "invalid unavailable state")
            bound[key] = Missing(raw["status"], name(raw["reason"], path), path)
        else:
            bound[key] = scalar(parameters[key], raw, path)
    return bound


class Evaluation:
    def __init__(self, bound):
        self.bound = bound
        self.arithmetic = Arithmetic()
        self.visited = []
        self.gaps = []

    def visit(self, node):
        op = node.op
        self.visited.append(node.path)
        if op == "literal":
            return node.value
        if op == "parameter":
            result = self.bound[node.value]
            if isinstance(result, Missing):
                self.gaps.append(result)
            return result
        if op == "dependency":
            return self.visit(node.args[0])
        if op == "if":
            self.arithmetic.charge()
            guard = self.visit(node.args[0])
            if isinstance(guard, Missing):
                return guard
            return self.visit(node.args[1 if guard else 2])
        args = tuple(self.visit(arg) for arg in node.args)
        if op == "power" and abs(args[1].numerator) > EXPONENT:
            self.arithmetic.charge()
            raise UnsupportedOperation(f"{node.path}: power-exponent")
        gap = next((arg for arg in args if isinstance(arg, Missing)), None)
        if gap is not None or op in LOGIC:
            self.arithmetic.charge()
            if op == "and" and any(arg is False for arg in args):
                return False
            if op == "or" and any(arg is True for arg in args):
                return True
            if gap is not None:
                return gap
            return not args[0] if op == "not" else args[0]
        if op == "eq" and node.args[0].kind == B:
            self.arithmetic.charge()
            return args[0] == args[1]
        try:
            if op in RELATIONS:
                sign = self.arithmetic.apply("compare", *args)
                return {"eq": sign == 0, "lt": sign < 0, "le": sign <= 0,
                        "gt": sign > 0, "ge": sign >= 0}[op]
            return self.arithmetic.apply(op, *args)
        except Undefined as error:
            gap = Missing("undefined", str(error), node.path)
            self.gaps.append(gap)
            return gap


def evaluate(document_bytes, input_bytes):
    """Evaluate scalar expressions only. The caller must separately authorize use."""
    document = parse(document_bytes)
    program = Compiler(document)
    inputs = parse(input_bytes)
    execution = Evaluation(bind(program.parameters, inputs))
    return execute(program, execution, document, inputs)


def execute(program, execution, document, inputs):
    """Run an already checked program with its bound evaluator and preserve diagnostics."""
    result = execution.visit(program.root)
    report = {"definition": digest(encode(document)), "inputs": digest(encode(inputs)),
              "type": program.root.kind, "nodes": program.count,
              "steps": execution.arithmetic.used, "visited": execution.visited,
              "gaps": [vars(gap).copy() for gap in execution.gaps]}
    if isinstance(result, Missing):
        return dict(report, status=result.status, reason=result.reason, path=result.path)
    return dict(report, status="known", value=render(result) if isinstance(result, Fraction) else result)
