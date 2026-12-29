"""Finite population algebra over pinned opportunity and observation records."""

from fractions import Fraction

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import render
from .expression import fields, name, pointer, require

PROFILE = "measurement/population/1"
ROLES = ("assignment", "sampling", "inference", "cluster", "replication")
LIMIT = 4096


def table(data, path):
    require(type(data) is dict, path, "expected object")
    if len(data) > LIMIT:
        raise UnsupportedOperation(f"{path}: table limit")
    for key in sorted(data):
        yield name(key, path), data[key], pointer(path, key)


def members(data, path, universe):
    require(type(data) is list, path, "expected array")
    if len(data) > LIMIT:
        raise UnsupportedOperation(f"{path}: member limit")
    ids = {name(item, path) for item in data}
    require(len(data) == len(ids), path, "duplicate member")
    require(ids <= universe, path, "unknown member")
    return ids


def resolve(definitions, universe):
    # Ordered declarations make cycles and forward references impossible.
    require(type(definitions) is list, "/sets", "expected array")
    if len(definitions) > LIMIT:
        raise UnsupportedOperation("/sets: declaration limit")
    sets = {"universe": (universe, set())}
    budget = 65536
    for i, item in enumerate(definitions):
        path = pointer("/sets", i)
        require(type(item) is dict and "op" in item, path, "missing operation")
        op = name(item["op"], path)
        base = ("id", "rule", "op")
        if op == "predicate":
            fields(item, (*base, "included", "excluded", "pending"), path)
            inside, outside, pending = (
                members(item[k], pointer(path, k), universe)
                for k in ("included", "excluded", "pending")
            )
            require(len(inside) + len(outside) + len(pending) == len(universe)
                    and inside | outside | pending == universe, path, "not a partition")
        elif op in ("union", "intersection", "difference"):
            fields(item, (*base, "left", "right"), path)
            left, right = (name(item[k], path) for k in ("left", "right"))
            require(left in sets and right in sets, path, "unresolved reference")
            a, u = sets[left]
            b, v = sets[right]
            # Bound possible memberships without assuming independence.
            if op == "union":
                inside, possible = a | b, a | b | u | v
            elif op == "intersection":
                inside, possible = a & b, (a | u) & (b | v)
            else:
                inside, possible = a - b - v, (a | u) - b
            pending = possible - inside
        else:
            raise UnsupportedOperation(f"{path}: unknown set operation")
        key = name(item["id"], path)
        require(key not in sets, path, "redefined set")
        name(item["rule"], path)
        budget -= len(inside) + len(pending)
        if budget < 0:
            raise UnsupportedOperation("/sets: membership limit")
        sets[key] = inside, pending
    return sets


def proportion(item, path, sets, closed):
    fields(item, ("numerator", "denominator", "estimand"), path)
    name(item["estimand"], path)
    n, d = (name(item[k], path) for k in ("numerator", "denominator"))
    require(n in sets and d in sets, path, "unknown population")
    a, u = sets[n]
    b, v = sets[d]
    require(not (a - b - v), path, "numerator outside denominator")
    out = {**item, "included_counts": [len(a), len(b)], "pending_count": len(u | v)}
    if u or v or not closed:
        return dict(out, status="insufficient")
    if not b:
        return dict(out, status="undefined")
    return dict(out, status="conditional", value=render(Fraction(len(a), len(b))))


def account(raw, expected_digest):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected population digest")
    require(type(doc) is dict and "profile" in doc, "", "missing population profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unfamiliar population profile")
    fields(doc, ("profile", "frame", "closure", "opportunities", "observations",
                 "sets", "proportions"), "")
    name(doc["frame"], "/frame")
    closure = doc["closure"]
    fields(closure, ("closed", "basis"), "/closure")
    require(type(closure["closed"]) is bool, "/closure", "expected boolean")
    name(closure["basis"], "/closure")
    units = {role: set() for role in ROLES}
    for _, row, path in table(doc["opportunities"], "/opportunities"):
        fields(row, ROLES, path)
        for role in ROLES:
            units[role].add(name(row[role], pointer(path, role)))
    universe = set(doc["opportunities"])
    observed = set()
    for _, row, path in table(doc["observations"], "/observations"):
        fields(row, ("opportunity", "repeat", "event"), path)
        key = name(row["opportunity"], path)
        require(key in universe, path, "unknown opportunity")
        name(row["repeat"], path)
        name(row["event"], path)
        observed.add(key)
    sets = resolve(doc["sets"], universe)
    ratios = {key: proportion(item, path, sets, closure["closed"])
              for key, item, path in table(doc["proportions"], "/proportions")}
    return {"population": pin, "frame": doc["frame"], "closure": closure,
            "rows": len(doc["observations"]), "observed_opportunities": len(observed),
            "distinct_labels": {k: len(v) for k, v in units.items()},
            "independence": "unresolved",
            "sets": {k: {"included": sorted(a), "pending": sorted(u)}
                     for k, (a, u) in sets.items()}, "proportions": ratios}
