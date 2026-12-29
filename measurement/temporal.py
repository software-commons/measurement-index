"""Exact union of half-open supports within a single declared clock basis."""

from collections import defaultdict
from fractions import Fraction

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render, stable_order
from .expression import fields, name, pointer, require

PROFILE = "measurement/time-support/1"
LIMIT = 4096


def _union_duration(intervals, math):
    def compare(left, right):
        return (math.apply("compare", left[0], right[0]) or
                math.apply("compare", left[1], right[1]))

    merged = []
    for start, end in stable_order(intervals, compare):
        if not merged or math.apply("compare", merged[-1][1], start) < 0:
            merged.append((start, end))
        elif math.apply("compare", merged[-1][1], end) < 0:
            merged[-1] = merged[-1][0], end
    total = Fraction(0)
    for start, end in merged:
        total = math.apply("add", total, math.apply("subtract", end, start))
    return total, merged


def _coverage(intervals, math):
    total, merged = _union_duration(intervals, math)
    span = math.apply("subtract", merged[-1][1], merged[0][0]) if merged else None
    return total, span, [[render(a), render(b)] for a, b in merged]


def coverage(raw, expected_digest):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected time support digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unfamiliar time support profile")
    fields(doc, ("profile", "basis", "events", "missing"), "")
    basis = doc["basis"]
    keys = ("clock", "unit", "scope", "period", "activity", "resource_kind",
            "identity_rule", "effort_rule", "coverage_evidence")
    fields(basis, keys, "/basis")
    for k in keys:
        name(basis[k], pointer("/basis", k))
    events, missing = doc["events"], doc["missing"]
    require(type(events) is list and type(missing) is dict, "", "invalid support tables")
    if len(events) + len(missing) > LIMIT:
        raise UnsupportedOperation("support count")
    for key in sorted(missing):
        name(key, "/missing")
        name(missing[key], pointer("/missing", key))
    math = Arithmetic()
    seen = {}
    resources = defaultdict(list)
    all_intervals = []
    for i, row in enumerate(events):
        path = pointer("/events", i)
        fields(row, ("event", "revision", "resource", "start", "end"), path)
        token = name(row["event"], path)
        require(token not in missing, path, "support also listed as missing")
        revision = name(row["revision"], path)
        resource = name(row["resource"], path)
        start, end = (parse_rational(row[k]) for k in ("start", "end"))
        require(math.apply("compare", start, end) < 0, path, "expected positive duration")
        record = revision, resource, start, end
        if token in seen:
            require(seen[token] == record, path, "conflicting event identity")
            continue
        seen[token] = record
        resources[resource].append((start, end))
        all_intervals.append((start, end))
    occupied, span, support = _coverage(all_intervals, math)
    effort = Fraction(0)
    breakdown = {}
    for resource in sorted(resources):
        subtotal, _, intervals = _coverage(resources[resource], math)
        effort = math.apply("add", effort, subtotal)
        breakdown[resource] = {"duration": render(subtotal), "support": intervals}
    known = {"occupied": render(occupied), "support": support,
             "resources": breakdown, "effort": render(effort)}
    if span is not None:
        known["span"] = render(span)
    return {"record": pin, "basis": basis, "events": len(seen), "missing": missing,
            "status": "insufficient" if missing else "conditional", "known": known}
