"""Pre-seal strict design agreement, conditional on external admission of each side."""

from commons_engine import digest, encode
from measurement.context import PROFILE, match, validate_rule
from .reference_inventory import inventory
from .reference_replay import COLLECTION, fingerprints

# Each key is independently required within this particular substitution question.
DESIGNS = {
    "duration": "event-pair overhead clock-basis resolution workload sampling",
    "eligible-count": "grain predicate identity-rule exposure-frame completeness",
    "proportion": "numerator denominator frame window ascertainment",
    "exposure-rate": "event subject-grain risk period-basis ascertainment",
    "sample-mean": "estimand sampling membership weighting",
    "empirical-quantile": "population sampling inclusion probability rank endpoints ties",
    "ordered-judgment": "construct population instrument administration panel",
}


def rules():
    definitions = inventory()
    if fingerprints(definitions) != COLLECTION or definitions.keys() != DESIGNS.keys():
        raise ValueError("changed reference set")
    result = {}
    for key, dimensions in DESIGNS.items():
        use = "strict-design/" + key + "/" + definitions[key]["sha256"]
        conditions = {term: dict(meaning=use + "/" + term, relation="same-label", requires=[])
                      for term in dimensions.split()}
        rule = dict(profile=PROFILE, operation="match-design", use=use, conditions=conditions)
        validate_rule(rule)
        result[key] = dict(rule=rule, sha256=digest(encode(rule)))
    return result


def assess(rule, findings, *, expected_digest, understood):
    """Inputs are pairwise design findings from a trusted adapter, never raw labels."""
    if type(findings) is not dict:
        raise ValueError("expected pair findings")
    left, right = {}, {}
    for key, value in findings.items():
        if value == "agreed":
            left[key] = right[key] = value
        elif value == "different":
            left[key], right[key] = "left", "right"
        elif type(value) is dict:
            left[key] = right[key] = value
        else:
            raise ValueError("expected agreement, difference or typed pair gap")
    request = dict(operation="match-design", use=rule["use"], left=left, right=right)
    return match(encode(rule), expected_digest, encode(request), understood=understood)


if __name__ == "__main__":
    import sys
    sys.stdout.buffer.write(encode(rules()))
