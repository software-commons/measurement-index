"""Conditional quantity typing for pinned, locally resolved scalar programs."""

from dataclasses import dataclass
import re

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import (B, Q, LOGIC, RELATIONS, Compiler, Evaluation, Missing,
                         bind, execute, fields, name, pointer, require)
from .units import UnitSystem, powered, product

PROFILE = "measurement/quantity-method/1"


@dataclass(frozen=True)
class Quantity:
    unit: str
    role: str
    difference: str | None


def check_ref(ref, path):
    fields(ref, ("id", "revision", "sha256"), path)
    name(ref["id"], path)
    require(type(ref["revision"]) is int and 1 <= ref["revision"] <= 2**31 - 1,
            path, "expected positive revision")
    require(type(ref["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", ref["sha256"]),
            path, "expected record digest")


def consistent_pins(refs):
    """Check already parsed, fully qualified references within a request."""
    pins = {}
    for ref in refs:
        key = ref["id"], ref["revision"]
        require(pins.setdefault(key, ref["sha256"]) == ref["sha256"], "/pins",
                "conflicting identity digest")


def quantity_types(table, system):
    require(type(table) is dict, "/types", "expected quantity type map")
    if len(table) > 4096:
        raise UnsupportedOperation("/types: type-count")
    types = {}
    for key in sorted(table):
        path = pointer("/types", name(key, "/types"))
        require(key not in (Q, B), path, "reserved scalar type")
        item = table[key]
        require(type(item) is dict and "role" in item, path, "missing role")
        role = name(item["role"], path)
        if role not in ("level", "difference", "amount"):
            raise UnsupportedOperation(f"{path}: unsupported quantity role")
        keys = ("role", "unit", "difference") if role == "level" else ("role", "unit")
        fields(item, keys, path)
        unit = name(item["unit"], path)
        require(unit in system.units, path, "unknown unit")
        require(role != "amount" or system.units[unit].origin == "absolute", path,
                "a multiplicative amount needs a common zero")
        types[key] = Quantity(unit, role, item.get("difference"))
    for key, info in types.items():
        if info.role == "level":
            path = pointer("/types", key)
            delta = types.get(name(info.difference, path))
            require(delta and delta.role == "difference" and delta.unit == info.unit,
                    path, "expected corresponding difference in the same unit")
    return types


class Method:
    def __init__(self, method_bytes, expected, system_bytes):
        doc = parse(method_bytes)
        self.pin = digest(encode(doc))
        require(self.pin == expected, "/method", "method digest mismatch")
        require(type(doc) is dict and "profile" in doc, "", "missing profile")
        if name(doc["profile"], "/profile") != PROFILE:
            raise UnsupportedOperation("/profile: unknown method profile")
        fields(doc, ("profile", "system", "types", "parameters", "program", "rules", "output"), "")
        self.system = UnitSystem(system_bytes)
        require(doc["system"] == self.system.pin, "/system", "unit system digest mismatch")
        self.types = quantity_types(doc["types"], self.system)
        self.program = Compiler(doc["program"])
        params = doc["parameters"]
        fields(params, sorted(self.program.parameters), "/parameters")
        self.parameters = {}
        for key in sorted(params):
            path = pointer("/parameters", key)
            item = params[key]
            require(type(item) is dict and "type" in item, path, "expected input type")
            kind = name(item["type"], path)
            if kind in self.types:
                fields(item, ("type", "source"), path)
                source = name(item["source"], path)
                target = self.types[kind]
                origin = self.system.units.get(source)
                require(origin and origin.compatible(self.system.units[target.unit]),
                        path, "incompatible parameter units")
                require(target.role != "amount" or origin.origin == "absolute",
                        path, "shifted input cannot supply an amount")
            else:
                fields(item, ("type",), path)
                require(kind in (Q, B), path, "undeclared type")
            require(self.program.parameters[key] == (B if kind == B else Q), path,
                    "scalar projection mismatch")
            self.parameters[key] = kind
        self.rules = doc["rules"]
        require(type(self.rules) is dict, "/rules", "expected operation rules")
        self.visited = set()
        self.factors = {}
        self.static = Arithmetic()
        self.output = self.infer(self.program.root)
        require(self.visited == self.rules.keys(), "/rules", "unused operation rule")
        consistent_pins(rule["evidence"] for rule in self.rules.values())
        require(doc["output"] == self.output, "/output", "incorrect method result type")
        self.document = doc

    def dimensions(self, key):
        if key == Q:
            return {}
        unit = self.system.units[self.types[key].unit]
        return {axis: render(value) for axis, value in unit.dimensions}

    def infer(self, node):
        op, path = node.op, node.path
        if op == "literal":
            return node.kind
        if op == "parameter":
            return self.parameters[node.value]
        children = tuple(self.infer(child) for child in node.args)
        if op == "dependency":
            return children[0]
        rule = self.rules.get(path)
        require(type(rule) is dict, path, "missing operation rule")
        self.visited.add(path)
        compound = op in ("multiply", "divide", "power") and any(k in self.types for k in children)
        keys = ("output", "evidence", "factor") if compound else ("output", "evidence")
        fields(rule, keys, path)
        check_ref(rule["evidence"], path)
        out = name(rule["output"], path)
        require(out in self.types or out in (Q, B), path, "undeclared result")
        left = children[0]
        if op == "if":
            require(children[1] == children[2] == out, path, "different conditional branches")
        elif op in LOGIC:
            require(out == B, path, "expected boolean")
        elif op in RELATIONS:
            require(left == children[1] and out == B, path, "incompatible comparison")
        elif compound:
            self.compound(node, children, out, rule)
        elif left == Q:
            require(all(k == Q for k in children) and out == Q, path, "scalar coercion")
        else:
            self.additive(node, children, out)
        return out

    def additive(self, node, children, out):
        left = children[0]
        info = self.types[left]
        if node.op == "abs":
            valid = info.role != "level" and out == left
        elif node.op in ("add", "subtract"):
            right = children[1]
            if info.role == "level":
                valid = ((right == info.difference and out == left)
                         or (node.op == "subtract" and right == left and out == info.difference))
            elif right in self.types and self.types[right].role == "level":
                valid = (node.op == "add" and left == self.types[right].difference and out == right)
            else:
                valid = left == right == out
        else:
            valid = False
        require(valid, node.path, "inadmissible additive signature")

    def compound(self, node, children, out, rule):
        left, right = children
        path = node.path
        require(out in self.types and self.types[out].role != "level", path,
                "derived quantity type required")
        require(all(k == Q or self.types[k].role != "level" for k in children),
                path, "coordinate level in product")
        if node.op == "power":
            dim = powered(self.dimensions(left), render(node.args[1].value), arithmetic=self.static)
        else:
            dim = product(self.dimensions(left), self.dimensions(right),
                          divide=node.op == "divide", arithmetic=self.static)
        require(dim == self.dimensions(out), path, "derived dimension mismatch")
        factor = parse_rational(rule["factor"])
        require(factor > 0, path, "positive unit factor required")
        if (node.op == "multiply" and Q in children) or (node.op == "divide" and right == Q):
            require(out == (right if left == Q else left) and factor == 1,
                    path, "scalar rescaling must preserve type and unit")
        if node.op == "power" and node.args[1].value == 1:
            require(out == left and factor == 1, path, "identity power must preserve type and unit")
        self.factors[path] = factor


class QuantityEvaluation(Evaluation):
    def __init__(self, method, inputs):
        self.method = method
        self.conversions = []
        fields(inputs, sorted(method.parameters), "/inputs")
        values = {}
        for key, kind in method.parameters.items():
            path = pointer("/inputs", key)
            item = inputs[key]
            if kind in method.types:
                fields(item, ("type", "unit", "value"), path)
                expected = method.document["parameters"][key]
                require(item["type"] == kind and item["unit"] == expected["source"],
                        path, "input type or unit mismatch")
                values[key] = item["value"]
            else:
                values[key] = item
        super().__init__(bind(method.program.parameters, values))

    def visit(self, node):
        value = super().visit(node)
        if isinstance(value, Missing):
            return value
        if node.op == "parameter":
            key = node.value
            kind = self.method.parameters[key]
            if kind in self.method.types:
                info = self.method.types[kind]
                source = self.method.document["parameters"][key]["source"]
                role = "difference" if info.role == "difference" else "level"
                converted = self.method.system.convert(render(value), source, info.unit,
                                                       role, arithmetic=self.arithmetic)
                self.conversions.append(dict(converted, path=node.path, parameter=key,
                                             semantic_type=kind, declared_role=info.role))
                if converted["status"] != "known":
                    missing = Missing("unavailable", converted["reason"], node.path)
                    self.gaps.append(missing)
                    return missing
                return parse_rational(converted["value"])
        if node.path in self.method.factors:
            return self.arithmetic.apply("multiply", value, self.method.factors[node.path])
        return value


def derive(method_bytes, expected, system_bytes, input_bytes):
    """Check pinned local types. External evidence resolution remains a separate gate."""
    method = Method(method_bytes, expected, system_bytes)
    inputs = parse(input_bytes)
    execution = QuantityEvaluation(method, inputs)
    report = execute(method.program, execution, method.document, inputs)
    result = method.types.get(method.output)
    evidence = {path: rule["evidence"] for path, rule in method.rules.items()}
    return dict(report, authority="conditional", evidence_status="unverified",
                bindings=evidence, system=method.system.pin, conversions=execution.conversions,
                output=method.output, unit=result.unit if result else None,
                role=result.role if result else None)
