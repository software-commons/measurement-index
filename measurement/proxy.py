"""Assess a proposed interpretation without manufacturing a construct result."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins

PROFILE = "measurement/proxy/1"
SCOPE = ("indicator", "method", "population", "context", "construct", "purpose", "horizon")
PREMISES = ("relationship", "validation-population", "validation-method",
            "confounders", "contrary-evidence", "limits")
DECISIONS = ("supported", "excluded", "unresolved", "conflicting", "unsupported")


def binding(scope, premise, claim):
    """Host lookup key for a separately verified, immutable premise."""
    return digest(encode(dict(scope=scope, premise=premise, claim=claim)))


def _check_claim(item, path, seen, hashes):
    check_ref(item, path)
    require(item["id"] not in seen and item["sha256"] not in hashes, path,
            "different claims required")
    seen.add(item["id"])
    hashes.add(item["sha256"])


def assess(raw, expected_digest, *, decisions):
    """decisions is supplied out of band by the consumer for one evaluation."""
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected proxy digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown proxy profile")
    fields(doc, ("profile", "direct", "requested", "validated", "claims",
                 "alternatives", "limitations"), "")
    require(type(decisions) is dict, "", "expected host decisions")
    fields(doc["direct"], ("observation", "claim"), "/direct")
    check_ref(doc["direct"]["observation"], "/direct/observation")
    for key in ("requested", "validated"):
        fields(doc[key], SCOPE, "/" + key)
        for field in SCOPE:
            check_ref(doc[key][field], pointer("/" + key, field))
    requested, validated = doc["requested"], doc["validated"]
    outside = []
    for field in SCOPE:
        a, b = requested[field], validated[field]
        if (a["id"], a["revision"]) == (b["id"], b["revision"]):
            require(a == b, "/requested/" + field, "conflicting scope identity")
        if a != b:
            outside.append(field)
    for scope in (requested, validated):
        require(scope["indicator"]["id"] != scope["construct"]["id"] and
                scope["indicator"]["sha256"] != scope["construct"]["sha256"],
                "/construct", "proxy must distinguish indicator and construct")
    seen, hashes = set(), set()
    direct = doc["direct"]
    _check_claim(direct["claim"], "/direct/claim", seen, hashes)
    direct_scope = {k: requested[k] for k in ("indicator", "method", "population", "context")}
    direct_scope["observation"] = direct["observation"]
    keys = {"direct": binding(direct_scope, "direct", direct["claim"])}
    fields(doc["claims"], PREMISES, "/claims")
    alternatives = doc["alternatives"]
    require(type(alternatives) is dict, "/alternatives", "expected alternative explanations")
    if len(alternatives) > 4096:
        raise UnsupportedOperation("/alternatives: limit")
    name(doc["limitations"], "/limitations")
    # The warrant covers the listed challenges and limits, not just the construct name.
    scope = digest(encode(dict(validated, alternatives=alternatives,
                               limitations=doc["limitations"], claims=doc["claims"])))
    absent = {}
    for kind in PREMISES:
        row = doc["claims"][kind]
        if type(row) is dict and "missing" in row:
            fields(row, ("missing",), "/claims/" + kind)
            absent[kind] = name(row["missing"], "/claims/" + kind)
            continue
        _check_claim(row, "/claims/" + kind, seen, hashes)
        keys[kind] = binding(scope, kind, row)
    for key in sorted(alternatives):
        path = pointer("/alternatives", name(key, "/alternatives"))
        claim = alternatives[key]
        _check_claim(claim, path, seen, hashes)
        keys[path] = binding(scope, path, claim)
    consistent_pins([*requested.values(), *validated.values(), *direct.values(),
                     *alternatives.values(), *(v for k, v in doc["claims"].items()
                                               if k not in absent)])
    states = {k: "unresolved" for k in absent}
    for kind, key in keys.items():
        state = decisions.get(key, "unresolved")
        require(state in DECISIONS, "/decisions", "unexpected premise disposition")
        states[kind] = state
    gaps = [k for k, v in states.items() if v in ("unresolved", "conflicting")]
    exclusions = [k for k, v in states.items() if v == "excluded"]
    unsupported = [k for k, v in states.items() if v == "unsupported"]
    if unsupported:
        outcome = "unsupported-interpretation"
    elif outside:
        # A negative finding outside its scope cannot rule out this specific interpretation.
        outcome = "insufficient-evidence"
    elif exclusions:
        outcome = "excluded"
    elif gaps:
        outcome = "insufficient-evidence"
    else:
        outcome = "conditionally-applicable"
    return dict(request=pin, authority="conditional", direct=direct, direct_status=states["direct"],
                outcome=outcome, outside=outside, bindings=keys, dispositions=states,
                gaps=gaps, absent=absent, exclusions=exclusions, unsupported=unsupported,
                limitations=doc["limitations"])
