"""Exact, complete, matched two-arm contrasts. No estimator or randomizer."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins

PROFILE = "measurement/matched/1"
DESIGN = ("question", "estimand", "protocol", "treatment", "comparator",
          "population", "contrast", "weights", "multiplicity")
ROLES = ("assignment", "sampling", "observation", "inference", "cluster",
         "replication", "repeat", "block", "period")
PREMISES = ("roster", "assignment", "matching", "exposure", "environment",
            "order", "prior-interventions", "carryover", "washout", "confounding",
            "dependence-model", "compatibility")
ARMS = ("treatment", "comparator")


def binding(pin, premise):
    return digest(encode(dict(request=pin, premise=premise)))


def _review(pin, decisions):
    """Resolve external decisions against the complete immutable comparison."""
    require(type(decisions) is dict, "", "expected host decisions")
    review = {}
    for key in (*PREMISES, "independence"):
        status = decisions.get(binding(pin, key), "unresolved")
        require(status in ("supported", "excluded", "unresolved", "conflicting",
                           "unsupported"), key, "invalid host decision")
        review[key] = status
    return review


def _rows(doc, controls, refs):
    rows = doc["rows"]
    require(type(rows) is dict and rows, "/rows", "expected nonempty row table")
    if len(rows) > 4096:
        raise UnsupportedOperation("/rows: limit")
    pairs, readings, hashes = {}, set(), set()
    distinct = {role: set() for role in ROLES}
    for key in sorted(rows):
        path = pointer("/rows", name(key, "/rows"))
        row = rows[key]
        fields(row, ("source", "pair", "arm", "units", "controls"), path)
        ref = row["source"]
        check_ref(ref, path + "/source")
        refs.append(ref)
        require(ref["id"] not in readings and ref["sha256"] not in hashes,
                path, "reused source observation")
        readings.add(ref["id"])
        hashes.add(ref["sha256"])
        fields(row["units"], ROLES, path + "/units")
        for role in ROLES:
            distinct[role].add(name(row["units"][role], path + "/units/" + role))
        fields(row["controls"], controls, path + "/controls")
        for value in row["controls"].values():
            if value is not None:
                name(value, path + "/controls")
        arm = name(row["arm"], path + "/arm")
        require(arm in ARMS, path, "unknown arm")
        group = pairs.setdefault(name(row["pair"], path + "/pair"), {})
        require(arm not in group, path, "duplicate arm in pair")
        group[arm] = key
    return pairs, {k: len(v) for k, v in distinct.items()}


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected comparison digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown match profile")
    fields(doc, ("profile", "design", "controls", "rows"), "")
    design = doc["design"]
    fields(design, DESIGN, "/design")
    refs = []
    for key in DESIGN:
        check_ref(design[key], "/design/" + key)
        refs.append(design[key])
    a, b = (design[k] for k in ARMS)
    require(a != b and a["sha256"] != b["sha256"], "/design", "identical arms")
    controls = doc["controls"]
    require(type(controls) is dict and controls, "/controls", "expected match keys")
    if len(controls) > 64:
        raise UnsupportedOperation("/controls: limit")
    for key, ref in controls.items():
        check_ref(ref, pointer("/controls", name(key, "/controls")))
        refs.append(ref)
    pairs, counts = _rows(doc, controls, refs)
    consistent_pins(refs)
    review = _review(pin, decisions)
    missing, mismatch, ordered = [], [], {}
    for pair, group in sorted(pairs.items()):
        if len(group) != 2:
            missing.append([pair, "mate"])
            remaining = doc["rows"][next(iter(group.values()))]
            missing.extend([pair, "controls", key] for key in sorted(controls)
                           if remaining["controls"][key] is None)
            continue
        ordered[pair] = [group[k] for k in ARMS]
        left, right = (doc["rows"][key] for key in ordered[pair])
        for role in ("block", "replication"):
            if left["units"][role] != right["units"][role]:
                mismatch.append([pair, "units", role])
        for key in sorted(controls):
            values = left["controls"][key], right["controls"][key]
            if None in values:
                missing.append([pair, "controls", key])
            elif values[0] != values[1]:
                mismatch.append([pair, "controls", key])
    states = {review[key] for key in PREMISES}
    # Role and control labels are local to the submitted records. A token
    # difference is decisive only under the relevant verified mapping.
    reasons = []
    for pair, field, key in mismatch:
        needs = ["roster", "assignment", "matching"]
        if field == "controls":
            needs.append("environment")
        reasons.append(dict(pair=pair, field=field, key=key, requires=needs,
                            decisive=all(review[k] == "supported" for k in needs)))
    if any(r["decisive"] for r in reasons) or "excluded" in states:
        outcome = "invalid-comparison"
    elif "unsupported" in states:
        outcome = "unsupported-interpretation"
    elif missing or states != {"supported"}:
        outcome = "insufficient-evidence"
    else:
        outcome = "valid-comparison"
    valid = outcome == "valid-comparison"
    independent = valid and review["independence"] == "supported"
    return dict(request=pin, outcome=outcome, review=review, missing=missing,
                mismatch=mismatch, mismatch_review=reasons, rows=len(doc["rows"]), units=counts,
                contrasts=ordered if valid else {},
                independent_replications=counts["replication"] if independent else None)
