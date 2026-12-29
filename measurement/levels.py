"""Compare symbolic logarithmic levels on one host-resolved ratio basis."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, render
from .expression import Missing, Q, bind, fields, name, require
from .method import check_ref
from .units import ONE, ZERO

PROFILE = "measurement/log-level/1"
INPUTS = {key: Q for key in ("left", "leftReference", "right", "rightReference")}
# (base, coefficient) for the logarithm of a positive ratio.
FORMS = {("field", "Np"): ("e", ONE), ("power", "Np"): ("e", ONE / 2),
         ("field", "dB"): ("10", 20 * ONE), ("power", "dB"): ("10", 10 * ONE)}


def compare(raw, expected_digest, *, understood):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected level digest")
    require(type(doc) is dict and "profile" in doc, "", "missing level profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown level profile")
    fields(doc, ("profile", "basis", "kind", "unit", "policy", "inputs"), "")
    check_ref(doc["basis"], "/basis")
    kind, unit, policy = (name(doc[k], "/" + k) for k in ("kind", "unit", "policy"))
    values = bind(INPUTS, doc["inputs"])
    basis = digest(encode(doc["basis"]))
    require(type(understood) in (set, frozenset), "/understood", "expected host capability set")
    report = dict(request=pin, authority="conditional", basis=basis, kind=kind, unit=unit,
                  policy=policy, gaps=[vars(x) for x in values.values() if isinstance(x, Missing)])
    if ((kind, unit) not in FORMS or policy not in ("same-reference", "rebase-right-to-left")
            or (kind, basis) not in understood):
        return dict(report, outcome="unsupported-interpretation")
    base, coefficient = FORMS[kind, unit]
    report.update(base=base, coefficient=render(coefficient))
    invalid = [k for k, x in values.items() if not isinstance(x, Missing) and x <= ZERO]
    if invalid:
        return dict(report, outcome="invalid-comparison", reason="nonpositive-input", invalid=invalid)
    a, b = values["leftReference"], values["rightReference"]
    calc = Arithmetic()
    if not isinstance(a, Missing) and not isinstance(b, Missing):
        different = calc.apply("compare", a, b) != 0
        if different and policy == "same-reference":
            return dict(report, outcome="invalid-comparison", reason="different-references")
    if report["gaps"]:
        return dict(report, outcome="insufficient-evidence")
    left = calc.apply("divide", values["left"], a)
    right = calc.apply("divide", values["right"], b)
    # x/b * (b/a) is the right ratio against the common left reference.
    factor = calc.apply("divide", b, a) if different else ONE
    aligned = calc.apply("multiply", right, factor) if different else right
    order = calc.apply("compare", left, aligned)
    return dict(report, outcome="valid-comparison", left=render(left), right=render(right),
                reference=render(a), factor=render(factor), aligned_right=render(aligned),
                order=order, steps=calc.used, numerical_level="unsupported-computation")
