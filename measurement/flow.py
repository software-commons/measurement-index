"""Reconcile finite population classifications with an ordered reason ledger."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, require
from .method import check_ref, consistent_pins
from .population import account, LIMIT

PROFILE = "measurement/population-flow/1"


def reconcile(raw, expected_digest, frame_bytes):
    doc = parse(raw)
    request = digest(encode(doc))
    require(request == expected_digest, "", "unexpected flow digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown flow profile")
    fields(doc, ("profile", "population", "evidence", "stages"), "")
    frame = account(frame_bytes, doc["population"])
    check_ref(doc["evidence"], "/evidence")
    pins = [doc["evidence"]]
    stages = doc["stages"]
    require(type(stages) is list and stages, "/stages", "expected nonempty sequence")
    keys = frame["sets"]["universe"]["included"]
    if len(stages) > LIMIT or len(keys)*len(stages) > 65536:
        raise UnsupportedOperation("/stages: classification limit")
    rules = {item["id"]: item["rule"] for item in parse(frame_bytes)["sets"]}
    previous = {k: "included" for k in keys}
    seen, transitions, revisions = set(), [], {}
    for stage in stages:
        fields(stage, ("set", "rule", "reasons"), "/stages")
        label = name(stage["set"], "/stages/set")
        require(label in rules and label not in seen, "/stages", "unknown or repeated stage")
        seen.add(label)
        check_ref(stage["rule"], "/stages/rule")
        require(stage["rule"]["id"] == rules[label], "/stages", "wrong rule")
        revision = stage["rule"]["revision"]
        require(revisions.setdefault(rules[label], revision) == revision,
                "/stages", "ambiguous rule revision")
        pins.append(stage["rule"])
        reasons = stage["reasons"]
        fields(reasons, keys, "/stages/reasons")
        members = frame["sets"][label]
        inside, pending = set(members["included"]), set(members["pending"])
        counts = {}
        for k in keys:
            name(reasons[k], "/stages/reasons")
            state = "included" if k in inside else "pending" if k in pending else "excluded"
            edge = previous[k] + "/" + state
            counts[edge] = counts.get(edge, 0) + 1
            previous[k] = state
        transitions.append(dict(stage=label, counts=counts))
    require(seen == set(rules), "/stages", "missing classification")
    consistent_pins(pins)
    return dict(request=request, authority="conditional", evidence_status="unverified",
                frame=frame, transitions=transitions)
