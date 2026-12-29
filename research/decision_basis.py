"""Reconstruct the inputs to a scoped investigation decision. No release authority."""

from hashlib import sha256
from pathlib import Path
import sys

from .check_eligibility import assess, require_editions
from .assignments import apply_reviews
from .coverage import coverage
from .packet import encode, key
from .question import CONTROLS, ROOT
from .review_basis import ReviewBasis


SOURCE_REVIEW = (
    "research/discovery/authority-scope.md", "research/decisions/source-authority-scope-review.md",
    "research/discovery/abstract-scope.md", "research/decisions/abstract-scope-review.md",
    "research/check_eligibility.py", "tests/test_editions.py",
)

REALIZATION_PIN = "dc119d8020e6f187d047f716ea192bdc614abec048501cea3c3276c7b75ecf63"
REALIZATION = (
    *SOURCE_REVIEW,
    "research/decisions/01.md",
    "research/decisions/01-review.md", "research/decisions/01-addendum.md",
    "research/discovery/operational-frame.md",
    *(f"research/discovery/{name}.md" for name in (
        "realization", "representation", "scale", "model", "operational", "process",
        "timing", "vocabulary", "vocabulary-comparison")),
    "tests/test_context.py", "tests/test_temporal.py", "tests/test_representation.py",
    "research/representation_example.py", "measurement/context.py", "measurement/exact.py",
    "measurement/temporal.py", "measurement/expression.py", "measurement/scales.py",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)

TARGET = (
    *SOURCE_REVIEW,
    "research/decisions/02-review.md",
    "research/decisions/02.md", "research/discovery/target.md",
    "research/discovery/unit.md", "research/discovery/resource.md",
    "research/discovery/inference.md", "research/discovery/vocabulary.md",
    "research/discovery/vocabulary-comparison.md", "research/discovery/realization.md",
    "docs/target.md", "docs/context.md", "schemas/domain/target.schema.json",
    "measurement/target.py", "measurement/method.py", "measurement/context.py",
    "measurement/expression.py", "tests/test_target.py", "sces/adoption.json",
    "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)


ORIENTATION = (
    "research/decisions/18.md", "research/decisions/18-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "orientation", "composite", "instruments", "stevens", "scale", "representation")),
    "docs/orientation.md", "measurement/orientation.py", "measurement/pareto.py",
    "measurement/intervals.py", "measurement/method.py", "measurement/exact.py",
    "measurement/expression.py", "tests/test_orientation.py", "tests/test_pareto.py",
    "schemas/domain/orientation.schema.json", "schemas/domain/observation-limits.schema.json",
    "schemas/domain/rational.schema.json", "research/orientation_example.py",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)

SCALE = (
    "research/decisions/03.md", "research/decisions/03-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "scale-scope", "scale", "representation", "stevens", "levels", "unit",
        "vocabulary", "vocabulary-comparison", "orientation", "instruments",
        "inference", "summary-pass", "quantile-challenges")),
    "docs/scales.md", "docs/levels.md", "docs/exact.md",
    "measurement/scales.py", "measurement/levels.py", "measurement/sample.py",
    "measurement/expression.py", "measurement/exact.py", "research/representation_example.py",
    "schemas/domain/log-level.schema.json", "schemas/domain/scale-change.schema.json",
    "schemas/domain/rational.schema.json", "tests/test_scales.py", "tests/test_levels.py",
    "tests/test_sample.py", "tests/test_sample_controls.py", "tests/test_representation.py",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)


UNITS = (
    *SOURCE_REVIEW,
    "research/decisions/04.md", "research/decisions/04-review.md",
    "research/decisions/02.md", "research/decisions/03.md",
    *(f"research/discovery/{name}.md" for name in (
        "unit-citations", "unit", "target", "vocabulary", "vocabulary-comparison",
        "resource", "timing", "levels", "summary-pass")),
    "docs/units.md", "docs/exact.md", "docs/levels.md",
    "schemas/domain/unit-system.schema.json", "schemas/domain/rational.schema.json",
    "measurement/units.py", "measurement/exact.py", "measurement/expression.py",
    "tests/test_units.py", "tests/test_unit_boundaries.py",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)

