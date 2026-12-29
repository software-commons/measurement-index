"""Conditional additive accounting on explicit disjoint event allocations."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins
from .units import ZERO, ONE, UnitSystem

PROFILE = "measurement/event-allocation/1"
LIMIT = 4096
ORIGINS = ("measured", "billed", "derived", "modeled", "extrapolated", "counterfactual")


def _size(n, path):
    if n > LIMIT:
        raise UnsupportedOperation(f"{path}: accounting limit")


def _basis(doc, system):
    path = "/basis"
    keys = ("unit", "quantity", "resource", "subject", "period", "meter", "scope", "axis")
    refs = ("identity", "additivity", "allocation", "valuation", "coverage")
    fields(doc, (*keys, *refs, "closed", "permission"), path)
    if name(doc["permission"], path) not in ("additive", "conditions-met", "unknown", "prohibited"):
        raise UnsupportedOperation("/basis/permission: unknown additivity state")
    for k in keys:
        name(doc[k], pointer(path, k))
    for k in refs:
        check_ref(doc[k], pointer(path, k))
    require(type(doc["closed"]) is bool, path, "expected coverage declaration")
    require(doc["unit"] in system.units, path, "unknown unit")
    unit = system.units[doc["unit"]]
    require(unit.kind == doc["quantity"] and unit.origin == "absolute",
            path, "expected amount in declared kind")
    return [doc[k] for k in refs]


def _allocate(events, math):
    require(type(events) is dict, "/events", "expected event map")
    _size(len(events), "/events")
    supports, amounts, owners = {}, {}, {}
    sources, fingerprints = set(), set()
    for token in sorted(events):
        path = pointer("/events", name(token, "/events"))
        event = events[token]
        require(type(event) is dict, path, "expected event")
        value = "missing" if "missing" in event else "amount"
        fields(event, ("source", "origin", "shares", "residual", value), path)
        check_ref(event["source"], pointer(path, "source"))
        source = event["source"]
        require(source["id"] not in sources and source["sha256"] not in fingerprints,
                path, "reused event record")
        sources.add(source["id"])
        fingerprints.add(source["sha256"])
        if name(event["origin"], path) not in ORIGINS:
            raise UnsupportedOperation(f"{path}: unfamiliar origin")
        if value == "missing":
            name(event[value], path)
            amount = None
        else:
            amount = parse_rational(event[value])
        shares = event["shares"]
        require(type(shares) is dict, path, "expected shares")
        _size(len(amounts) + len(shares) + 1, path)
        total = ZERO
        support = set()
        for key in sorted(shares):
            part = shares[key]
            fields(part, ("beneficiary", "fraction"), path)
            name(part["beneficiary"], path)
            share = parse_rational(part["fraction"])
            require(ZERO < share <= ONE, path, "expected positive share")
            total = math.apply("add", total, share)
            support.add(name(key, path))
        residual = event["residual"]
        fields(residual, ("id", "fraction", "reason"), path)
        remainder = parse_rational(residual["fraction"])
        name(residual["reason"], path)
        key = name(residual["id"], path)
        require(key not in shares, path, "duplicate residual")
        require(remainder >= ZERO and math.apply("add", total, remainder) == ONE,
                path, "unbalanced allocation")
        parts = dict(shares)
        parts[key] = residual
        for label in sorted(parts):
            require(label not in supports and label not in events, path, "ambiguous slice")
            fraction = parse_rational(parts[label]["fraction"])
            amounts[label] = (ZERO if not fraction else None if amount is None
                              else math.apply("multiply", amount, fraction))
            owners[label] = token
            # A zero residual reserves a label, but supplies no chargeable slice.
            supports[label] = frozenset([label]) if fraction else None
        if remainder:
            support.add(key)
        supports[token] = frozenset(support)
    return supports, amounts, owners


def _combine(keys, supports, path):
    require(type(keys) is list, path, "expected members")
    _size(len(keys), path)
    covered, seen = set(), set()
    for key in keys:
        name(key, path)
        require(key in supports, path, "unknown or forward reference")
        require(supports[key] is not None, path, "zero residual is not a slice")
        require(key not in seen and covered.isdisjoint(supports[key]), path, "duplicate coverage")
        seen.add(key)
        covered.update(supports[key])
    return frozenset(covered)


def reconcile(raw, expected_digest, system_bytes):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected accounting digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown allocation profile")
    fields(doc, ("profile", "system", "basis", "events", "groups", "target", "parts"), "")
    math = Arithmetic()
    system = UnitSystem(system_bytes, arithmetic=math)
    require(system.pin == doc["system"], "/system", "unit digest mismatch")
    basis, events = doc["basis"], doc["events"]
    pins = _basis(basis, system)
    supports, amounts, owners = _allocate(events, math)
    consistent_pins([*pins, *(event["source"] for event in events.values())])
    groups = doc["groups"]
    require(type(groups) is list, "/groups", "expected array")
    _size(len(groups), "/groups")
    budget = 65536
    for i, group in enumerate(groups):
        path = pointer("/groups", i)
        fields(group, ("id", "members"), path)
        key = name(group["id"], path)
        require(key not in supports, path, "ambiguous group")
        support = _combine(group["members"], supports, path)
        budget -= len(support) + len(group["members"])
        if budget < 0:
            raise UnsupportedOperation("/groups: support expansion")
        supports[key] = support
    target = name(doc["target"], "/target")
    require(target in supports, "/target", "unknown target")
    whole = supports[target]
    require(whole is not None, "/target", "zero residual is not a slice")
    charged = _combine(doc["parts"], supports, "/parts")
    require(charged <= whole, "/parts", "outside target")
    report = dict(request=pin, target=target, unit=basis["unit"], closed=basis["closed"],
                  evidence_status="unverified", charged=sorted(charged),
                  target_slices=sorted(whole),
                  part_slices={k: sorted(supports[k]) for k in sorted(doc["parts"])})
    if basis["permission"] in ("unknown", "prohibited"):
        status = "insufficient" if basis["permission"] == "unknown" else "incompatible"
        return dict(report, status=status, reason="additivity-" + basis["permission"])
    known = ZERO
    subtotals = {}
    missing, uncovered, origins = {}, [], set()
    for label in sorted(whole):
        event = events[owners[label]]
        origins.add(event["origin"])
        if label not in charged:
            uncovered.append(label)
        if amounts[label] is None:
            missing[label] = event["missing"]
        elif label in charged:
            known = math.apply("add", known, amounts[label])
            origin = event["origin"]
            subtotals[origin] = math.apply("add", subtotals.get(origin, ZERO), amounts[label])
    report.update(origins=sorted(origins), known_subtotal=render(known), uncovered=uncovered,
                  missing=missing, by_origin={k: render(v) for k, v in subtotals.items()})
    if uncovered or missing or not basis["closed"]:
        return dict(report, status="insufficient")
    return dict(report, status="conditional", total=render(known))
