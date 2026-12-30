"""Guard common metadata reads against reliance on discretionary choices."""

from datetime import datetime, timezone
import re

from commons_engine import Engine, digest, encode, parse

from measurement.expression import name, require
from measurement.quantity_access import _decision, _time

PROFILE = "measurement/recorded-use/1"
RECORDED = "recorded-values-only"


def _gate(refresh, operation, raw, purpose, replay):
    engine, installation, basis, decision, trusted = refresh()
    require(isinstance(engine, Engine), "/reader", "expected an authenticated Engine")
    require(type(installation) is str and re.fullmatch("[a-f0-9]{64}", installation),
            "/installation", "expected a verified installation digest")
    require(decision is None or type(decision) is bytes, "/decision", "expected immutable bytes")
    require(trusted is None or type(trusted) is str, "/trusted", "expected a decision digest")
    identity = engine.identity
    approval = identity["approval"]
    scope = dict(profile=PROFILE, installation=installation, identity=identity, operation=operation,
                 inputs=digest(raw), purpose=purpose, basis=RECORDED)
    pin = digest(encode(scope))
    reason = None
    if type(basis) is not str or basis != RECORDED:
        reason = "unestablished-or-discretionary-basis"
    elif not approval:
        reason = "no-receipt"
    elif approval["replay_at"] != (replay.isoformat() if replay else None):
        reason = "mode-or-instant"
    else:
        reason = _decision(decision, trusted, pin, replay or datetime.now(timezone.utc), profile=PROFILE)
    known = (RECORDED, "allocation-choice", "prerequisite-choice", "routing-choice")
    assessed = basis if type(basis) is str and basis in known else "unknown"
    return engine, dict(scope=scope, scope_sha256=pin, reason=reason, assessed_basis=assessed,
                        decision=None if decision is None else digest(decision))


def read(operation, raw, *, purpose, refresh, replay_at=None):
    """Host refresh authenticates the engine and classifies this use independently of input."""
    name(operation, "/operation")
    name(purpose, "/purpose")
    require(type(raw) is bytes, "/request", "immutable arguments required")
    args = parse(raw)
    require(type(args) is dict and encode(args) == raw, "/request", "canonical argument object required")
    replay = _time(replay_at) if replay_at is not None else None
    engine, start = _gate(refresh, operation, raw, purpose, replay)
    report = dict(start=start, admission="withheld", result=None)
    if start["reason"]:
        return report
    result = engine.run(operation, **args)
    _, end = _gate(refresh, operation, raw, purpose, replay)
    report.update(end=end)
    if end["reason"] or encode(end) != encode(start):
        return dict(report, reason=end["reason"] or "changed-during-use")
    expected = "historical" if replay else "qualified"
    if result["status"] != expected:
        return dict(report, reason=result["status"])
    require(encode(result["identity"]) == encode(start["scope"]["identity"])
            and result["input_sha256"] == digest(raw) and result["operation"] == operation,
            "/result", "response substitution")
    if len(result["trace"]) != 1 or result["trace"][0]["identity"] != result["identity"]:
        return dict(report, reason="outside-local-scope")
    return dict(report, admission=expected, result=result)