VALIDITY = (
    *SOURCE_REVIEW,
    "research/decisions/11.md", "research/decisions/11-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "validity", "instruments", "orientation", "representation", "operational-frame",
        "operational", "model", "stevens", "scale")),
    "docs/proxy.md", "schemas/domain/proxy.schema.json",
    "measurement/proxy.py", "measurement/method.py", "measurement/expression.py",
    "tests/test_proxy.py", "tests/test_validity.py",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)


TRANSFER = (
    "research/decisions/23.md", "research/decisions/23-review.md",
    "research/decisions/23-addendum.md",
    *(f"research/discovery/{name}.md" for name in (
        "transfer", "sampling", "sampling-citations", "validity", "orientation", "instruments")),
    "docs/transfer.md", "schemas/domain/transfer.schema.json", "measurement/transfer.py",
    "measurement/proxy.py", "measurement/method.py", "measurement/expression.py",
    "research/transfer_example.py", "research/limits_example.py", "tests/test_transfer.py",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)

INDICATOR = (
    *SOURCE_REVIEW,
    "research/decisions/V.md", "research/decisions/V-review.md",
    "research/discovery/instruments.md", "research/discovery/orientation.md",
    "research/discovery/validity.md", "docs/proxy.md", "schemas/domain/proxy.schema.json",
    "measurement/proxy.py", "measurement/method.py", "measurement/expression.py",
    "tests/test_indicator.py", "tests/test_proxy.py",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)


DESCRIPTIVE = (
    "research/decisions/07.md", "research/decisions/07-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "distribution", "summaries", "summary-pass", "quantile-challenges",
        "scale", "scale-scope", "representation")),
    "docs/sample.md", "schemas/domain/sample.schema.json", "measurement/sample.py",
    "measurement/units.py", "measurement/expression.py", "measurement/exact.py",
    "tests/test_sample.py", "tests/test_distribution.py", "tests/test_sample_controls.py",
    "research/sample_controls.py", "research/sample-oracle.psv", "research/sample-review.md",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)


INFERENCE = (
    *SOURCE_REVIEW,
    "research/decisions/08.md", "research/decisions/08-review.md",
    "research/decisions/08-addendum.md",
    *(f"research/discovery/{name}.md" for name in (
        "inference", "inference-scope", "survey", "design", "sampling", "sampling-citations",
        "limits", "sensitivity", "summaries", "summary-pass", "distribution")),
    "docs/inference.md", "docs/discrimination.md", "docs/specialist.md",
    "schemas/domain/inference.schema.json", "measurement/inference.py",
    "measurement/method.py", "measurement/proxy.py", "measurement/expression.py",
    "research/inference_example.py", "research/limits_example.py", "tests/test_inference.py",
    "measurement/discrimination.py", "measurement/specialist.py",
    "tests/test_discrimination.py", "tests/test_specialist.py",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)


def capture(subject, inputs, root=ROOT.parent):
    """Preserve all direct assignments and their premise, conflict and receipt history."""
    return _snapshot(subject, inputs, root, coverage(root / "research"), ReviewBasis(root))


def _snapshot(subject, inputs, root, ledger, basis):
    # Keep the captured pre-decision status when reconciliation later
    # replaces the row's blocker, review and basis fields.
    question = dict(ledger[subject])
    links = question["claim_links"]
    entries = basis.collect(key(link) for link in links)
    for link in links:
        if entries[basis.identity(link)]["sha256"] != link["sha256"]:
            raise ValueError("claim changed during reconciliation")
    controls = [f"research/{name}" for name in CONTROLS]
    files = {}
    for name in (*controls, *inputs):
        item = root / name
        if item.resolve() != item.absolute() or name in files:
            raise ValueError("ambiguous input " + name)
        files[name] = sha256(item.read_bytes()).hexdigest()
    assignments = {k: row for k, row in ledger.items()
                   if k.startswith(("search/", "gap/")) and subject in row["premises"]}
    result = dict(subject=subject, question=question,
                  assignments={k: row["premises"] for k, row in assignments.items()},
                  files=files, records={k: v["sha256"] for k, v in entries.items()},
                  artifacts=basis.artifacts(entries))
    if question["premises"]:
        result["parents"] = {k: DECISIONS[k][1] if k in DECISIONS else None
                             for k in question["premises"]}
    for link in links:
        if link["evidence"] != "superseded":
            continue
        state = basis.dispositions[basis.identity(link)]
        record = entries[basis.identity(state)]["record"]
        if (record["target"] != key(link) or record["evidence"] != "superseded"
                or record["verification"] != "independently-reviewed"):
            raise ValueError("unverified supersession")
        result.setdefault("supersessions", []).append(dict(
            target=key(link), successor=record["successor"], disposition=state,
            reason=record["reason"]))
    return result


