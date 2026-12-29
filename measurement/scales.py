"""Structural invariants for changes of representation on declared domains."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, require
from .units import ZERO, ONE

PROFILE = "measurement/scale-change/1"
LIMIT = 4096


def validate_header(doc, expected_digest):
    pin = digest(encode(doc))
    require(expected_digest == pin, "/change", "unexpected change digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unfamiliar scale profile")
    return {"change": pin, "authority": "conditional"}


def affine(raw, expected_digest, *, arithmetic=None):
    """Check a change of coordinates, without inferring which scale governs a variable."""
    doc = parse(raw)
    report = validate_header(doc, expected_digest)
    fields(doc, ("profile", "scale", "domain", "factor", "offset"), "")
    scale = name(doc["scale"], "/scale")
    if scale not in ("interval", "ratio", "absolute", "ordinal"):
        raise UnsupportedOperation("/scale: unsupported affine family")
    a, b = parse_rational(doc["factor"]), parse_rational(doc["offset"])
    domain = doc["domain"]
    require(type(domain) is dict and "kind" in domain, "/domain", "missing domain")
    kind = name(domain["kind"], "/domain/kind")
    if kind not in ("real", "positive-real", "positive-set"):
        raise UnsupportedOperation("/domain: unknown domain")
    points = []
    if kind == "positive-set":
        fields(domain, ("kind", "values"), "/domain")
        values = domain["values"]
        require(type(values) is list and values, "/domain/values", "nonempty set required")
        if len(values) > 65536:
            raise UnsupportedOperation("/domain/values: sample-limit")
        points = [parse_rational(item) for item in values]
        require(all(x > ZERO for x in points), "/domain/values", "nonpositive input")
        pairs = {(x.numerator, x.denominator) for x in points}
        require(len(points) == len(pairs), "/domain/values", "duplicate point")
    else:
        fields(domain, ("kind",), "/domain")
    calc = arithmetic or Arithmetic()
    report.update(scale=scale, domain=kind, checked=len(points))
    failures = []
    if a <= ZERO:
        failures.append("not-increasing")
    if scale in ("ratio", "absolute") and b != ZERO:
        failures.append("origin-changed")
    if scale == "absolute" and a != ONE:
        failures.append("unit-changed")
    if kind == "positive-real" and a > ZERO and b < ZERO:
        failures.append("positive-domain-violation")
        # At -b/a the image is zero. The argument does not depend on sampled values.
    bad = []
    for i, x in enumerate(points):
        y = calc.apply("add", calc.apply("multiply", a, x), b)
        if y <= ZERO:
            bad.append(i)
    if bad:
        failures.append("nonpositive-image")
    return dict(report, admissible=not failures, reasons=failures, failed_indices=bad)


def labels(values, path):
    require(type(values) is list and values, path, "expected nonempty label list")
    if len(values) > LIMIT:
        raise UnsupportedOperation(f"{path}: label-count")
    for value in values:
        name(value, path)
    require(len(set(values)) == len(values), path, "duplicate label")
    return {label: i for i, label in enumerate(values)}


def closure(positions, pairs, path):
    """Compute reachability for a finite strict partial order encoded by generating pairs."""
    require(type(pairs) is list, path, "expected relation list")
    if len(pairs) > 65536:
        raise UnsupportedOperation(f"{path}: relation-count")
    count = len(positions)
    outgoing = [set() for _ in range(count)]
    incoming = [0] * count
    for pair in pairs:
        require(type(pair) is list and len(pair) == 2, path, "expected pair")
        require(all(name(label, path) in positions for label in pair), path, "unknown endpoint")
        x, y = (positions[label] for label in pair)
        require(y not in outgoing[x], path, "duplicate edge")
        outgoing[x].add(y)
        incoming[y] += 1
    order = [i for i in range(count) if incoming[i] == 0]
    for i in order:
        for j in sorted(outgoing[i]):
            incoming[j] -= 1
            if incoming[j] == 0:
                order.append(j)
    require(len(order) == count, path, "cyclic strict order")
    reached = [0] * count
    for i in reversed(order):
        for j in outgoing[i]:
            reached[i] |= (1 << j) | reached[j]
    return reached


def recoding(raw, expected_digest):
    """Check a total finite bijection. Every supplied order is exhaustive."""
    doc = parse(raw)
    report = validate_header(doc, expected_digest)
    require("scale" in doc, "/scale", "missing family")
    scale = name(doc["scale"], "/scale")
    if scale not in ("nominal", "ordinal", "cyclic", "partial"):
        raise UnsupportedOperation("/scale: unsupported finite family")
    keys = ("profile", "scale", "source", "target", "map")
    if scale == "partial":
        keys += ("source_order", "target_order")
    fields(doc, keys, "")
    source = labels(doc["source"], "/source")
    target = labels(doc["target"], "/target")
    mapping = doc["map"]
    fields(mapping, sorted(source), "/map")
    mapped = [name(mapping[key], "/map") for key in source]
    require(all(item in target for item in mapped), "/map", "undeclared target")
    report.update(scale=scale, domain="finite", checked=len(source))
    if scale == "partial":
        before = closure(source, doc["source_order"], "/source_order")
        closure(target, doc["target_order"], "/target_order")
    if len(source) != len(target) or set(mapped) != set(target):
        return dict(report, admissible=False, reasons=["not-bijective"])
    reasons = []
    indices = [target[x] for x in mapped]
    if scale == "ordinal" and indices != list(range(len(source))):
        reasons.append("order-changed")
    if scale == "cyclic" and any(v != (i + indices[0]) % len(source)
                                 for i, v in enumerate(indices)):
        reasons.append("oriented-cycle-changed")
    if scale == "partial":
        # Relabel both vertex sets into source order before comparing closures.
        aligned = {label: i for i, label in enumerate(mapped)}
        if before != closure(aligned, doc["target_order"], "/target_order"):
            reasons.append("comparability-changed")
    return dict(report, admissible=not reasons, reasons=reasons)


def lookup(raw, expected_digest, label):
    report = recoding(raw, expected_digest)
    require(report["admissible"], "/map", "inadmissible recoding")
    mapping = parse(raw)["map"]
    require(name(label, "/label") in mapping, "/label", "unknown source label")
    return dict(report, label=label, value=mapping[label])
