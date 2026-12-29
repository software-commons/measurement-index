"""Check published development examples against local schemas and the domain reader."""

from pathlib import Path
import re

from commons_engine import digest, encode, parse
from jsonschema import Draft202012Validator, RefResolver

from measurement.expression import evaluate
from measurement.inference import assess as assess_inference
from research.inference_example import example as inference_example
from measurement.transfer import assess as assess_transfer
from research.transfer_example import example as transfer_example
from measurement.levels import compare as compare_levels, PROFILE as LEVELS
from measurement.orientation import describe as describe_orientation
from research.orientation_example import example as orientation_example
from measurement.linear import calculate, PROFILE as LINEAR
from measurement.covariance import propagate, PROFILE as COVARIANCE
from measurement.uncertainty import assess as assess_budget
from research.uncertainty_example import example as budget_example
from measurement.calibration import assess as assess_chain
from research.calibration_example import example as calibration_example
from measurement.sample import summarize, PROFILE as SAMPLE
from measurement.exposure import rate
from research.agreement_example import example as agreement_example
from research.exposure_example import service, devices, q
from measurement.method import PROFILE, derive
from measurement.units import PROFILE as UNITS
from research.matched_example import example as matched_example
from research.linear_sensitivity_example import example as composite_example
from research.reanalysis_example import example as reanalysis_example
from research.limits_example import example as bounded_example, missing
from research.grid_example import example as grid_example
from research.flow_example import example as flow_example
from research.discrimination_example import example as discrimination_example
from research.pareto_example import example as pareto_example
from research.conformity_example import example as conformity_example
from research.product_example import example as product_example
from research.replication_example import example as replication_example
from research.protocol_example import example as protocol_example
from research.ratings_example import example as ratings_example
from measurement.paired_ratings import summarize as summarize_ratings
from research.sampling_example import method as sampling_method
from research.outcome_example import example as outcome_example
from research.specialist_example import example as specialist_example
from research.composite_example import method as composite_method