def fingerprint(snapshot):
    return sha256(encode(snapshot)).hexdigest()


def check(snapshot, expected, eligible, editions):
    if fingerprint(snapshot) != expected:
        raise ValueError("changed investigation inputs")
    links = snapshot["question"]["claim_links"]
    assigned = {ReviewBasis.identity(link): link for link in links}
    if len(assigned) != len(links):
        raise ValueError("duplicate assignment")
    retired = set()
    for edge in snapshot.get("supersessions", []):
        old, new = edge["target"], edge["successor"]
        before, after = map(ReviewBasis.identity, (old, new))
        if (before in retired or before not in assigned or after not in assigned
                or old["kind"] != "claim" or new["kind"] != "claim"
                or old["id"] != new["id"] or new["revision"] <= old["revision"]
                or assigned[before]["evidence"] != "superseded"
                or assigned[before]["verification"] != "independently-reviewed"
                or assigned[after]["evidence"] != "supported"
                or assigned[after]["verification"] != "independently-reviewed"
                or edge["disposition"]["kind"] != "disposition" or not edge["reason"].strip()
                or ReviewBasis.identity(edge["disposition"]) not in snapshot["records"]):
            raise ValueError("invalid or unresolved supersession")
        retired.add(before)
    if retired != {k for k, v in assigned.items() if v["evidence"] == "superseded"}:
        raise ValueError("unaccounted supersession")
    claims = {("claim", link["id"], link["revision"]) for k, link in assigned.items()
              if k not in retired}
    if (not claims or claims - set(eligible)
            or any(v["evidence"] != "supported" or v["verification"] != "independently-reviewed"
                   for k, v in assigned.items() if k not in retired)):
        raise ValueError("missing eligible evidence")
    require_editions(editions, claims)
    return sorted(claims)


VECTOR_RECHECK = ("research/decisions/16-review.md", "tests/test_basis_change.py")

UNCERTAINTY = (
    *VECTOR_RECHECK,
    "research/decisions/09.md", "research/decisions/09-review.md",
    "research/decisions/09-addendum.md", "research/discovery/propagation.md",
    *(f"research/discovery/{name}.md" for name in (
        "model", "uncertainty", "vocabulary", "vocabulary-comparison",
        "summaries", "summary-pass", "metrology", "composite", "timing")),
    "docs/uncertainty.md", "docs/covariance.md",
    "schemas/domain/uncertainty.schema.json", "schemas/domain/linear-covariance.schema.json",
    "schemas/domain/rational.schema.json", "research/uncertainty_example.py",
    *(f"measurement/{name}.py" for name in (
        "uncertainty", "covariance", "linear", "units", "expression", "exact", "method", "proxy")),
    "tests/test_covariance.py", "tests/test_uncertainty.py", "tests/test_uncertainty_limits.py",
    "research/covariance-oracle.psv",
)

CALIBRATION = (
    *SOURCE_REVIEW,
    "research/decisions/10.md", "research/decisions/10-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "calibration", "metrology", "resource", "design", "handbook", "unit-citations",
        "uncertainty", "operational", "timing", "vocabulary-comparison")),
    "docs/calibration.md", "schemas/domain/calibration.schema.json",
    "schemas/domain/linear-covariance.schema.json", "schemas/domain/rational.schema.json",
    "research/calibration_example.py", "measurement/calibration.py", "measurement/exact.py",
    "measurement/expression.py", "measurement/method.py", "measurement/proxy.py",
    "tests/test_calibration.py",
)

