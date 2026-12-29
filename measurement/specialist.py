"""Inspect a specialist procedure as inert data. Never dispatch an implementation."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins

PROFILE = "measurement/specialist/1"
OPERATIONS = ("fit", "optimize", "simulate", "transcendental", "prove", "specialized-test")
CONTRACT = ("target", "mathematics", "applicability", "uncertainty", "precision",
            "algorithm", "implementation", "environment", "verification", "refusal",
            "reproduction", "limitations")
QUESTIONS = {
    "missingness": ("mechanism", "pattern_scope", "parameter_relation", "inference_basis"),
    "causality": ("estimand", "treatments", "assignment", "overlap", "confounding"),
    "bayesian": ("prior", "likelihood", "prior_dependence", "perturbation", "diagnostic"),
    "identification": ("parameter_space", "observable_law", "identified_set", "assumptions"),
}
PORT = ("meaning", "shape", "scale", "unit", "domain", "availability")
PREMISES = ("contract", "signature", "assumptions", "numerics", "reproduction",
            "implementation", "verification", "applicability", "limits")


def binding(pin, premise):
    return digest(encode(dict(request=pin, premise=premise)))


def _refs(doc, keys, path, refs):
    fields(doc, keys, path)
    for k in keys:
        check_ref(doc[k], pointer(path, k))
        refs.append(doc[k])


def _table(doc, path):
    require(type(doc) is dict and doc, path, "expected nonempty named table")
    if len(doc) > 64:
        raise UnsupportedOperation(path + ": table limit")
    for key in sorted(doc):
        yield doc[key], pointer(path, name(key, path))


def inspect(raw, expected_digest, *, understood, decisions):
    """Report declaration support only. No output values or admission."""
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected specialist digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown specialist profile")
    fields(doc, ("profile", "operation", "contract", "inputs", "outputs",
                 "assumptions", "questions", "features"), "")
    op = name(doc["operation"], "/operation")
    if op not in OPERATIONS:
        raise UnsupportedOperation("unrecognized specialist operation")
    refs = []
    _refs(doc["contract"], CONTRACT, "/contract", refs)
    for group in ("inputs", "outputs"):
        for row, path in _table(doc[group], "/" + group):
            _refs(row, PORT, path, refs)
    for row, path in _table(doc["assumptions"], "/assumptions"):
        _refs(row, ("condition", "evidence", "challenge", "failure"), path, refs)
    fields(doc["questions"], QUESTIONS, "/questions")
    applicable = []
    for key, keys in QUESTIONS.items():
        path = "/questions/" + key
        item = doc["questions"][key]
        if type(item) is dict and "inapplicable" in item:
            _refs(item, ("inapplicable",), path, refs)
        else:
            _refs(item, keys, path, refs)
            applicable.append(key)
    for row, path in _table(doc["features"], "/features"):
        check_ref(row, path)
        refs.append(row)
    consistent_pins(refs)
    require(type(understood) in (set, frozenset) and type(decisions) is dict,
            "", "expected host feature set and decisions")
    missing = sorted(k for k, ref in doc["features"].items()
                     if digest(encode(ref)) not in understood)
    review = {}
    premises = [*PREMISES, *("question/" + k for k in QUESTIONS),
                *("assumption/" + k for k in sorted(doc["assumptions"]))]
    for premise in premises:
        state = decisions.get(binding(pin, premise), "unresolved")
        require(state in ("supported", "unresolved", "unsupported", "excluded", "conflicting"),
                premise, "invalid review")
        review[premise] = state
    states = set(review.values())
    if review["applicability"] == "excluded":
        status = "inapplicable"
    elif missing or "unsupported" in states:
        status = "unsupported-interpretation"
    elif "excluded" in states:
        status = "failed-premise"
    elif states != {"supported"}:
        status = "insufficient-evidence"
    else:
        status = "conditional-description"
    return dict(request=pin, descriptor=doc, declared_applicable=applicable, missing=missing,
                review=review, interpretation=status, computation="unsupported-computation",
                admission="inspection-only")
