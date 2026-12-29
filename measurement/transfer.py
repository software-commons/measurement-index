"""Direction-specific transfer arguments. No estimation or score conversion."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, require
from .method import check_ref, consistent_pins
from .proxy import DECISIONS, binding

PROFILE = "measurement/transfer/1"
ENDPOINT = tuple("instrument method language population context selection".split())
PROPOSAL = tuple("construct purpose estimand model link anchors uncertainty limits".split())
PREMISES = tuple(
    "construct-alignment adaptation parameter-restrictions matching item-functioning "
    "test-functioning selection overlap link-validation precision contrary-evidence applicability".split()
)


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected transfer digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unrecognized transfer profile")
    fields(doc, ("profile", "source", "destination", "proposal", "claims"), "")
    require(type(decisions) is dict, "", "expected separately resolved decisions")
    refs = []
    for group, keys in (("source", ENDPOINT), ("destination", ENDPOINT), ("proposal", PROPOSAL)):
        fields(doc[group], keys, "/" + group)
        for key in keys:
            ref = doc[group][key]
            check_ref(ref, f"/{group}/{key}")
            refs.append(ref)
    fields(doc["claims"], PREMISES, "/claims")
    absent, bindings, states = {}, {}, {}
    ids, hashes = set(), set()
    for key in PREMISES:
        ref = doc["claims"][key]
        path = "/claims/" + key
        if type(ref) is dict and "missing" in ref:
            fields(ref, ("missing",), path)
            absent[key] = name(ref["missing"], path + "/missing")
            states[key] = "unresolved"
            continue
        check_ref(ref, path)
        require(ref["id"] not in ids and ref["sha256"] not in hashes, path,
                "distinct premise claims required")
        ids.add(ref["id"])
        hashes.add(ref["sha256"])
        refs.append(ref)
        bindings[key] = binding(pin, "transfer/" + key, ref)
        state = decisions.get(bindings[key], "unresolved")
        require(state in DECISIONS, path, "unknown decision")
        states[key] = state
    consistent_pins(refs)
    changes = [k for k in ENDPOINT if doc["source"][k] != doc["destination"][k]]
    unsupported = [k for k in PREMISES if states[k] == "unsupported"]
    exclusions = [k for k in PREMISES if states[k] == "excluded"]
    gaps = [k for k in PREMISES if states[k] in ("unresolved", "conflicting")]
    if unsupported:
        outcome = "unsupported-interpretation"
    elif exclusions:
        outcome = "excluded"
    elif gaps:
        outcome = "insufficient-evidence"
    else:
        outcome = "conditionally-applicable"
    return dict(request=pin, authority="conditional", changed=changes, bindings=bindings,
                dispositions=states, absent=absent, unsupported=unsupported,
                exclusions=exclusions, gaps=gaps, outcome=outcome)