RELIABILITY = (
    "research/decisions/12.md", "research/decisions/12-review.md",
    "research/decisions/12-addendum.md",
    *(f"research/discovery/{name}.md" for name in (
        "reliability", "sampling", "metrology", "calibration", "orientation", "instruments")),
    "docs/paired-ratings.md", "docs/replication.md", "docs/judgment.md",
    *(f"schemas/domain/{name}.schema.json" for name in (
        "paired-ratings", "judgment", "rubric", "replication")),
    "research/ratings_example.py", "research/replication_example.py", "research/limits_example.py",
    *(f"measurement/{name}.py" for name in (
        "paired_ratings", "replication", "judgment", "scales", "method", "expression", "exact")),
    "tests/test_paired_ratings.py", "tests/test_replication.py",
)

EXPERIMENT = (
    "research/decisions/M-review.md", "research/decisions/M-addendum.md", "tests/test_pair_order.py",
    "research/decisions/13.md", "research/decisions/13-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "experimental", "design", "lineage", "inference", "inference-scope", "distribution",
        "summary-pass", "calibration", "operational", "timing")),
    "docs/matched.md", "docs/protocol.md", "research/protocol_example.py",
    "research/matched_example.py", "research/limits_example.py",
    "schemas/domain/protocol.schema.json", "schemas/domain/matched.schema.json",
    "schemas/domain/judgment.schema.json", "measurement/matched.py", "measurement/protocol.py",
    "measurement/method.py", "measurement/expression.py", "measurement/proxy.py",
    "tests/test_matched.py", "tests/test_protocol.py",
)

EXPERIMENTAL_UNITS = (
    "research/decisions/M-review.md", "research/decisions/M-addendum.md", "tests/test_pair_order.py",
    *SOURCE_REVIEW,
    "research/decisions/I.md", "research/decisions/I-review.md",
    "research/discovery/inference-scope.md", "research/discovery/experimental.md",
    "research/discovery/design.md", "research/discovery/lineage.md",
    "research/discovery/survey.md", "research/discovery/sensitivity.md",
    "measurement/experimental_units.py", "measurement/matched.py", "docs/matched.md",
    "research/matched_example.py", "tests/test_matched.py",
    "tests/test_experimental_units.py", "tests/test_inference.py",
)

COMPARABILITY = (
    *VECTOR_RECHECK,
    "research/decisions/14.md", "research/decisions/14-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "comparability", "vocabulary-comparison", "vocabulary", "uncertainty", "representation",
        "scale-scope", "sensitivity", "inference-scope", "lineage", "orientation", "transfer",
        "reliability", "timing", "sampling", "instruments")),
    *(f"schemas/domain/{name}.schema.json" for name in (
        "reuse", "reuse-rule", "history", "agreement", "discrimination", "conformity")),
    *(f"measurement/{name}.py" for name in (
        "reuse", "history", "agreement", "discrimination", "conformity", "method",
        "proxy", "expression", "exact", "covariance", "units", "intervals")),
    *(f"docs/{name}.md" for name in ("reuse", "agreement", "discrimination", "conformity")),
    *(f"tests/test_{name}.py" for name in (
        "reuse", "history", "agreement", "discrimination", "conformity")),
)

AUTHORITY = (
    *SOURCE_REVIEW,
    "research/decisions/20.md", "research/decisions/20-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "authority-pass", "authority", "lineage", "process")),
    "research/origins.py", "research/review_basis.py", "research/packet.py",
    "tests/test_origins.py", "docs/governance.md", "sces/adoption.json", "AGENTS.md",
)

HISTORICAL = (
    "research/decisions/B.md", "research/decisions/B-review.md",
    "research/discovery/timing.md", "research/discovery/comparability.md",
    "research/discovery/lineage.md", "research/discovery/authority-pass.md",
    "measurement/historical.py", "schemas/domain/historical.schema.json",
    "docs/historical.md", "tests/test_historical.py", "docs/history.md",
    "measurement/reuse.py", "measurement/history.py", "measurement/proxy.py",
    "tests/test_reuse.py", "tests/test_history.py", "docs/reuse.md",
)

GUARD = (
    "research/decisions/25.md", "research/decisions/25-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "guard", "metrology", "calibration", "orientation")),
    "research/conformity_example.py", "research/limits_example.py",
    "research/discrimination_example.py", "measurement/conformity.py",
    "measurement/intervals.py", "measurement/exact.py", "measurement/expression.py",
    "measurement/method.py", "schemas/domain/conformity.schema.json",
    "docs/conformity.md", "tests/test_guard.py", "tests/test_conformity.py",
)

