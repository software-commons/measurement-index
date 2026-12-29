"""Conditional propagation for explicit linear maps of real coordinate deviations."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, pointer, require
from .method import check_ref
from .units import ZERO, UnitSystem

PROFILE = "measurement/linear-covariance/1"
LIMIT = 64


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


def _validate(matrix, math):
    n = len(matrix)
    incomplete = False
    for i in range(n):
        for j in range(i + 1):
            x = matrix[i][j]
            require(x == matrix[j][i], "/covariance", "asymmetric values or availability")
            if x is None:
                incomplete = True
            elif i == j:
                require(x >= ZERO, "/covariance", "negative variance")
            elif x:
                require(matrix[i][i] != ZERO and matrix[j][j] != ZERO,
                        "/covariance", "nonzero coupling to zero variance")
    if incomplete:
        for i in range(n):
            for j in range(i):
                a, b, c = matrix[i][i], matrix[j][j], matrix[i][j]
                if None not in (a, b, c):
                    require(math.apply("multiply", a, b) >= math.apply("multiply", c, c),
                            "/covariance", "impossible covariance pair")
        return
    # Successive exact Schur complements. A zero pivot requires a zero row.
    a = [row[:] for row in matrix]
    for k in range(n):
        pivot = a[k][k]
        require(pivot >= ZERO, "/covariance", "negative pivot")
        if not pivot:
            require(not any(a[k][k+1:]), "/covariance", "nonzero coupling at zero pivot")
            continue
        for i in range(k+1, n):
            if a[k][i]:
                factor = math.apply("divide", a[k][i], pivot)
                for j in range(i, n):
                    delta = math.apply("multiply", factor, a[k][j])
                    a[i][j] = math.apply("subtract", a[i][j], delta)


def _dot(a, b, math):
    total = ZERO
    for x, y in zip(a, b, strict=True):
        total = math.apply("add", total, math.apply("multiply", x, y))
    return total


def propagate(raw, expected_digest, system_bytes):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected model digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unfamiliar covariance profile")
    keys = ("profile", "system", "inputs", "outputs", "covariance", "linear",
            "model_evidence", "covariance_evidence")
    fields(doc, keys, "")
    math = Arithmetic()
    system = UnitSystem(system_bytes, arithmetic=math)
    require(doc["system"] == system.pin, "/system", "unexpected unit system")
    for key in ("model_evidence", "covariance_evidence"):
        check_ref(doc[key], pointer("", key))
    inputs = _axes(doc["inputs"], system, "/inputs")
    outputs = _axes(doc["outputs"], system, "/outputs")
    gaps = {}
    u = _matrix(doc["covariance"], inputs, inputs, "/covariance", gaps)
    c = _matrix(doc["linear"], outputs, inputs, "/linear", gaps)
    _validate(u, math)
    report = {"model": pin, "system": system.pin, "outputs": outputs,
              "evidence_status": "unverified", "gaps": gaps}
    if gaps:
        return dict(report, status="insufficient")
    # Symmetric U allows rows in place of columns. Only compute one output triangle.
    result = {key: {} for key in outputs}
    for i, key in enumerate(outputs):
        row = [_dot(c[i], col, math) for col in u]
        for j, other in enumerate(outputs):
            if j > i:
                break
            value = _dot(row, c[j], math)
            for a, b in ((key, other), (other, key)):
                result[a][b] = {"units": [outputs[a], outputs[b]], "value": render(value)}
    return dict(report, status="conditional", covariance=result)
