"""Synthetic inputs and exact expectations from the independent elapsed table."""

from fractions import Fraction

from commons_engine import encode

from measurement import elapsed, units
from measurement.exact import render, parse_rational
from .obligation_review import check, pin

ORACLE = "df4c9ec37781a46cbb754b9483ec3d06738cbc583badf6788fcd7bf9d4381b43"

# Start value, unit, stop value, unit, converted levels, expected status and permitted quantity.
CASES = {
    "A": (13, "X", 213, "X", 5, 105, "conditional", 100),
    "B": (13, "X", 32, "Y", 5, 10, "conditional", 5),
    "C": (213, "X", 106, "T", 105, 106, "conditional", 1),
    "D": (100, "T", 13, "X", 100, 5, "invalid", None),
    "E": (13, "X", 13, "X", 5, 5, "conditional", 0),
    "F": (4, "X", 1, "Y", "1/2", "9/4", "conditional", "7/4"),
    "G": (9, "Y", "13/3", "T", "17/4", "13/3", "conditional", "1/12"),
    "H": (-1, "X", 0, "T", -2, 0, "conditional", 2),
    "I": (13, "X", 32, "Y", 5, 10, "insufficient", 5),
    "J": (13, "X", 13, "X", 5, 5, "insufficient", 0),
    "K": (100, "T", 13, "X", 100, 5, "invalid", None),
    "L": (13, "X", 32, "Z", 5, None, "insufficient", None),
    "M": (13, "X", 32, "Y", None, None, "invalid", None),
    "N": (13, "X", 32, "Y", None, None, "insufficient", None),
    "O": (13, "X", None, "Y", 5, None, "insufficient", None),
    "P": (13, "X", 32, "Y", None, None, "invalid", None),
}


def q(x):
    return render(Fraction(x))


def system():
    table = {k: dict(kind="elapsed-time", dimension={"time": q(1)}, basis="example",
                     origin="shifted" if k in "XY" else "absolute") for k in "TXYZ"}
    edges = [{"from": "X", "to": "T", "factor": q("1/2"), "offset": q("-3/2")},
             {"from": "Y", "to": "T", "factor": q("1/4"), "offset": q(2)}]
    return dict(profile=units.PROFILE, units=table, edges=edges)


def challenge(key):
    x, source, y, destination, *_ = CASES[key]
    checks = dict.fromkeys(elapsed.CHECKS, "verified")
    if key in ("M", "N"):
        checks["alignment"] = "violation" if key == "M" else "unresolved"
    if key == "P":
        checks["pairing"] = "violation"
    censored = key in ("I", "J", "K")
    if censored:
        checks["continued-risk"] = "verified"
    start = dict(unit=source, value=q(x))
    stop = dict(unit=destination, value=q(y) if y is not None else
                dict(status="unobserved", reason="no closing reading"))
    endpoint = "right-censor" if censored else "end"
    support = dict(observation=dict(start=start, stop=stop, endpoint=endpoint, subject=key),
                   protocol="synthetic elapsed table", clock=system(), assessment=checks)
    refs, records = {}, {}
    for role, value in support.items():
        label = "elapsed/" + key + "/" + role
        refs[role] = dict(id=label, revision=1, sha256=pin(value))
        records[label, 1] = encode(value)
    data = dict(profile=elapsed.PROFILE, definition=elapsed.REFERENCE, target="T",
                time=dict(kind="elapsed-time", axis="time", basis="example"), system=pin(system()),
                checks=checks, endpoint=endpoint, support=refs, start=start, stop=stop)
    return data, records


def exercise(reference, resolve):
    results = {}
    for key, (_, _, _, _, a, b, status, value) in CASES.items():
        data, records = challenge(key)
        reply = elapsed.elapsed(reference, encode(data), pin(data), encode(system()),
                                resolve_claim=resolve, resolve_support=lambda k, r: records.get((k, r)))
        check(reply["status"] == status and reply["authority"] == "conditional", key)
        expected = {}
        if value is not None:
            expected["value" if status == "conditional" else "lower_bound"] = q(value)
        check({k: reply[k] for k in ("value", "lower_bound") if k in reply} == expected, key)
        if a is None:
            check("calculation" not in reply, key)
        else:
            trace = reply["calculation"]
            check(trace["role"] == "difference" and trace["unit"] == "T"
                  and trace["definition"] == pin(reply["plan"]), key)
            levels = {entry["parameter"]: parse_rational(entry["value"]) for entry in trace["conversions"]
                      if entry["status"] == "known" and entry["role"] == "level"}
            targets = {"start": Fraction(a)}
            if b is not None:
                targets["stop"] = Fraction(b)
                check(parse_rational(trace["value"]) == Fraction(b) - Fraction(a), key)
            else:
                check("value" not in trace and trace["gaps"], key)
            check(targets == levels, key)
        results[key] = dict(request=data, result=reply)
    return results