MATCHED = (
    "research/decisions/M-addendum.md",
    "research/decisions/M.md", "research/decisions/M-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "experimental", "design", "inference", "inference-scope")),
    "measurement/matched.py", "measurement/expression.py", "measurement/method.py",
    "tests/test_matched.py", "tests/test_pair_order.py", "research/matched_example.py",
    "schemas/domain/matched.schema.json", "docs/matched.md",
)

CONSTRUCTION = (
    "research/discovery/composite.md", "research/discovery/composition.md",
    "research/discovery/propagation.md", "research/discovery/abstract-scope.md",
    "measurement/linear.py", "measurement/exact.py", "measurement/method.py",
    "measurement/expression.py", "measurement/units.py",
)

POOLING = (
    *CONSTRUCTION,
    "research/decisions/06.md", "research/decisions/06-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "allocation-pass", "resource", "distribution", "translation", "summary-pass",
        "summaries", "quantile-challenges", "inference-scope", "survey")),
    "docs/pooling.md", "docs/sample.md", "docs/quantity-methods.md",
    "measurement/pooling.py", "measurement/sample.py", "research/composite_example.py",
    "tests/test_pooling.py", "tests/test_sample.py", "tests/test_composite.py",
    "schemas/domain/pooling.schema.json", "schemas/domain/sample.schema.json",
)

COMPOSITE = (
    *CONSTRUCTION,
    "research/decisions/15.md", "research/decisions/15-review.md",
    "docs/composite.md", "docs/linear.md", "docs/quantity-methods.md",
    "measurement/composite.py", "measurement/proxy.py", "research/composite_example.py",
    "research/linear_sensitivity_example.py", "research/limits_example.py",
    "tests/test_composite.py", "tests/test_method.py", "tests/test_expression.py",
    "tests/test_linear_sensitivity.py", "tests/test_linear.py",
    "schemas/domain/composite.schema.json", "schemas/domain/linear.schema.json",
    "schemas/domain/quantity-method.schema.json", "schemas/domain/expression.schema.json",
)

VECTOR = (
    *CONSTRUCTION, *VECTOR_RECHECK,
    "research/decisions/16.md", "research/discovery/uncertainty.md",
    "research/discovery/model.md", "research/discovery/orientation.md",
    "docs/linear.md", "docs/covariance.md", "docs/pareto.md",
    "measurement/covariance.py", "measurement/pareto.py", "measurement/intervals.py",
    "tests/test_linear.py", "tests/test_covariance.py", "tests/test_pareto.py",
    "schemas/domain/linear.schema.json", "schemas/domain/linear-covariance.schema.json",
    "schemas/domain/pareto.schema.json",
)

HIERARCHY = (
    "research/decisions/H.md", "research/decisions/H-review.md",
    "research/discovery/resource.md", "research/discovery/allocation-pass.md",
    "research/discovery/calibration.md", "measurement/accounting.py",
    "measurement/method.py", "measurement/expression.py", "measurement/units.py",
    "measurement/exact.py", "docs/event-allocation.md", "schemas/domain/event-allocation.schema.json",
    "tests/test_accounting.py", "tests/test_hierarchy.py",
)

CONDITIONING = (
    "research/decisions/24.md", "research/decisions/24-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "conditioning", "model", "uncertainty", "experimental", "inference", "inference-scope")),
    "tests/test_conditioning.py", "tests/test_uncertainty_limits.py", "tests/test_covariance.py",
    "measurement/intervals.py", "measurement/exact.py", "measurement/covariance.py",
    "measurement/linear.py", "measurement/method.py", "measurement/expression.py",
    "measurement/units.py", "measurement/specialist.py", "docs/specialist.md",
)

FRONTIER = (
    "research/decisions/P.md", "research/decisions/P-review.md",
    "research/discovery/composition.md", "research/discovery/orientation.md",
    "research/pareto_example.py", "research/discrimination_example.py", "research/limits_example.py",
    "measurement/pareto.py", "measurement/intervals.py", "measurement/method.py",
    "measurement/expression.py", "measurement/exact.py", "schemas/domain/pareto.schema.json",
    "docs/pareto.md", "tests/test_pareto.py", "tests/test_frontier.py",
)

