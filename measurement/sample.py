"""Finite univariate summaries with explicit membership and exact rank conventions."""

from fractions import Fraction

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, pointer, require, STATES
from .method import check_ref
from .units import ONE, ZERO, UnitSystem

PROFILE = "measurement/sample/1"
LIMIT = 65536
OPS = ("count", "sum", "min", "max", "mean", "weighted-mean", "median", "quantile")
ESTIMATORS = ("inverse-empirical", "jump-average", "linear-end-knots")


def _ordered(pairs, math):
    """Fixed merge schedule. Input IDs already sorted. Equal values keep ID order."""
    width = 1
    n = len(pairs)
    while width < n:
        merged = []
        for start in range(0, n, width * 2):
            i = start
            mid = j = min(start + width, n)
            end = min(start + 2*width, n)
            while i < mid and j < end:
                if math.apply("compare", pairs[i][0], pairs[j][0]) <= 0:
                    merged.append(pairs[i])
                    i += 1
                else:
                    merged.append(pairs[j])
                    j += 1
            merged.extend(pairs[i:mid])
            merged.extend(pairs[j:end])
        pairs = merged
        width *= 2
    return pairs


def _rank(n, p, estimator, math):
    if n == 1 or p == ZERO:
        return 1, 1, ZERO
    if p == ONE:
        return n, n, ZERO
    if estimator == "linear-end-knots":
        h = math.apply("multiply", Fraction(n-1), p)
        lower = h.numerator // h.denominator
        part = math.apply("subtract", h, Fraction(lower))
        return lower + 1, lower + (2 if part else 1), part
    h = math.apply("multiply", Fraction(n), p)
    j, g = divmod(h.numerator, h.denominator)
    if g:
        return j+1, j+1, ZERO
    if estimator == "jump-average":
        return j, j+1, Fraction(1, 2)
    return j, j, ZERO


def _order_result(values, p, estimator, math):
    pairs = _ordered([(v, k) for k, v in values.items()], math)
    a, b, fraction = _rank(len(pairs), p, estimator, math)
    lo, first = pairs[a-1]
    hi, last = pairs[b-1]
    answer = lo
    if fraction and hi != lo:
        gap = math.apply("subtract", hi, lo)
        answer = math.apply("add", lo, math.apply("multiply", gap, fraction))
    return dict(value=render(answer), ranks=[a, b], contributors=[first, last],
                upper_weight=render(fraction), probability=render(p), estimator=estimator)


def _members(eligible):
    require(type(eligible) is list, "/eligible", "expected ID list")
    if len(eligible) > LIMIT:
        raise UnsupportedOperation("/eligible: sample limit")
    ids = {name(k, "/eligible") for k in eligible}
    require(len(ids) == len(eligible), "/eligible", "duplicate opportunity")
    return sorted(ids)


def _read(table, keys, path, gaps, *, weights=False):
    require(type(table) is dict, path, "expected input map")
    require(table.keys() <= set(keys), path, "ineligible contribution")
    result = {}
    for k in keys:
        loc = pointer(path, k)
        if k not in table:
            gaps[loc] = dict(status="unobserved", reason="missing entry")
            continue
        entry = table[k]
        if type(entry) is dict and "status" in entry:
            fields(entry, ("status", "reason"), loc)
            require(name(entry["status"], loc) in STATES, loc, "unknown status")
            name(entry["reason"], loc)
            gaps[loc] = entry
        else:
            x = parse_rational(entry)
            require(not weights or x >= ZERO, loc, "negative weight")
            result[k] = x
    return result


