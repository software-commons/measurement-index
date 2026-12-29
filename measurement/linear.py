"""Named coordinates and typed linear operations on deviations."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, pointer, require
from .method import check_ref
from .units import ZERO, UnitSystem

LIMIT = 64
PROFILE = "measurement/linear/1"


def _axes(data, system, path):
    require(type(data) is dict and data, path, "expected nonempty axis table")
    if len(data) > LIMIT:
        raise UnsupportedOperation(f"{path}: axis count")
    axes = {}
    for label in sorted(data):
        unit = name(data[label], pointer(path, label))
        require(unit in system.units, path, "unknown coordinate unit")
        axes[name(label, path)] = unit
    return axes


def _matrix(table, rows, cols, path, gaps):
    fields(table, rows, path)
    result = []
    for row in rows:
        base = pointer(path, row)
        fields(table[row], cols, base)
        values = []
        for col in cols:
            cell = table[row][col]
            loc = pointer(base, col)
            require(type(cell) is dict, loc, "expected entry")
            if "missing" in cell:
                fields(cell, ("missing",), loc)
                gaps[loc] = name(cell["missing"], loc)
                values.append(None)
            else:
                fields(cell, ("units", "value"), loc)
                require(cell["units"] == [rows[row], cols[col]], loc, "wrong coordinate units")
                values.append(parse_rational(cell["value"]))
        result.append(values)
    return result


def _dot(a, b, math):
    total = ZERO
    for x, y in zip(a, b, strict=True):
        total = math.apply("add", total, math.apply("multiply", x, y))
    return total


def _vector(doc, axes, path, gaps):
    fields(doc, axes, path)
    result = {}
    for key, unit in axes.items():
        entry = doc[key]
        loc = pointer(path, key)
        require(type(entry) is dict, loc, "expected coordinate")
        if "missing" in entry:
            fields(entry, ("missing",), loc)
            gaps[loc] = name(entry["missing"], loc)
            result[key] = None
        else:
            fields(entry, ("unit", "value"), loc)
            require(entry["unit"] == unit, loc, "coordinate unit mismatch")
            result[key] = parse_rational(entry["value"])
    return result


def _item(unit, number):
    return {"unit": unit, "value": render(number)}


def calculate(raw, expected_digest, system_bytes):
    """Resolve every label by identity, never by physical field order."""
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected linear request digest")
    require(type(doc) is dict and "profile" in doc and "op" in doc, "", "missing header")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unfamiliar linear profile")
    op = name(doc["op"], "/op")
    extra = {"component": ("vector", "key"), "zip": ("left", "right", "combine"),
             "dot": ("left", "vector", "outputs"),
             "matmul": ("left", "right", "outputs", "inputs")}
    if op not in extra:
        raise UnsupportedOperation("/op: unfamiliar linear operation")
    fields(doc, ("profile", "op", "system", "axes", "evidence", *extra[op]), "")
    check_ref(doc["evidence"], "/evidence")
    math = Arithmetic()
    system = UnitSystem(system_bytes, arithmetic=math)
    require(doc["system"] == system.pin, "/system", "wrong unit system")
    axes = _axes(doc["axes"], system, "/axes")
    gaps = {}
    report = dict(request=pin, system=system.pin, op=op, gaps=gaps,
                  evidence=doc["evidence"], evidence_status="unverified")
    if op == "component":
        key = name(doc["key"], "/key")
        require(key in axes, "/key", "unknown component")
        v = _vector(doc["vector"], axes, "/vector", gaps)
        if v[key] is None:
            return dict(report, status="insufficient")
        return dict(report, status="conditional", key=key, result=_item(axes[key], v[key]))
    if op == "zip":
        fn = name(doc["combine"], "/combine")
        if fn not in ("add", "subtract"):
            raise UnsupportedOperation("/combine: unfamiliar coordinate operation")
        a = _vector(doc["left"], axes, "/left", gaps)
        b = _vector(doc["right"], axes, "/right", gaps)
        if gaps:
            return dict(report, status="insufficient")
        result = {k: _item(axes[k], math.apply(fn, a[k], b[k])) for k in axes}
    else:
        outputs = _axes(doc["outputs"], system, "/outputs")
        left = _matrix(doc["left"], outputs, axes, "/left", gaps)
        if op == "dot":
            require(len(outputs) == 1, "/outputs", "expected a single covector")
            v = _vector(doc["vector"], axes, "/vector", gaps)
            if gaps:
                return dict(report, status="insufficient")
            key, = outputs
            result = {key: _item(outputs[key], _dot(left[0], v.values(), math))}
        else:
            inputs = _axes(doc["inputs"], system, "/inputs")
            right = _matrix(doc["right"], axes, inputs, "/right", gaps)
            if gaps:
                return dict(report, status="insufficient")
            columns = list(zip(*right, strict=True))
            result = {out: {src: dict(units=[outputs[out], inputs[src]],
                                      value=render(_dot(row, col, math)))
                            for src, col in zip(inputs, columns, strict=True)}
                      for out, row in zip(outputs, left, strict=True)}
    return dict(report, status="conditional", result=result)