EXPENDITURE = (
    "research/decisions/E.md", "research/decisions/E-review.md", "research/decisions/H.md",
    "research/discovery/resource.md", "research/discovery/resource-leads.md",
    "research/discovery/allocation-pass.md", "research/outcome_example.py", "research/limits_example.py",
    *(f"measurement/{name}.py" for name in (
        "outcome_cost", "accounting", "population", "context", "expression", "method", "units", "exact")),
    *(f"schemas/domain/{name}.schema.json" for name in (
        "event-allocation", "outcome-cost", "population", "unit-system", "context-rule")),
    "docs/outcome-cost.md", "docs/context.md", "docs/event-allocation.md",
    "tests/test_outcome_cost.py", "tests/test_transaction.py", "tests/test_accounting.py",
)

REANALYSIS = (
    "research/decisions/R.md", "research/decisions/R-review.md",
    *(f"research/discovery/{name}.md" for name in (
        "authority-pass", "lineage", "process", "allocation-pass", "survey", "inference-scope")),
    "research/reanalysis_example.py", "research/composite_example.py", "research/limits_example.py",
    *(f"measurement/{name}.py" for name in (
        "reanalysis", "inference", "proxy", "method", "expression", "exact", "units")),
    *(f"schemas/domain/{name}.schema.json" for name in (
        "reanalysis", "inference", "expression", "quantity-method", "unit-system")),
    "docs/reanalysis.md", "docs/inference.md", "docs/quantity-methods.md",
    "tests/test_reanalysis.py", "tests/test_inference.py",
)

INSTRUMENT = (
    *RELIABILITY,
    "research/decisions/17.md", "research/decisions/17-review.md",
    "research/decisions/11.md", "research/discovery/validity.md", "research/discovery/transfer.md",
    "schemas/domain/scale-change.schema.json", "tests/test_judgment.py", "tests/test_anchor_transfer.py",
)

GAPS = (
    "research/decisions/19.md", "research/decisions/19-review.md", "research/decisions/08.md",
    *(f"research/discovery/{name}.md" for name in (
        "limits", "inference", "inference-scope", "sampling", "sampling-citations", "survey", "summary-pass")),
    "docs/observation-limits.md", "measurement/limits.py", "measurement/intervals.py",
    "measurement/method.py", "measurement/expression.py", "measurement/exact.py",
    "schemas/domain/observation-limits.schema.json", "schemas/domain/rational.schema.json",
    "research/limits_example.py", "tests/test_limits.py", "tests/test_incomplete_frame.py",
)

RESOLUTION = (
    *GAPS, "research/decisions/22.md", "research/decisions/22-review.md",
    "research/discovery/timing.md", "research/discovery/resource.md", "research/discovery/resource-leads.md",
    "measurement/grid.py", "docs/elapsed-grid.md", "schemas/domain/elapsed-grid.schema.json",
    "tests/test_grid.py", "research/grid_example.py",
)

ASCERTAINMENT = (
    "research/decisions/C.md", "research/decisions/C-review.md", "tests/test_ascertainment.py",
)

FLOW = (
    "research/decisions/D.md", "research/decisions/D-review.md",
    *(f"research/discovery/{name}.md" for name in ("sampling", "sampling-citations", "survey", "resource")),
    "docs/population-flow.md", "docs/populations.md", "research/flow_example.py",
    "research/limits_example.py", "measurement/flow.py", "measurement/population.py",
    "measurement/expression.py", "measurement/method.py", "measurement/exact.py",
    "schemas/domain/population-flow.schema.json", "schemas/domain/population.schema.json",
    "schemas/domain/observation-limits.schema.json", "tests/test_flow.py", "tests/test_population.py",
)

