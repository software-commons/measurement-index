"""Verify a finite individual mean reconstructed from declared group means."""

from fractions import Fraction

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, require
from .method import consistent_pins
from .sample import LIMIT, summarize
from .units import ZERO

PROFILE = "measurement/individual-pool/1"


def verify(raw, expected_digest, individual_bytes, grouped_bytes, system_bytes):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected pooling request")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown pooling profile")
    fields(doc, ("profile", "individual", "grouped", "membership"), "")
    people, groups = parse(individual_bytes), parse(grouped_bytes)
    direct = summarize(individual_bytes, doc["individual"], system_bytes)
    pooled = summarize(grouped_bytes, doc["grouped"], system_bytes)
    require(people["op"] == "mean" and people["grain"] == "individual",
            "/individual", "expected individual mean")
    require(groups["op"] == "weighted-mean" and groups["grain"] == "group-mean"
            and groups["weight_kind"] == "group-size",
            "/grouped", "individual pooling requires group-size weights")
    require(all(people[k] == groups[k] for k in ("scale", "system", "unit")),
            "/grouped", "unaligned quantities")
    consistent_pins([people["frame"], people["method"], groups["frame"],
                     groups["method"], groups["weighting"]])
    membership = doc["membership"]
    require(type(membership) is dict, "/membership", "expected member-to-group mapping")
    if len(membership) > LIMIT:
        raise UnsupportedOperation("membership limit")
    roster, strata = set(people["eligible"]), set(groups["eligible"])
    require(membership.keys() <= roster, "/membership", "extra individual")
    counts = dict.fromkeys(strata, 0)
    for member in sorted(membership):
        group = name(membership[member], "/membership")
        require(group in strata, "/membership", "unknown group")
        counts[group] += 1
    missing = sorted(roster - membership.keys())
    report = dict(request=pin, missing_membership=missing, evidence_status="unverified",
                  open_frames=[k for k, row in (("individual", people), ("grouped", groups))
                               if not row["closed"]],
                  gaps=dict(individual=direct["gaps"], grouped=pooled["gaps"]))
    if missing or report["open_frames"] or any(report["gaps"].values()):
        return dict(report, status="insufficient")
    require(all(counts.values()), "/membership", "empty declared group")
    if not roster:
        return dict(report, status="undefined", reason="empty population")
    math = Arithmetic()
    sums = dict.fromkeys(strata, ZERO)
    for member in sorted(roster):
        group = membership[member]
        value = parse_rational(people["values"][member])
        sums[group] = math.apply("add", sums[group], value)
    for group in sorted(strata):
        count = Fraction(counts[group])
        require(render(count) == groups["weights"][group], "/grouped", "wrong group size")
        mean = math.apply("divide", sums[group], count)
        require(render(mean) == groups["values"][group], "/grouped", "wrong group mean")
    require(all(direct[k] == pooled[k] for k in ("numerator", "denominator", "value")),
            "/grouped", "pooled reconstruction disagrees")
    return dict(report, status="conditional", value=direct["value"], numerator=direct["numerator"],
                denominator=direct["denominator"], counts={k: counts[k] for k in sorted(counts)})
