"""Two-stage illustration. No survey weights are approved here."""

from commons_engine import encode
from measurement.exact import parse_rational
from measurement.expression import PROFILE, Q, evaluate, require
from .limits_example import q

PARAMS = ("first", "conditional", "nonresponse", "noncoverage")


def method():
    a, b, nr, nc = ({"parameter": k} for k in PARAMS)
    definitions = {
        "inclusion": dict(op="multiply", args=[a, b]),
        "base": dict(op="divide", args=[dict(type=Q, literal=q(1)), {"dependency": "inclusion"}]),
        "adjustment": dict(op="multiply", args=[nr, nc]),
    }
    return dict(profile=PROFILE, parameters=dict.fromkeys(PARAMS, Q), definitions=definitions,
                result=dict(op="multiply", args=[{"dependency": "base"},
                                                 {"dependency": "adjustment"}]))


def weight(first, conditional, nonresponse, noncoverage):
    values = dict(zip(PARAMS, (first, conditional, nonresponse, noncoverage)))
    for key, value in values.items():
        if type(value) is dict and "status" in value:
            continue  # The expression reader validates typed gaps.
        x = parse_rational(value)
        require(x > 0 and (key not in PARAMS[:2] or x <= 1), key, "outside example domain")
    return evaluate(encode(method()), encode(values))
