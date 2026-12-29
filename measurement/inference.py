"""Check applicability of one downstream inference plan without executing it."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, require
from .method import check_ref, consistent_pins
from .proxy import DECISIONS, binding

PROFILE = "measurement/inference/1"
DESIGN = tuple(
    "population frame selection eligibility strata clusters sampling-unit assignment-unit "
    "observation-unit inference-unit weights dependence estimator estimand variance family "
    "multiplicity selection-time interval assumptions".split()
)
ROLES = tuple(
    "frame-coverage inclusion-probabilities missingness independence weight-adjustment "
    "identification precision method-validity selection-adjustment robustness".split()
)


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    request = digest(encode(doc))
    require(request == expected_digest, "", "unexpected inference digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown inference profile")
    fields(doc, ("profile", "analysis", "required", "used", "claims"), "")
    require(type(decisions) is dict, "", "expected external decisions")
    check_ref(doc["analysis"], "/analysis")
    refs = [doc["analysis"]]
    absent, bindings, review = {}, {}, {}
    for section, keys in (("required", DESIGN), ("used", DESIGN), ("claims", ROLES)):
        fields(doc[section], keys, "/" + section)
        seen, hashes = set(), set()
        for key in keys:
            path = "/" + section + "/" + key
            item = doc[section][key]
            if section != "required" and type(item) is dict and "missing" in item:
                fields(item, ("missing",), path)
                absent[path] = name(item["missing"], path + "/missing")
                if section == "claims":
                    review[key] = "unresolved"
                continue
            check_ref(item, path)
            refs.append(item)
            if section == "claims":
                require(item["id"] not in seen and item["sha256"] not in hashes,
                        path, "separate claims required")
                seen.add(item["id"])
                hashes.add(item["sha256"])
                bindings[key] = binding(request, "inference/" + key, item)
                state = decisions.get(bindings[key], "unresolved")
                require(state in DECISIONS, path, "invalid review")
                review[key] = state
    consistent_pins(refs)
    mismatch = [k for k in DESIGN if "/used/" + k not in absent
                and doc["used"][k] != doc["required"][k]]
    excluded = [k for k in ROLES if review[k] == "excluded"]
    unsupported = [k for k in ROLES if review[k] == "unsupported"]
    gaps = [k for k in ROLES if review[k] in ("unresolved", "conflicting")]
    if unsupported:
        status = "unsupported-interpretation"
    elif mismatch or excluded:
        status = "incompatible"
    elif gaps or absent:
        status = "insufficient-evidence"
    else:
        status = "conditionally-applicable"
    return dict(request=request, authority="conditional", status=status, mismatch=mismatch,
                excluded=excluded, unsupported=unsupported, absent=absent, gaps=gaps,
                decisions=review, bindings=bindings)
