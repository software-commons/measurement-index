"""Offline admission for a downstream operation using distinct prerequisite operations."""
from datetime import datetime, timezone

from commons_engine import DataError, UnsupportedOperation, digest, encode, parse

from . import product
from .expression import fields, name, require
from .method import check_ref, consistent_pins
from .quantity_access import _check, _decision, _time

PROFILE = "measurement/dependency-operations/1"
MAX_CALLS = 4096


def _plan(raw, expected, root, operation):
    require(type(raw) is bytes and digest(raw) == expected, "/plan", "different operation plan")
    plan = parse(raw)
    require(type(plan) is dict and "profile" in plan, "/plan", "missing profile")
    if name(plan["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown dependency operation profile")
    fields(plan, ("profile", "root", "calls"), "/plan")
    calls = plan["calls"]
    require(plan["root"] == root and type(calls) is dict and calls.get(root) == [operation],
            "/root", "different root or operation")
    count = 0
    for key, values in calls.items():
        require(type(values) is list and values, "/calls", "expected operation list")
        count += len(values)
        if count > MAX_CALLS:
            raise UnsupportedOperation("operation count")
        for value in values:
            name(value, "/calls")
        require(sorted(set(values)) == values, "/calls", "unordered or duplicate operation")
    return calls


def inspect(inputs, key, operation, *, plan, expected, semantics=(), computations=()):
    """Check every prerequisite exactly once, with all required operations per target."""
    name(key, "/id")
    name(operation, "/operation")
    semantics, computations = product._features(semantics), product._features(computations)
    records, order, graph, owners, identities, _ = product._catalog(inputs)
    root = next(reversed(identities)), key
    require(root in records, "/id", "unknown exact id")
    calls = _plan(plan, expected, "/".join(root), operation)
    needed = {root}
    for node in reversed(order):
        if node in needed:
            needed.update(graph[node])
    require(calls.keys() == {"/".join(node) for node in needed},
            "/calls", "plan must cover precisely the dependency closure")
    rows = []
    missing = unavailable = False
    for node in order:
        if node not in needed:
            continue
        address = "/".join(node)
        record = records[node]
        entry = record["entry"]
        required = [entry["schema"], entry["rule"]]
        absent = [ref for ref in required if digest(encode(ref)) not in semantics]
        missing |= bool(absent)
        findings = {}
        for op in calls[address]:
            spec = entry["operations"].get(op)
            unknown = [ref for ref in spec["required"] if digest(encode(ref)) not in semantics] if spec else []
            blocked = [ref for ref in spec["computation"] if digest(encode(ref)) not in computations] if spec else []
            missing |= spec is None or bool(unknown)
            unavailable |= bool(blocked)
            findings[op] = dict(declared=spec is not None, missing=unknown, unavailable=blocked)
        rows.append(dict(owner=owners[node[0]], id=node[1], address=address, record=record,
                         missing=absent, calls=findings))
    capability = ("unsupported-interpretation" if missing else
                  "unsupported-computation" if unavailable else "features-present")
    packages = [dict(identity=identity, owner=owners[sha]) for sha, identity in identities.items()]
    return dict(operation=operation, plan=expected, capability=capability, projection=product.LOSS,
                packages=packages, admission="inspection-only", dependencies=rows)


def _scope(view, key, operation, installed, use, raw):
    refs, targets = [], []
    for row in view["dependencies"]:
        record = row["record"]
        entry = record["entry"]
        refs.extend((entry["rule"], entry["schema"]))
        readers = {}
        for op in row["calls"]:
            reader = installed[row["address"], op]
            check_ref(reader, "/installed")
            readers[op] = reader.copy()
            refs.append(reader)
            for pins in entry["operations"][op].values():
                refs.extend(pins)
        targets.append(dict(owner=row["owner"], address=row["address"], readers=readers,
                            entry=digest(encode(entry)), body=digest(encode(record["body"]))))
    consistent_pins(refs)
    packages = []
    for package in view["packages"]:
        identity = package["identity"]
        approval = identity["approval"]
        packages.append(dict(owner=package["owner"], document=identity["sha256"],
                             receipt=approval["receipt"] if approval else None))
    return dict(profile=PROFILE, operation=operation, use=use, plan=view["plan"],
                key=key, inputs=digest(raw), packages=packages, targets=targets)


def admit(inputs, key, operation, raw, *, plan, expected, use, installed, semantics, computations,
          decision=None, trusted=None, replay_at=None):
    """A plan is a requirement, never permission to invoke a reader."""
    name(use, "/use")
    require(type(installed) is dict, "/installed", "host reader map required")
    require(type(raw) is bytes and (decision is None or type(decision) is bytes),
            "/request", "expected immutable bytes")
    require(trusted is None or type(trusted) is str, "/trusted", "expected decision digest")
    replay = _time(replay_at) if replay_at is not None else None
    report = dict(admission="withheld", mode="historical" if replay else "current",
                  replay_at=replay_at, inputs=digest(raw),
                  decision=digest(decision) if decision is not None else None)
    try:
        view = inspect(inputs, key, operation, plan=plan, expected=expected,
                       semantics=semantics, computations=computations)
    except product.WithheldLookup as error:
        return dict(report, outcome="unauthorized", lookup=error.lookup,
                    issues=[dict(reason="withheld-lookup")])
    report["inspection"] = view
    absent = [dict(address=row["address"], operation=op) for row in view["dependencies"] for op in row["calls"]
              if (row["address"], op) not in installed]
    if absent or view["capability"] == "unsupported-interpretation":
        return dict(report, outcome="unsupported-interpretation", absent=absent)
    if view["capability"] != "features-present":
        return dict(report, outcome=view["capability"])
    scope = _scope(view, key, operation, installed, use, raw)
    report.update(scope=scope, scope_sha256=digest(encode(scope)))
    at = replay or datetime.now(timezone.utc)
    issues = _check(view, inputs, replay)
    report.update(evaluated_at=at.isoformat(), issues=issues)
    reason = _decision(decision, trusted, report["scope_sha256"], at, profile=PROFILE)
    if reason:
        issues.append(dict(reason=reason))
    if issues:
        return dict(report, outcome="unauthorized")
    return dict(report, admission="historical" if replay else "active", outcome="admitted")


def finish(start, *args, **kwargs):
    require(type(start) is dict and start.get("admission") in ("active", "historical")
            and start.get("outcome") == "admitted", "/start", "expected admitted start")
    try:
        current = admit(*args, **kwargs)
    except DataError as error:
        return dict(admission="withheld", outcome="unauthorized",
                    issues=[dict(reason="recheck-failed", detail=str(error))])
    if current["outcome"] == "admitted" and any(
            start.get(k) != current[k] for k in ("admission", "replay_at", "scope_sha256", "decision")):
        return dict(current, admission="withheld", outcome="unauthorized",
                    issues=[dict(reason="changed-during-use")])
    return current
