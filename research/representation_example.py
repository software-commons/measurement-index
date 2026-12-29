"""Look for counterexamples under one common affine map. No empirical verdict."""

from fractions import Fraction

from commons_engine import digest, encode, parse
from measurement.exact import Arithmetic, parse_rational, render
from measurement.expression import B, Q, Compiler, Evaluation, Missing, bind, execute, require
from measurement.scales import affine, PROFILE


def challenge(change_bytes, pin, program_bytes, input_bytes):
    """All free parameters are same-scale coordinates. Literals stay fixed."""
    doc = parse(change_bytes)
    arithmetic = Arithmetic()
    change = affine(change_bytes, pin, arithmetic=arithmetic)
    definition = parse(program_bytes)
    program = Compiler(definition)
    require(program.root.kind == B and program.parameters and set(program.parameters.values()) == {Q},
            "/result", "expected a predicate with rational coordinates")
    inputs = parse(input_bytes)
    bound = bind(program.parameters, inputs)
    result = dict(scope="single-change", change=change, predicate=digest(program_bytes),
                  input_sha256=digest(input_bytes), admission="inspection-only")
    domain = doc["domain"]
    allowed = {parse_rational(v) for v in domain.get("values", [])}
    result["missing"] = []
    for value in bound.values():
        if isinstance(value, Missing):
            result["missing"].append(vars(value).copy())
            continue
        if domain["kind"] == "positive-real":
            require(value > 0, "/inputs", "outside positive domain")
        if allowed:
            require(value in allowed, "/inputs", "outside declared set")
    if not change["admissible"]:
        return dict(result, outcome="inadmissible-change")
    if result["missing"]:
        return dict(result, outcome="insufficient-evidence")
    a, b = (parse_rational(doc[k]) for k in ("factor", "offset"))
    transformed = {k: render(arithmetic.apply("add", arithmetic.apply("multiply", a, x), b))
                   for k, x in bound.items()}
    def run(values, coordinates):
        start = arithmetic.used
        evaluation = Evaluation(coordinates)
        evaluation.arithmetic = arithmetic
        report = execute(program, evaluation, definition, values)
        report["steps"] -= start
        return report

    result["coordinate_steps"] = arithmetic.used
    before = run(inputs, bound)
    after = run(transformed, bind(program.parameters, transformed))
    result.update(original=before, transformed=transformed, recoded=after, total_steps=arithmetic.used)
    if any(row["status"] != "known" or row["gaps"] for row in (before, after)):
        return dict(result, outcome="insufficient-evidence")
    return dict(result, outcome="unchanged-here" if before["value"] == after["value"]
                else "counterexample")


def example(scale, factor, offset, predicate, values, domain=None):
    doc = encode(dict(profile=PROFILE, scale=scale, domain=domain or dict(kind="real"),
                      factor=render(Fraction(factor)), offset=render(Fraction(offset))))
    return challenge(doc, digest(doc), encode(predicate), encode(values))
