"""Decision support for a bounded mean-difference comparison."""

from fractions import Fraction

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, require
from .intervals import interval, relation
from .method import check_ref, consistent_pins

PROFILE = "measurement/discrimination/1"
PINS = ("instrument", "unit", "population", "design", "sample", "dependence",
        "estimand", "comparison", "distribution", "variability", "uncertainty",
        "assumptions", "method", "target_basis", "margin_basis", "precision")
PREMISES = ("observations", "compatibility", "design-support", "instrument-range",
            "discrimination", "margin-justification", "interval-calibration",
            "precision", "analysis-scope")
ORIGINS = ("prospective", "retrospective", "unknown")
ARMS = ("left", "right")


def binding(pin, premise):
    return digest(encode(dict(request=pin, premise=premise)))


def _arm(row, path, low, high, step, math):
    fields(row, ("source", "mean", "floor_share", "ceiling_share"), path)
    check_ref(row["source"], path + "/source")
    mean, floor, ceiling = (parse_rational(row[k]) for k in
                            ("mean", "floor_share", "ceiling_share"))
    total = math.apply("add", floor, ceiling)
    require(floor >= 0 and ceiling >= 0 and total <= 1, path, "impossible shares")
    # Any remaining mass is strictly inside the instrument range.
    span = math.apply("subtract", high, low)
    minimum = math.apply("add", low, math.apply("multiply", ceiling, span))
    maximum = math.apply("subtract", high, math.apply("multiply", floor, span))
    if total == 1:
        require(mean == minimum, path, "inconsistent endpoint mass")
    elif step is not None:
        # Move the remaining mass one step inward from either endpoint.
        gap = math.apply("multiply", step, math.apply("subtract", Fraction(1), total))
        require(math.apply("compare", mean, math.apply("add", minimum, gap)) >= 0 and
                math.apply("compare", mean, math.apply("subtract", maximum, gap)) <= 0,
                path, "interior mass incompatible with score grid")
    else:
        require(math.apply("compare", mean, minimum) > 0 and
                math.apply("compare", mean, maximum) < 0, path, "inconsistent interior mass")
    return mean


def _interval(data, path, math):
    result = interval(data, path, math)
    require(data["kind"] == "interval", path, "finite interval required")
    return result


def _analysis(doc, difference, span, math):
    margins = _interval(doc["margins"], "/margins", math)
    require(margins.lower.value < 0 < margins.upper.value, "/margins", "must straddle zero")
    require(not margins.lower.included and not margins.upper.included,
            "/margins", "strict margins required")
    require(math.apply("compare", -margins.lower.value, span) < 0 and
            math.apply("compare", margins.upper.value, span) < 0,
            "/margins", "margins must fall inside attainable contrast range")
    analysis = doc["analysis"]
    if type(analysis) is dict and "missing" in analysis:
        fields(analysis, ("missing",), "/analysis")
        name(analysis["missing"], "/analysis/missing")
        return None
    fields(analysis, ("source", "interval", "confidence", "alpha"), "/analysis")
    check_ref(analysis["source"], "/analysis/source")
    ci = _interval(analysis["interval"], "/analysis/interval", math)
    require(ci.lower.included and ci.upper.included, "/analysis", "closed interval required")
    require(math.apply("compare", ci.lower.value, difference) <= 0 and
            math.apply("compare", ci.upper.value, difference) >= 0,
            "/analysis", "interval must cover the supplied mean difference in this profile")
    alpha = parse_rational(analysis["alpha"])
    level = parse_rational(analysis["confidence"])
    require(0 < level < 1 and 0 < alpha < 1, "/analysis", "invalid level")
    expected = math.apply("subtract", Fraction(1), math.apply("multiply", Fraction(2), alpha))
    require(level == expected, "/analysis", "confidence level incompatible with alpha")
    return relation("in-range", ci, margins, math) is True


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected discrimination digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown discrimination profile")
    fields(doc, ("profile", "scope", "range", "resolution", "resolution_kind", "target_change",
                 "origin", *ARMS, "analysis", "margins"), "")
    fields(doc["scope"], PINS, "/scope")
    for key in PINS:
        check_ref(doc["scope"][key], "/scope/" + key)
    require(name(doc["origin"], "/origin") in ORIGINS, "/origin", "unknown origin")
    math = Arithmetic()
    scale = _interval(doc["range"], "/range", math)
    require(scale.lower.included and scale.upper.included, "/range", "closed range required")
    low, high = scale.lower.value, scale.upper.value
    resolution = parse_rational(doc["resolution"])
    target = parse_rational(doc["target_change"])
    span = math.apply("subtract", high, low)
    for label, size in (("resolution", resolution), ("target_change", target)):
        require(size > 0 and math.apply("compare", size, span) <= 0,
                "/" + label, "positive magnitude within span required")
    kind = name(doc["resolution_kind"], "/resolution_kind")
    if kind == "uniform-step":
        require(math.apply("divide", span, resolution).denominator == 1,
                "/resolution", "score grid must include both endpoints")
        step = resolution
    elif kind == "nominal-limit":
        step = None
    else:
        raise UnsupportedOperation("/resolution_kind: unknown resolution model")
    a, b = (_arm(doc[k], "/" + k, low, high, step, math) for k in ARMS)
    refs = [doc[k]["source"] for k in ARMS]
    require(refs[0]["id"] != refs[1]["id"] and refs[0]["sha256"] != refs[1]["sha256"],
            "/right", "same observation group")
    difference = math.apply("subtract", a, b)
    contained = _analysis(doc, difference, span, math)
    if contained is not None:
        refs.append(doc["analysis"]["source"])
    consistent_pins(refs + list(doc["scope"].values()))
    require(type(decisions) is dict, "", "expected host decisions")
    review = {}
    for key in PREMISES:
        state = decisions.get(binding(pin, key), "unresolved")
        require(state in ("supported", "excluded", "unresolved", "conflicting", "unsupported"),
                key, "invalid host decision")
        review[key] = state
    result = dict(request=pin, review=review, origin=doc["origin"],
                  inference="inconclusive")
    if review["observations"] == review["compatibility"] == "supported":
        result.update(observed_tie=a == b, difference=render(difference))
    hard = {review[k] for k in PREMISES if k not in ("discrimination", "precision")}
    if "excluded" in hard:
        return dict(result, outcome="invalid-comparison")
    if "unsupported" in review.values():
        return dict(result, outcome="unsupported-interpretation")
    if "excluded" in (review["discrimination"], review["precision"]):
        return dict(result, outcome="insufficient-evidence", inference="insufficient-sensitivity")
    if set(review.values()) != {"supported"} or contained is None or doc["origin"] == "unknown":
        return dict(result, outcome="insufficient-evidence")
    if not contained:
        return dict(result, outcome="insufficient-evidence", criterion="not-contained")
    return dict(result, outcome="valid-comparison", criterion="contained",
                inference="equivalent-within-margins")