def summarize(raw, expected_digest, system_bytes=None):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected sample digest")
    require(type(doc) is dict and "profile" in doc and "op" in doc, "", "missing header")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown sample profile")
    op = name(doc["op"], "/op")
    if op not in OPS:
        raise UnsupportedOperation("/op: unfamiliar summary")
    base = ("profile", "op", "eligible", "closed", "frame", "method")
    keys = _members(doc.get("eligible"))
    extra = () if op == "count" else ("values", "system", "unit", "scale", "grain")
    if op == "weighted-mean":
        extra += ("weights", "weighting", "weight_kind")
    if op == "sum":
        extra += ("additivity",)
    if op == "quantile":
        extra += ("estimator", "probability")
    fields(doc, (*base, *extra), "")
    require(type(doc["closed"]) is bool, "/closed", "expected boolean")
    for key in ("frame", "method"):
        check_ref(doc[key], "/" + key)
    gaps = {}
    report = dict(request=pin, op=op, listed=len(keys), closed=doc["closed"], gaps=gaps,
                  evidence_status="unverified")
    if op == "count":
        if not doc["closed"]:
            return dict(report, status="insufficient")
        return dict(report, status="conditional", value=render(Fraction(len(keys))))
    math = Arithmetic()
    require(system_bytes is not None, "/system", "unit system required")
    system = UnitSystem(system_bytes, arithmetic=math)
    require(doc["system"] == system.pin, "/system", "wrong system")
    unit = name(doc["unit"], "/unit")
    require(unit in system.units, "/unit", "unknown unit")
    scale = name(doc["scale"], "/scale")
    if scale not in ("ordinal-code", "interval", "ratio"):
        raise UnsupportedOperation("/scale: unsupported scale")
    if scale == "ratio":
        require(system.units[unit].origin == "absolute", "/unit", "shifted ratio unit")
    grain = name(doc["grain"], "/grain")
    if grain not in ("individual", "group-mean"):
        raise UnsupportedOperation("/grain: raw observations or means required")
    require(grain == "individual" or op == "weighted-mean", "/grain",
            "group means require explicit weights")
    report.update(unit=unit, grain=grain, scale=scale)
    estimator, p = "jump-average", Fraction(1, 2)
    if op == "quantile":
        estimator = name(doc["estimator"], "/estimator")
        if estimator not in ESTIMATORS:
            raise UnsupportedOperation("/estimator: unsupported quantile convention")
        p = parse_rational(doc["probability"])
        require(ZERO <= p <= ONE, "/probability", "outside unit interval")
    require(scale != "ordinal-code" or op in ("min", "max") or
            (op == "quantile" and estimator == "inverse-empirical"),
            "/scale", "ordinal codes permit selection only")
    require(op != "sum" or scale == "ratio", "/scale", "sum needs additive amounts")
    if op == "sum":
        check_ref(doc["additivity"], "/additivity")
    values = _read(doc["values"], keys, "/values", gaps)
    if op == "weighted-mean":
        check_ref(doc["weighting"], "/weighting")
        if 2 * len(keys) > LIMIT:
            raise UnsupportedOperation("/weights: sample scalar limit")
        weights = _read(doc["weights"], keys, "/weights", gaps, weights=True)
        kind = name(doc["weight_kind"], "/weight_kind")
        if kind not in ("group-size", "relative"):
            raise UnsupportedOperation("/weight_kind: unsupported weight semantics")
        require(kind != "group-size" or grain == "group-mean", "/weight_kind",
                "group sizes require group means")
        if kind == "group-size":
            require(all(w > ZERO and w.denominator == 1 for w in weights.values()),
                    "/weights", "expected positive integer group sizes")
        report["weight_kind"] = kind
    if gaps or not doc["closed"]:
        return dict(report, status="insufficient")
    if not keys and op != "sum":
        return dict(report, status="undefined", reason="empty sample")
    if op in ("median", "quantile"):
        return dict(report, status="conditional", **_order_result(values, p, estimator, math))
    if op in ("min", "max"):
        chosen = keys[0]
        for k in keys[1:]:
            comparison = math.apply("compare", values[k], values[chosen])
            if comparison == (1 if op == "max" else -1):
                chosen = k
        return dict(report, status="conditional", contributor=chosen, value=render(values[chosen]))
    total, mass = ZERO, ZERO
    for k, x in values.items():
        if op == "weighted-mean":
            mass = math.apply("add", mass, weights[k])
            x = math.apply("multiply", x, weights[k])
        total = math.apply("add", total, x)
    if op == "mean":
        mass = Fraction(len(keys))
    if op != "sum":
        report.update(numerator=render(total), denominator=render(mass))
        if not mass:
            return dict(report, status="undefined", reason="zero total weight")
        total = math.apply("divide", total, mass)
    return dict(report, status="conditional", value=render(total))
