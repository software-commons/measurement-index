"""Check an exact linear budget and separately supplied coverage assertions."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .covariance import propagate
from .exact import Arithmetic, parse_rational
from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins
from .proxy import binding, DECISIONS

PROFILE = "measurement/uncertainty/1"
INPUT_REFS = ("estimate_basis", "distribution", "degrees_of_freedom",
              "calibration", "correction", "residual")
BASE = ("measurand", "conditions", "joint_law", "adequacy", "limits")


def assess(raw, expected_digest, model_bytes, system_bytes, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(expected_digest == pin, "", "unexpected budget digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown budget profile")
    fields(doc, ("profile", "model", "inputs", "output", "unit", "standard",
                 "expansion", "coverage", *BASE), "")
    require(type(decisions) is dict, "", "expected host decisions")
    model = parse(model_bytes)
    result = propagate(model_bytes, doc["model"], system_bytes)
    axis = name(doc["output"], "/output")
    require(axis in result["outputs"] and doc["unit"] == result["outputs"][axis],
            "/output", "wrong output axis or unit")
    refs = {"/" + k: doc[k] for k in BASE}
    refs.update({"/model/" + k: model[k] for k in ("model_evidence", "covariance_evidence")})
    fields(doc["inputs"], model["inputs"], "/inputs")
    for key in sorted(doc["inputs"]):
        item = doc["inputs"][key]
        path = pointer("/inputs", key)
        fields(item, ("unit", "estimate", "evaluation", *INPUT_REFS), path)
        require(item["unit"] == model["inputs"][key], path, "wrong input unit")
        parse_rational(item["estimate"])
        require(item["evaluation"] in ("A", "B", "mixed"), path, "unknown evaluation")
        refs.update({pointer(path, k): item[k] for k in INPUT_REFS})

    math = Arithmetic()
    standard = doc["standard"]
    u = None
    if standard is not None:
        u = parse_rational(standard)
        require(u >= 0, "/standard", "negative uncertainty")
        if not result["gaps"]:
            variance = parse_rational(result["covariance"][axis][axis]["value"])
            require(math.apply("multiply", u, u) == variance, "/standard", "variance mismatch")
    expansion = doc["expansion"]
    if expansion is not None:
        fields(expansion, ("factor", "expanded", "basis"), "/expansion")
        k = parse_rational(expansion["factor"])
        require(u is not None and k > 1, "/expansion", "need standard and factor above one")
        require(math.apply("multiply", k, u) == parse_rational(expansion["expanded"]),
                "/expansion", "expanded value mismatch")
        refs["/expansion/basis"] = expansion["basis"]
    coverage = doc["coverage"]
    if coverage is not None:
        fields(coverage, ("low", "high", "probability", "basis"), "/coverage")
        require(parse_rational(coverage["low"]) <= parse_rational(coverage["high"]),
                "/coverage", "reversed coverage interval")
        require(0 < parse_rational(coverage["probability"]) <= 1,
                "/coverage", "expected positive probability up to one")
        refs["/coverage/basis"] = coverage["basis"]

    keys, states = {}, {}
    for path, ref in refs.items():
        if ref is None:
            states[path] = "unresolved"
            continue
        check_ref(ref, path)
        keys[path] = binding(pin, path, ref)
        state = decisions.get(keys[path], "unresolved")
        require(state in DECISIONS, path, "invalid host decision")
        states[path] = state
    consistent_pins([v for v in refs.values() if v is not None])
    if "unsupported" in states.values():
        outcome = "unsupported-interpretation"
    elif "excluded" in states.values():
        outcome = "excluded"
    elif u is None or result["gaps"] or set(states.values()) != {"supported"}:
        outcome = "insufficient-evidence"
    else:
        outcome = "conditionally-applicable"
    return dict(request=pin, authority="conditional", outcome=outcome, bindings=keys,
                dispositions=states, gaps=result["gaps"], standard_supplied=u is not None,
                variance_checked=u is not None and not result["gaps"],
                expansion_supplied=expansion is not None, coverage_supplied=coverage is not None)
