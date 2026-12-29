"""Offline use check for one installed operation. Never load code from a product."""

from datetime import datetime, timezone

from commons_engine import DataError, digest, encode

from .expression import name, require
from .method import check_ref, consistent_pins
from .product import WithheldLookup, inspect
from .quantity_access import _check, _decision, _time

PROFILE = "measurement/operation-access/1"


def _scope(view, key, operation, reader, use, raw):
    refs = [reader]
    targets = []
    for row in view["dependencies"]:
        record = row["record"]
        entry = record["entry"]
        refs.extend((entry["rule"], entry["schema"]))
        for pins in entry["operations"][operation].values():
            refs.extend(pins)
        targets.append(dict(owner=row["owner"], id=row["id"],
                            document=record["lookup"]["identity"]["sha256"],
                            entry=digest(encode(entry)), body=digest(encode(record["body"]))))
    consistent_pins(refs)
    packages = []
    for package in view["packages"]:
        identity = package["identity"]
        approval = identity["approval"]
        packages.append(dict(owner=package["owner"], document=identity["sha256"],
                             receipt=approval["receipt"] if approval else None))
    return dict(profile=PROFILE, operation=operation, use=use, reader=reader.copy(),
                key=key, inputs=digest(raw), packages=packages, targets=targets)


def admit(inputs, key, operation, raw, *, use, installed, semantics, computations,
          decision=None, trusted=None, replay_at=None):
    """Reconstruct authority for these bytes now or at a specified historical instant."""
    name(operation, "/operation")
    name(use, "/use")
    require(type(installed) is dict, "/installed", "host operation map required")
    require(type(raw) is bytes and (decision is None or type(decision) is bytes),
            "/request", "expected immutable bytes")
    require(trusted is None or type(trusted) is str, "/trusted", "expected decision digest")
    replay = _time(replay_at) if replay_at is not None else None
    report = dict(admission="withheld", mode="historical" if replay else "current",
                  replay_at=replay_at, inputs=digest(raw),
                  decision=digest(decision) if decision is not None else None)
    try:
        view = inspect(inputs, key, operation, semantics=semantics, computations=computations)
    except WithheldLookup as error:
        return dict(report, outcome="unauthorized", lookup=error.lookup,
                    issues=[dict(reason="withheld-lookup")])
    report["inspection"] = view
    if view["capability"] == "unsupported-interpretation" or operation not in installed:
        return dict(report, outcome="unsupported-interpretation")
    if view["capability"] != "features-present":
        return dict(report, outcome=view["capability"])
    reader = installed[operation]
    check_ref(reader, "/installed")
    scope = _scope(view, key, operation, reader, use, raw)
    report.update(scope=scope, scope_sha256=digest(encode(scope)))
    # Inspection already checked receipt validity. Check again after
    # sampling the instant used for the scientific decision.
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
    """Check fresh host inputs before releasing a result. Never accept a cached grant alone."""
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
