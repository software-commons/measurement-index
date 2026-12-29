"""Offline use of one reviewed quantity method. Host supplies trust independently."""

from datetime import datetime, timezone
import re

from commons_engine import DataError, digest, encode, parse

from .expression import fields, name, require
from .method import Method, check_ref, consistent_pins, derive
from .product import WithheldLookup, inspect

PROFILE = "measurement/quantity-access/1"


def _time(stamp):
    require(type(stamp) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", stamp),
            "/time", "expected UTC second")
    try:
        return datetime.fromisoformat(stamp)
    except ValueError as error:
        raise DataError("/time: invalid calendar date") from error


def _scope(view, use, reader, raw):
    units, formula = view["dependencies"]
    system = encode(units["record"]["body"])
    method = encode(formula["record"]["body"])
    checked = Method(method, digest(method), system)
    bindings = {p: r["evidence"] for p, r in checked.rules.items()}
    refs = [reader, *bindings.values()]
    for row in view["dependencies"]:
        entry = row["record"]["entry"]
        refs.extend([entry["schema"], entry["rule"]])
        for features in entry["operations"]["derive"].values():
            refs.extend(features)
    consistent_pins(refs)
    packages = []
    for package in view["packages"]:
        identity = package["identity"]
        approval = identity["approval"]
        packages.append(dict(owner=package["owner"], document=identity["sha256"],
                             receipt=approval["receipt"] if approval else None))
    targets = [dict(owner=row["owner"], id=row["id"],
                    document=row["record"]["lookup"]["identity"]["sha256"])
               for row in (units, formula)]
    scope = dict(profile=PROFILE, operation="derive", use=use, reader=reader.copy(), packages=packages,
                 method=digest(method), system=digest(system), inputs=digest(raw),
                 bindings=bindings, targets=targets)
    return scope, method, system


def _check(view, inputs, replay):
    expected = "historical" if replay else "qualified"
    issues = []
    for package, source in zip(view["packages"], inputs, strict=True):
        approval = package["identity"]["approval"]
        if not approval:
            issues.append(dict(document=source.sha256, reason="no-receipt"))
        else:
            source.approval.check_time()
            if approval["replay_at"] != (replay.isoformat() if replay else None):
                issues.append(dict(document=source.sha256, reason="mode-or-instant"))
    for row in view["dependencies"]:
        lookup = row["record"]["lookup"]
        if lookup["status"] != expected:
            issues.append(dict(owner=row["owner"], id=row["id"], reason=lookup["status"]))
    return issues


def _decision(raw, trusted, scope_pin, at, *, profile=PROFILE):
    if raw is None or trusted is None or digest(raw) != trusted:
        return "no-trusted-decision"
    doc = parse(raw)
    fields(doc, ("profile", "scope", "decision", "review", "from", "until"), "/decision")
    require(doc["profile"] == profile and doc["decision"] in ("approved", "withdrawn", "denied"),
            "/decision", "invalid review decision")
    check_ref(doc["review"], "/decision/review")
    start, end = _time(doc["from"]), _time(doc["until"])
    require(start < end, "/decision", "empty decision interval")
    if doc["scope"] != scope_pin:
        return "different-scope"
    if doc["decision"] != "approved":
        return doc["decision"]
    if not start <= at < end:
        return "outside-validity"
    return None


def reviewed_derive(inputs, key, raw, *, use, reader, semantics, computations,
                    decision=None, trusted=None, replay_at=None):
    """Check the exact use before evaluating. Never certify the submitted inputs."""
    name(use, "/use")
    check_ref(reader, "/reader")
    require(type(raw) is bytes and (decision is None or type(decision) is bytes),
            "/request", "expected immutable bytes")
    require(trusted is None or type(trusted) is str, "/trusted", "expected a decision digest")
    replay = _time(replay_at) if replay_at is not None else None
    report = dict(mode="historical" if replay else "current",
                  inputs=digest(raw), decision=digest(decision) if decision is not None else None,
                  admission="withheld")
    try:
        view = inspect(inputs, key, "derive", semantics=semantics, computations=computations)
    except WithheldLookup as error:
        return dict(report, outcome="unauthorized", lookup=error.lookup,
                    issues=[dict(reason="withheld-lookup")])
    report["inspection"] = view
    if view["capability"] != "features-present":
        return dict(report, outcome=view["capability"])
    rows = view["dependencies"]
    if [r["record"]["entry"]["kind"] for r in rows] != ["units", "formula"]:
        return dict(report, outcome="unsupported-interpretation")
    links = rows[1]["record"]["entry"]["links"]
    if (sum(edge["role"] == "basis" for edge in links) != 1 or
            [edge["role"] for edge in links if edge["dependency"]] != ["basis"]):
        return dict(report, outcome="unsupported-interpretation")
    scope, method, system = _scope(view, use, reader, raw)
    report.update(scope=scope, scope_sha256=digest(encode(scope)))

    def blocked():
        at = replay or datetime.now(timezone.utc)
        issues = _check(view, inputs, replay)
        report["evaluated_at"] = at.isoformat()
        reason = _decision(decision, trusted, report["scope_sha256"], at)
        if reason:
            issues.append(dict(reason=reason))
        report["issues"] = issues
        return bool(issues)

    if blocked():
        return dict(report, outcome="unauthorized")
    result = derive(method, scope["method"], system, raw)
    if blocked():
        return dict(report, outcome="unauthorized")
    return dict(report, admission="historical" if replay else "reviewed-use",
                outcome=result["status"], calculation=result)
