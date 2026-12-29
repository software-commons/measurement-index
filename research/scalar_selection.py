"""Conditional witness with both branches defined and a shared named dependency."""

from fractions import Fraction

from commons_engine import digest, encode
from measurement.expression import evaluate
from .scalar_controls import PROFILE


def value(q):
    return dict(numerator=str(q.numerator), denominator=str(q.denominator))


def program():
    def call(name, *args):
        return dict(op=name, args=list(args))

    x, y = dict(parameter="x"), dict(parameter="y")
    xref, yref = dict(dependency="left"), dict(dependency="right")
    return dict(profile=PROFILE, parameters=dict(x="rational", y="rational"),
                definitions=dict(left=x, right=y), result=call("if", call("lt", xref, yref), xref, yref))


def witness(reader=evaluate):
    doc = program()
    raw = encode(doc)
    controls = {}
    for pair in ((-2, 3), (3, -2), (3, 3)):
        for mapped in (False, True):
            def recode(v):
                return Fraction(3*v, 2) - 5 if mapped else Fraction(v)

            x, y = pair
            request = encode(dict(x=value(recode(x)), y=value(recode(y))))
            branch, name = (1, "left") if x < y else (2, "right")
            expected = dict(type="rational", status="known", value=value(recode(min(pair))),
                            steps=2, nodes=10, gaps=[], definition=digest(raw), inputs=digest(request),
                            visited=["/result", "/result/args/0", "/result/args/0/args/0",
                                     "/definitions/left", "/result/args/0/args/1", "/definitions/right",
                                     "/result/args/" + str(branch), "/definitions/" + name])
            observed = reader(raw, request)
            if encode(expected) != encode(observed):
                raise ValueError("conditional witness mismatch")
            controls[f"{x}/{y}/" + ("mapped" if mapped else "original")] = dict(
                inputs=dict(x=value(recode(x)), y=value(recode(y))), expected=expected, actual=observed)
    return dict(program=doc, cases=controls, premises=["scalar-order", "scalar-selection"],
                scope="developer synthetic recoding")