SATURATION = (
    "research/decisions/S.md", "research/decisions/S-review.md", "docs/discrimination.md",
    "research/discovery/sensitivity.md", "research/discovery/limits.md", "research/discovery/inference-scope.md",
    "research/discrimination_example.py", "research/limits_example.py",
    "measurement/discrimination.py", "measurement/intervals.py", "measurement/exact.py",
    "measurement/expression.py", "measurement/method.py", "schemas/domain/discrimination.schema.json",
    "schemas/domain/observation-limits.schema.json", "tests/test_discrimination.py", "tests/test_sparse_failures.py",
)

SUCCESSION = (
    "research/decisions/L.md", "research/decisions/L-review.md",
    "research/decisions/L-fix-review.md", "research/discovery/authority-pass.md",
    "research/discovery/lineage.md", "research/discovery/experimental.md",
    "docs/history.md", "docs/change.md", "docs/reuse.md",
    *(f"measurement/{name}.py" for name in (
        "change", "history", "reuse", "exact", "expression", "method", "units", "proxy")),
    *(f"schemas/domain/{name}.schema.json" for name in (
        "change", "history", "reuse", "reuse-rule", "unit-system")),
    "tests/test_history.py", "tests/test_change.py", "tests/test_state_path.py", "tests/test_reuse.py",
)

PERMISSION = (
    *SCALE, *(path for path in UNITS if path not in SCALE),
    "research/decisions/05.md", "research/decisions/05-review.md",
    "research/discovery/translation.md", "tests/test_permission_identities.py",
)

ADDITIVITY = (
    *HIERARCHY, "research/decisions/A.md", "research/decisions/A-review.md",
    "research/discovery/resource-leads.md", "measurement/temporal.py",
    "docs/time-support.md", "schemas/domain/time-support.schema.json",
    "tests/test_temporal.py", "tests/test_partition_invariance.py",
)

