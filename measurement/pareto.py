"""Finite guard and Pareto comparisons on a consumer-defined common basis."""

from itertools import combinations

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic
from .expression import STATES, fields, name, pointer, require
from .intervals import interval, relation
from .method import check_ref, consistent_pins

PROFILE = "measurement/pareto/1"
PREMISES = ("roster", "scope", "orientation", "compatibility", "uncertainty", "guards")
SCOPE = ("consumer", "scenario", "roster", "comparison", "uncertainty_rule")
LIMIT = 64


def binding(pin, premise):
    return digest(encode(dict(request=pin, premise=premise)))


def _table(table, path, minimum):
    require(type(table) is dict and len(table) >= minimum, path, "incomplete table")
    if len(table) > LIMIT:
        raise UnsupportedOperation(path + ": count limit")
    return [name(k, path) for k in sorted(table)]


def _pin(ref, path, refs):
    check_ref(ref, path)
    refs.append(ref)


def _axes(doc, refs, math):
    axes = doc["axes"]
    keys = _table(axes, "/axes", 1)
    objectives, guards = {}, {}
    for key in keys:
        axis = axes[key]
        path = pointer("/axes", key)
        require(type(axis) is dict, path, "expected axis")
        extra = ("guard",) if "guard" in axis else ()
        fields(axis, ("measure", "unit", "direction", "preference", *extra), path)
        for k in ("measure", "unit", "direction"):
            _pin(axis[k], path + "/" + k, refs)
        preference = name(axis["preference"], path + "/preference")
        if preference == "constraint-only":
            require(extra, path, "unused axis")
        elif preference in ("minimize", "maximize"):
            objectives[key] = preference
        else:
            raise UnsupportedOperation(path + ": preference")
        if extra:
            guard = axis["guard"]
            fields(guard, ("rule", "allowed"), path + "/guard")
            _pin(guard["rule"], path + "/guard/rule", refs)
            guards[key] = interval(guard["allowed"], path + "/guard/allowed", math)
    require(objectives, "/axes", "at least one objective required")
    return keys, objectives, guards


def _vectors(doc, keys, refs, math):
    rows = doc["alternatives"]
    labels = _table(rows, "/alternatives", 2)
    vectors, identities, hashes = {}, set(), set()
    for label in labels:
        row = rows[label]
        path = pointer("/alternatives", label)
        fields(row, ("subject", "evidence", "values"), path)
        subject = row["subject"]
        _pin(subject, path + "/subject", refs)
        identity = subject["id"], subject["revision"]
        require(identity not in identities and subject["sha256"] not in hashes,
                path, "repeated alternative")
        identities.add(identity)
        hashes.add(subject["sha256"])
        _pin(row["evidence"], path + "/evidence", refs)
        fields(row["values"], keys, path + "/values")
        vector = vectors[label] = {}
        for key in keys:
            item = row["values"][key]
            loc = pointer(path + "/values", key)
            if type(item) is dict and "status" in item:
                fields(item, ("status", "reason"), loc)
                require(name(item["status"], loc) in STATES, loc, "unknown state")
                name(item["reason"], loc)
                vector[key] = None
            else:
                vector[key] = interval(item, loc, math)
    return vectors


def _order(a, b, preference, math):
    if preference == "maximize":
        a, b = b, a
    if a.lower == a.upper == b.lower == b.upper:
        return "equal"
    for x, y, side in ((a, b, "left"), (b, a, "right")):
        if relation("le", x, y, math) is True:
            return side if relation("lt", x, y, math) is True else side + "-or-equal"
    return "unresolved"


def _pair(left, right, objectives, vectors, math):
    orders = {k: _order(vectors[left][k], vectors[right][k], preference, math)
              for k, preference in objectives.items()}
    states = set(orders.values())
    if states == {"equal"}:
        result = "tie"
    elif {"left", "right"} <= states:
        result = "trade-off"
    else:
        result = "unresolved"
        for side in ("left", "right"):
            if side in states and states <= {"equal", side, side + "-or-equal"}:
                result = side + "-dominates"
    return dict(left=left, right=right, axes=orders, result=result)


def _screen(vectors, guards, math):
    checks, omitted = {}, {}
    for label, vector in vectors.items():
        missing = [k for k, v in vector.items() if v is None]
        tests = checks[label] = {
            k: relation("in-range", vector[k], allowed, math) if vector[k] is not None else None
            for k, allowed in guards.items()}
        if missing or not all(tests.values()):
            reason = "constraint-violation" if False in tests.values() else "incomplete"
            omitted[label] = dict(reason=reason, missing=missing,
                                  failed=[k for k, v in tests.items() if v is False],
                                  unresolved=[k for k, v in tests.items() if v is None])
    return checks, omitted


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected comparison digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown comparison")
    fields(doc, ("profile", "scope", "axes", "alternatives"), "")
    refs, math = [], Arithmetic()
    fields(doc["scope"], SCOPE, "/scope")
    for key in SCOPE:
        _pin(doc["scope"][key], "/scope/" + key, refs)
    keys, objectives, guards = _axes(doc, refs, math)
    vectors = _vectors(doc, keys, refs, math)
    consistent_pins(refs)
    require(type(decisions) is dict, "", "expected host decisions")
    review = {}
    for key in PREMISES:
        status = decisions.get(binding(pin, key), "unresolved")
        require(status in ("supported", "excluded", "unresolved", "conflicting",
                           "unsupported"), key, "invalid review")
        review[key] = status
    result = dict(request=pin, review=review, axes=doc["axes"], alternatives=doc["alternatives"])
    states = set(review.values())
    if "excluded" in states:
        return dict(result, outcome="invalid-comparison")
    if "unsupported" in states:
        return dict(result, outcome="unsupported-interpretation")
    if states != {"supported"}:
        return dict(result, outcome="insufficient-evidence")
    checks, omitted = _screen(vectors, guards, math)
    included = [k for k in vectors if k not in omitted]
    pairs, dominated = [], set()
    for a, b in combinations(included, 2):
        pair = _pair(a, b, objectives, vectors, math)
        pairs.append(pair)
        if pair["result"] == "left-dominates":
            dominated.add(b)
        elif pair["result"] == "right-dominates":
            dominated.add(a)
    result.update(guards=checks, omitted=omitted, included=included, pairs=pairs)
    pending = any(item["reason"] == "incomplete" for item in omitted.values())
    if len(included) < 2:
        if pending:
            return dict(result, outcome="insufficient-evidence", reason="incomplete")
        return dict(result, outcome="invalid-comparison", reason="constraint-violation")
    if any(p["result"] == "unresolved" for p in pairs):
        return dict(result, outcome="insufficient-evidence")
    result["frontier"] = [k for k in included if k not in dominated]
    result["basis"] = "complete-eligible-subset" if omitted else "entire-roster"
    return dict(result, outcome="insufficient-evidence" if pending else "valid-comparison")