def check(root):
    directory = root / "schemas" / "domain"
    resources = {path.as_uri(): parse(path.read_bytes()) for path in directory.glob("*.schema.json")}
    for schema in resources.values():
        Draft202012Validator.check_schema(schema)
    uri = (directory / "expression.schema.json").as_uri()
    schema = resources[uri]

    def offline(uri):
        raise ValueError(f"unexpected resource {uri}")

    resolver = RefResolver(uri, schema, store=resources,
                           handlers={scheme: offline for scheme in ("https", "http", "file")})
    validator = Draft202012Validator(schema, resolver=resolver)
    text = (root / "docs/expressions.md").read_text(encoding="utf-8")
    example, = re.findall(r"```json\n(.*?)\n```", text, re.S)
    document = parse(example.encode())
    validator.validate(document)
    inputs, = re.findall(r"For inputs `(.*?)`", text)
    values = parse(inputs.encode())
    for guard, n, d in ((True, "3", "2"), (False, "3", "1")):
        result = evaluate(encode(document), encode(dict(values, eligible=guard)))
        if result.get("value") != {"numerator": n, "denominator": d}:
            raise ValueError("incorrect branch result")
    for bad in ("01", "-0", "1\n", True, 0):
        example = dict(document, result={"type": "rational",
                                         "literal": {"numerator": bad, "denominator": "1"}})
        if validator.is_valid(example):
            raise ValueError("invalid rational syntax accepted")
    system = {"profile": UNITS, "units": {"s": {
        "kind": "duration", "basis": "synthetic", "origin": "absolute",
        "dimension": {"time": {"numerator": "1", "denominator": "1"}}}}, "edges": []}
    reference = {"id": "example", "revision": 1, "sha256": "a" * 64}
    method = {"profile": PROFILE, "system": digest(encode(system)), "program": document,
              "types": {"duration": {"role": "amount", "unit": "s"}},
              "parameters": {"eligible": {"type": "boolean"}, "n": {"type": "duration", "source": "s"}},
              "rules": {"/result": {"output": "duration", "evidence": reference},
                        "/definitions/half": {"output": "duration", "evidence": reference,
                                              "factor": {"numerator": "1", "denominator": "1"}}},
              "output": "duration"}
    def validate(filename, example):
        uri = (directory / (filename + ".schema.json")).as_uri()
        resolver = RefResolver(uri, resources[uri], store=resources,
                               handlers={scheme: offline for scheme in ("https", "http", "file")})
        Draft202012Validator(resources[uri], resolver=resolver).validate(example)
    inference = inference_example()
    validate("inference", inference)
    raw = encode(inference)
    if assess_inference(raw, digest(raw), decisions={})["status"] != "insufficient-evidence":
        raise ValueError("inference without external evidence")
    transfer = transfer_example()
    validate("transfer", transfer)
    raw = encode(transfer)
    if assess_transfer(raw, digest(raw), decisions={})["outcome"] != "insufficient-evidence":
        raise ValueError("transfer without external evidence")
    orientation = orientation_example()
    validate("orientation", orientation)
    raw = encode(orientation)
    report = describe_orientation(raw, digest(raw), understood={digest(raw)})
    if report["inside"] is not True or report["sign"] != 1:
        raise ValueError("incorrect orientation example")
    levels = dict(profile=LEVELS, kind="power", unit="dB", basis=reference,
                  policy="rebase-right-to-left",
                  inputs=dict(left=q(2), leftReference=q(1), right=q(3), rightReference=q(10)))
    for expected in ("valid-comparison", "insufficient-evidence"):
        validate("log-level", levels)
        raw = encode(levels)
        report = compare_levels(raw, digest(raw), understood={("power", digest(encode(reference)))})
        if report["outcome"] != expected or report.get("order") != (
                -1 if expected == "valid-comparison" else None):
            raise ValueError("incorrect symbolic level comparison")
        levels["inputs"]["rightReference"] = dict(status="unknown", reason="lost")
    for path in sorted((root / "registry/candidates/reference").glob("*.json")):
        validate("definition", parse(path.read_bytes()))
    for example in (service(), devices()):
        validate("exposure", example)
        raw = encode(example)
        if rate(raw, digest(raw))["value"] != q(2):
            raise ValueError("incorrect exposure example")
    validate("agreement", agreement_example())
    validate("matched", matched_example())
    validate("composite", composite_example())
    for revised in (False, True):
        validate("reanalysis", reanalysis_example(revised)[0])
    validate("observation-limits", bounded_example())
    validate("observation-limits", missing())
    validate("elapsed-grid", grid_example())
    flow, population = flow_example()
    validate("population-flow", flow)
    validate("population", population)
    validate("discrimination", discrimination_example())
    validate("pareto", pareto_example())
    validate("conformity", conformity_example())
    validate("product", product_example()[0])
    validate("replication", replication_example())
    validate("protocol", protocol_example())
    ratings, rubric = ratings_example()
    validate("rubric", rubric)
    validate("paired-ratings", ratings)
    encoded = encode(ratings)
    summary = summarize_ratings(encoded, digest(encoded), encode(rubric))
    if summary["agreement"]["equal"] or summary["ordering"]["concordant"] != 1:
        raise ValueError("unexpected rater statistics")
    validate("expression", sampling_method())
    validate("specialist", specialist_example())
    cost, ledger, cost_units, frame = outcome_example()
    validate("outcome-cost", cost)
    validate("event-allocation", ledger)
    validate("unit-system", cost_units)
    validate("population", frame)
    parent = dict(dataset="a", edition="0.1.0", digest="0"*64, owner="unit-publisher")
    validate("product", product_example(parent, "other")[0])
    composite_system, composite = composite_method()
    validate("unit-system", composite_system)
    validate("quantity-method", composite)
    validate("unit-system", system)
    validate("quantity-method", method)
    axis = {"elapsed": "s"}
    one = {"numerator": "1", "denominator": "1"}
    matrix = {"elapsed": {"elapsed": {"units": ["s", "s"], "value": one}}}
    vector = {"elapsed": {"unit": "s", "value": one}}
    binding = {"system": digest(encode(system))}
    cases = [
        ("component", dict(vector=vector, key="elapsed"), vector["elapsed"]),
        ("zip", dict(left=vector, right=vector, combine="add"),
         {"elapsed": {"unit": "s", "value": {"numerator": "2", "denominator": "1"}}}),
        ("dot", dict(left=matrix, vector=vector, outputs=axis), vector),
        ("matmul", dict(left=matrix, right=matrix, outputs=axis, inputs=axis), matrix),
    ]
    for op, args, expected in cases:
        request = dict(profile=LINEAR, op=op, axes=axis, evidence=reference, **binding, **args)
        validate("linear", request)
        raw = encode(request)
        if calculate(raw, digest(raw), encode(system))["result"] != expected:
            raise ValueError(f"incorrect linear example {op}")
    model = dict(profile=COVARIANCE, inputs=axis, outputs=axis, covariance=matrix,
                 linear=matrix, model_evidence=reference, covariance_evidence=reference, **binding)
    validate("linear-covariance", model)
    chain = calibration_example()
    validate("calibration", chain)
    chain_bytes = encode(chain)
    if assess_chain(chain_bytes, digest(chain_bytes), decisions={})["use"] != "insufficient-evidence":
        raise ValueError("unexpected calibration authority")
    budget = budget_example(model)
    validate("uncertainty", budget)
    request = encode(budget)
    checked = assess_budget(request, digest(request), encode(model), encode(system), decisions={})
    if not checked["variance_checked"] or checked["outcome"] != "insufficient-evidence":
        raise ValueError("unexpected budget evidence or arithmetic")
    raw = encode(model)
    if propagate(raw, digest(raw), encode(system))["covariance"] != matrix:
        raise ValueError("incorrect identity propagation")
    core = dict(profile=SAMPLE, eligible=["a"], closed=True, frame=reference, method=reference)
    sample = dict(core, system=digest(encode(system)), values={"a": one}, scale="ratio",
                  unit="s", grain="individual")
    for op, options in [
        ("count", {}), ("sum", {"additivity": reference}), ("mean", {}), ("median", {}),
        ("min", {}), ("max", {}), ("quantile", dict(probability=one, estimator="jump-average")),
        ("weighted-mean", dict(weights={"a": one}, weighting=reference, weight_kind="relative")),
    ]:
        request = dict(core if op == "count" else sample, op=op, **options)
        validate("sample", request)
        raw = encode(request)
        if summarize(raw, digest(raw), encode(system))["value"] != one:
            raise ValueError(f"incorrect sample example {op}")
    values["n"] = {"type": "duration", "unit": "s", "value": values["n"]}
    result = derive(encode(method), digest(encode(method)), encode(system), encode(values))
    if result["value"] != {"numerator": "3", "denominator": "2"} or result["unit"] != "s":
        raise ValueError("incorrect typed branch result")


if __name__ == "__main__":
    check(Path(__file__).resolve().parents[1])
    print("Checked schemas, scalar, quantity, linear, covariance and sample examples and rational controls.")
