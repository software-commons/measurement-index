"""Check the design of a repeat comparison without inferring agreement."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, require
from .method import check_ref, consistent_pins

PROFILE = "measurement/replication/1"
SCOPE = ("question", "criterion", "uncertainty", "identity_basis", "design")
ANALYSIS = ("inputs", "steps", "method", "code", "analysis_conditions")
APPARATUS = ("location", "operators", "system")
OBSERVATION = ("procedure", "operating_conditions", *APPARATUS)
ROLES = ("execution", "study", *ANALYSIS, *OBSERVATION)
COMMON = ("identity", "question", "provenance", "protocol", "compatibility",
          "criterion-scope", "uncertainty")
# Required identical factors, required distinct factors, extra host premises.
MODES = {
    "computational-replay": (ANALYSIS, (), ("rerun",)),
    "independent-replication": ((), ("study", "inputs"), ("new-data", "independence")),
    "repeatability": (OBSERVATION, (), ("comparable-objects", "short-period")),
    "measurement-reproducibility": ((), APPARATUS, ("comparable-objects",)),
}


def binding(pin, premise):
    return digest(encode(dict(request=pin, premise=premise)))


def _side(row, path, refs):
    fields(row, (*ROLES, "events"), path)
    for key in ROLES:
        ref = row[key]
        if ref is not None or key == "execution":
            check_ref(ref, path + "/" + key)
            refs.append(ref)
    events = row["events"]
    require(type(events) is list and events, path, "expected source event identities")
    if len(events) > 4096:
        raise UnsupportedOperation(path + ": event limit")
    for ref in events:
        check_ref(ref, path + "/events")
        refs.append(ref)
    ids = {ref["id"] for ref in events}
    hashes = {ref["sha256"] for ref in events}
    require(len(ids) == len(hashes) == len(events), path, "duplicate source event")
    return ids, hashes


def _relation(a, b):
    if a is None or b is None:
        return "unknown"
    if a == b:
        return "same"
    if a["id"] == b["id"]:
        return "revised"
    if a["sha256"] == b["sha256"]:
        return "alias"
    return "distinct"


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected comparison digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown replication profile")
    fields(doc, ("profile", "mode", "scope", "left", "right"), "")
    mode = name(doc["mode"], "/mode")
    if mode not in MODES:
        raise UnsupportedOperation("/mode: unknown repeat comparison")
    same, different, extra = MODES[mode]
    fields(doc["scope"], SCOPE, "/scope")
    refs = []
    for k in SCOPE:
        check_ref(doc["scope"][k], "/scope/" + k)
        refs.append(doc["scope"][k])
    left, right = doc["left"], doc["right"]
    ids, hashes = _side(left, "/left", refs)
    other_ids, other_hashes = _side(right, "/right", refs)
    consistent_pins(refs)
    require(type(decisions) is dict, "", "expected host decisions")
    review = {}
    for premise in (*COMMON, *extra):
        state = decisions.get(binding(pin, premise), "unresolved")
        require(state in ("supported", "excluded", "unsupported", "unresolved", "conflicting"),
                premise, "invalid host decision")
        review[premise] = state
    factors = {k: _relation(left[k], right[k]) for k in ROLES}
    mismatch, missing = [], []
    for k in (*same, "execution", *different):
        if factors[k] == "unknown":
            missing.append(k)
        elif factors[k] != ("same" if k in same else "distinct"):
            mismatch.append(k)
    if mode == "computational-replay":
        if left["events"] != right["events"]:
            mismatch.append("events")
    elif ids & other_ids or hashes & other_hashes:
        mismatch.append("events")
    states = set(review.values())
    # Structural differences become decisive only under a warranted identity map.
    if "excluded" in states or (mismatch and review["identity"] == "supported"):
        outcome = "invalid-comparison"
    elif "unsupported" in states:
        outcome = "unsupported-interpretation"
    elif missing or states != {"supported"}:
        outcome = "insufficient-evidence"
    else:
        outcome = "valid-comparison"
    return dict(request=pin, mode=mode, outcome=outcome, review=review, factors=factors,
                mismatch=mismatch, missing=missing, shared_ids=sorted(ids & other_ids),
                shared_digests=sorted(hashes & other_hashes), agreement="not-assessed")
