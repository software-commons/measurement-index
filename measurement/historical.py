"""Bind every reuse warrant to both immutable releases and the ordered assessment."""

import re

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, require
from .proxy import DECISIONS, binding
from .reuse import review

PROFILE = "measurement/historical-pair/1"


def compare(raw, expected_digest, assessment, left, right, rule, *, understood, decisions):
    pair = parse(raw)
    require(digest(encode(pair)) == expected_digest, "", "unexpected pair digest")
    require(type(pair) is dict and "profile" in pair, "", "missing profile")
    if name(pair["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown release pair profile")
    fields(pair, ("profile", "assessment", "left", "right"), "")
    require(type(decisions) is dict, "", "expected host decisions")
    pins = {}
    for side in ("left", "right"):
        row = pair[side]
        fields(row, ("owner", "dataset", "edition", "sha256"), "/" + side)
        for field in ("owner", "dataset", "edition"):
            name(row[field], "/" + side + "/" + field)
        require(type(row["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", row["sha256"]),
                "/" + side, "expected release digest")
        token = row["dataset"], row["edition"]
        require(pins.setdefault(token, row) == row, "/" + side, "ambiguous dataset edition")

    def inspect(warrants):
        return review(assessment, pair["assessment"], left, right, rule,
                      understood=understood, decisions=warrants)

    # Discover exact roles from the validated assessment. Do not accept bare reuse keys.
    inner = inspect({})["bindings"]
    keys = {path: binding(expected_digest, path, key) for path, key in inner.items()}
    ends = ["/left", "/right"]
    for path in ends:
        keys[path] = binding(expected_digest, path, pair[path[1:]])
    states = {path: decisions.get(key, "unresolved") for path, key in keys.items()}
    require(all(state in DECISIONS for state in states.values()), "", "unknown warrant state")
    result = inspect({key: states[path] for path, key in inner.items()})
    outcome = result["outcome"]
    if any(states[path] == "unsupported" for path in ends):
        outcome = "unsupported-interpretation"
    elif outcome != "unsupported-interpretation" and any(states[path] != "supported" for path in ends):
        outcome = "insufficient-evidence"
    return dict(pair=expected_digest, releases=pair, bindings=keys, dispositions=states,
                authority="conditional", outcome=outcome, review=result)