DECISIONS = {
    "16": (VECTOR, "1615724b3c69366fdd67827e5efe37223376bbcb65174e8eb6c74decd81e1451"),
    "06": (POOLING, "02800dcd87713f4edf5a9276f428e1d9078c64ca6d5f21a6e7725a17a5dfe66c"),
    "15": (COMPOSITE, "7b39ca60f3d7511d67aff140b97d0a775628fd479ce9e1af52949abb68257adb"),
    "01": (REALIZATION, REALIZATION_PIN),
    "02": (TARGET, "82dee99737253948e0abff99ced78d4d58cd11293dee6ffb31cf5d44e6afebfa"),
    "03": (SCALE, "ab505d16ce8b40f7bdc7bd9e4f85449118985bd1c491089e8bc06d2a2b394eba"),
    "04": (UNITS, "f9efed75257ea8b9345fd4d10239a1a01e93ae95662110cd4c38e7a2b549a7f1"),
    "07": (DESCRIPTIVE, "cede194f6579bf0d21c93cda6bdf85801bde985c2379ad576b320250f9081a63"),
    "08": (INFERENCE, "423b308491ca6c6e0caddd9f44260e20d8d34c12bb465494ab948e4f6a6eda7f"),
    "09": (UNCERTAINTY, "c8faed0370670e44183e1dfb184ad707a4213c42dc9c3d4c030e05c191d2a509"),
    "10": (CALIBRATION, "84d58b6ee6341bad6210dc1d6aac36df9922430fcfee39d2087f6349f7f066fb"),
    "11": (VALIDITY, "c21872b4f9dc8d9111984f8209da80bdfe1f4256623f6f9582a667bff7b0a714"),
    "12": (RELIABILITY, "b8e247ca7806b8c12945ac7a5417872ff0dcb7d468998a9deaff7ff54b9e81cc"),
    "13": (EXPERIMENT, "78222244cffec1692c0e2c0b8b04c7719fb2920947773e58dbd2f98b769c7f0f"),
    "14": (COMPARABILITY, "f30d35eade649d9676cf9b0ca53947b23fa6aa863b5ef8aeb345435c97f3a631"),
    "I": (EXPERIMENTAL_UNITS, "7996cb732dceca8d4e9039e19ef18ad4d2655862812eaa731bbc1a99b6b7ffa3"),
    "18": (ORIENTATION, "7d3bf6e371fea099dbc671e6bf9c33c4ba29a7d2abf1f4799ce9abe24ef4f4f1"),
    "20": (AUTHORITY, "70b02d67ad803815cb102c3a2de22d3e7505ec333bd57949abff6f5cf653424d"),
    "B": (HISTORICAL, "02cdf6d8374722784eac7bcc75bf3d94679babd233ef6e0bd5b1257485be2997"),
    "23": (TRANSFER, "5709e46580c58b5eea7aa7caf465ae01079e39fe706d106e89b3e302538e81e0"),
    "25": (GUARD, "f0221df028a41f9edf4fda34a85f51f46637371c4e724bf1f2e192d8cb90cfed"),
    "M": (MATCHED, "9037808d23d90a27d69d1681058188d87ff674612903a67dab1a4f50a1394585"),
    "V": (INDICATOR, "d388fc5e6605d1b6ed51d9f412d70d1b8f8d8f3dfa2664483d11cb9a41a69d2f"),
    "H": (HIERARCHY, "1eda53a2087a65bb0f1b12025ab500e759a5b9b69154748fc3e3586acec5bccf"),
    "24": (CONDITIONING, "572f0fd8958e108355d9f283eb8699de75a5e4006f33dfbb57b16250262a0c2e"),
    "P": (FRONTIER, "d830b54c415145d845037cef5628e73a8b936e7a411f1bb9e80a0307a0201195"),
    "E": (EXPENDITURE, "37d5c4428ba9068a84e632c3e3167e6a9b9b17d7f77517abe6534ebd89f73c35"),
    "17": (INSTRUMENT, "f2a4e796d22a3564c8d6d4d70d37e88fdcbd71e71b2b8086a2b5c6b90a5497a8"),
    "19": (GAPS, "0ac9783fb884dfea06e7ffefccff09ccb07d923bc4fcd654042b1cdd2c45d68a"),
    "22": (RESOLUTION, "59001bd7f4b590b52287fe803336457e477cf5c7112206df04456f50e6714f62"),
    "C": (ASCERTAINMENT, "beaa8b29ab92e2ea65de2c6240b625a8c137397b379719d48e2747c3aae90c50"),
    "D": (FLOW, "296143eea443bb8269299b913c462b2c6e93e438df2c3207c091d95f99ca7083"),
    "S": (SATURATION, "165f47e3619571a73652dcb55995ab1f584d745bcc7635214ee7e2cc8ceed2b4"),
    "L": (SUCCESSION, "7ee35ba3127cce1658ccc154b65d6f8040b8cdd747e022ec50a67ad074c76e26"),
    "05": (PERMISSION, "8501e7b36c30afa761795a58e5bc5982762797ef9dd6787f5b7606c24ff0c003"),
    "A": (ADDITIVITY, "5112f383537c5f998cfc7a0fe76efafe1ddd6808ee6ce591057fa921220b3274"),
    "R": (REANALYSIS, "a67fbfbdafd9b6bdd73f39e41ca4dad29c4f6e4d66c33a3c33337edc17b7252e"),
}


def reconciled(policy, root=ROOT.parent):
    """Produce one current view without altering the independently audited baseline."""
    eligibility = assess(root, policy)
    ledger = coverage(root / "research")
    basis = ReviewBasis(root)
    for subject, (files, pin) in DECISIONS.items():
        snapshot = _snapshot(subject, files, root, ledger, basis)
        for parent, expected in snapshot.get("parents", {}).items():
            if (not expected or ledger[parent]["review"] != "closed-within-scope"
                    or ledger[parent].get("basis") != expected):
                raise ValueError("unverified parent decision " + parent)
        claims = check(snapshot, pin, *eligibility)
        row = ledger[subject]
        del row["blocker"]
        row.update(review="closed-within-scope", basis=pin, eligible_links=len(claims))
    apply_reviews(root / "research", ledger)
    return ledger


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    current = reconciled(Path(sys.argv[1]))
    for subject in DECISIONS:
        row = current[subject]
        print(subject, row["review"], row["basis"], row["eligible_links"], "eligible links")
    for prefix in ("gap/", "search/"):
        reviewed = [k for k, v in current.items()
                    if k.startswith(prefix) and v["review"] == "closed-within-scope"]
        print(prefix, len(reviewed), "reviewed assignments", current[reviewed[0]]["basis"])
    print(sum(row["review"] == "open" for row in current.values()),
          "open obligations. No operation or release decision.")
