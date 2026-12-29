"""Exact all-pairs assessment under a supplied difference-uncertainty rule."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .covariance import _validate
from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, pointer, require
from .linear import _axes, _matrix, _vector
from .method import check_ref, consistent_pins
from .units import ZERO, UnitSystem

PROFILE = "measurement/pairwise-agreement/1"
PINS = ("measurand", "reference", "traceability", "model", "covariance_basis", "factor_basis")


def assess(raw, expected_digest, system_bytes):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected agreement digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown agreement profile")
    fields(doc, ("profile", "system", "basis", "axes", "values", "covariance", "factor"), "")
    math = Arithmetic()
    system = UnitSystem(system_bytes, arithmetic=math)
    require(doc["system"] == system.pin, "/system", "unexpected unit system")
    basis = doc["basis"]
    fields(basis, PINS, "/basis")
    for key in PINS:
        check_ref(basis[key], pointer("/basis", key))
    consistent_pins(basis.values())
    factor = parse_rational(doc["factor"])
    require(factor > ZERO, "/factor", "expected positive multiple")
    axes = _axes(doc["axes"], system, "/axes")
    require(len(axes) >= 2 and len(set(axes.values())) == 1, "/axes",
            "need distinct results in one aligned unit")
    gaps = {}
    values = _vector(doc["values"], axes, "/values", gaps)
    matrix = _matrix(doc["covariance"], axes, axes, "/covariance", gaps)
    _validate(matrix, math)
    report = dict(request=pin, system=system.pin, basis=basis, axes=axes, factor=doc["factor"],
                  gaps=gaps, evidence_status="unverified")
    if gaps:
        return dict(report, status="insufficient")
    apply = math.apply
    square = apply("multiply", factor, factor)
    pairs = []
    for i, left in enumerate(axes):
        for j, right in enumerate(axes):
            if j >= i:
                break
            difference = apply("subtract", values[left], values[right])
            variance = apply("subtract", apply("add", matrix[i][i], matrix[j][j]),
                             apply("add", matrix[i][j], matrix[j][i]))
            require(variance >= ZERO, "/covariance", "negative difference variance")
            observed = apply("multiply", difference, difference)
            limit = apply("multiply", square, variance)
            sign = apply("compare", observed, limit)
            pairs.append(dict(left=left, right=right, squared_difference=render(observed),
                              variance=render(variance), squared_limit=render(limit),
                              boundary=sign == 0, meets=sign < 0))
    return dict(report, status="conditional", pairs=pairs, meets=all(r["meets"] for r in pairs))
