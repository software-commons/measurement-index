"""Conditional propagation for explicit linear maps of real coordinate deviations."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, render
from .expression import fields, name, pointer, require
from .linear import _axes, _dot, _matrix
from .method import check_ref, consistent_pins
from .units import ZERO, UnitSystem

PROFILE = "measurement/linear-covariance/1"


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
                    product = math.apply("multiply", a, b)
                    square = math.apply("multiply", c, c)
                    require(math.apply("compare", product, square) >= 0,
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
    consistent_pins((doc["model_evidence"], doc["covariance_evidence"]))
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
