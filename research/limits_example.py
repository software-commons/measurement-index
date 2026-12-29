"""Synthetic observations. No claims about real events."""

from commons_engine import digest, encode
from measurement.limits import PINS, PROFILE


def pin(key):
    return dict(id=key, revision=1, sha256=digest(encode({"key": key})))


def q(n):
    return dict(numerator=str(n), denominator="1")


def exact(n):
    return dict(kind="exact", value=q(n))


def endpoint(n, included):
    return dict(value=q(n), included=included)


def example():
    axes = dict(occurrence="interrupted", outcome="failed", acceptance="rejected",
                validity="valid", eligibility="eligible", coverage="partial",
                availability="bounded", limit="right-censored")
    return dict(profile=PROFILE, scope={k: pin(k) for k in PINS}, axes=axes,
                reason="No completion through the observation window",
                operation="le", reference=exact(10), receipt=pin("window"),
                support=dict(kind="lower", lower=endpoint(10, False)))


def missing():
    data = example()
    del data["support"], data["receipt"]
    data["axes"].update(limit="missing", availability="unavailable")
    data["reason"] = "Window record unavailable"
    return data
