"""Reconstruct the inputs to a scoped investigation decision. No release authority."""

from hashlib import sha256
from pathlib import Path
import sys

from .check_eligibility import assess, require_editions
from .coverage import coverage
from .packet import encode, key
from .question import CONTROLS, ROOT
from .review_basis import ReviewBasis


SOURCE_REVIEW = (
    "research/discovery/abstract-scope.md", "research/decisions/abstract-scope-review.md",
    "research/check_eligibility.py", "tests/test_editions.py",
)

REALIZATION_PIN = "25d601a3fe152fd8730257bf48bf9bbe26096d9d7fbb70d1c35bd6d99f31ffa2"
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
    question = ledger[subject]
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


UNCERTAINTY = (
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
    "research/decisions/I.md", "research/decisions/I-review.md",
    "research/discovery/inference-scope.md", "research/discovery/experimental.md",
    "research/discovery/design.md", "research/discovery/lineage.md",
    "research/discovery/survey.md", "research/discovery/sensitivity.md",
    "measurement/experimental_units.py", "measurement/matched.py", "docs/matched.md",
    "research/matched_example.py", "tests/test_matched.py",
    "tests/test_experimental_units.py", "tests/test_inference.py",
)

DECISIONS = {
    "01": (REALIZATION, REALIZATION_PIN),
    "02": (TARGET, "beb6b10064521d8f2e091d84c73ff812e54a202c68c72198a48a7540012a3c92"),
    "03": (SCALE, "ab505d16ce8b40f7bdc7bd9e4f85449118985bd1c491089e8bc06d2a2b394eba"),
    "04": (UNITS, "b184b1bde25e8a2a0fbce28df3b82368b35152d013f2ad1a32759cf2699feb8f"),
    "07": (DESCRIPTIVE, "cede194f6579bf0d21c93cda6bdf85801bde985c2379ad576b320250f9081a63"),
    "08": (INFERENCE, "523d0200e0632f2798e821ebae03564b6ee5be2139deda847132474b1af2231e"),
    "09": (UNCERTAINTY, "eee8fa6eace16d558d1e02c963630b6db61365bf9f3c2feff1da48054ca4fbf3"),
    "10": (CALIBRATION, "2450a10903819746d4e18af1344f3b576edbc8ad423da71869df693f30d0faec"),
    "11": (VALIDITY, "a884b5e5e2207d8e790276d60fd1c1d0fb943ead90a5c84609b592b582a53475"),
    "12": (RELIABILITY, "b8e247ca7806b8c12945ac7a5417872ff0dcb7d468998a9deaff7ff54b9e81cc"),
    "13": (EXPERIMENT, "56f43ae847463a3c023fd370dd6ff314174c7718b6310943f2f97065ffd38029"),
    "I": (EXPERIMENTAL_UNITS, "15530f49a8f840479d28790975f01768b367ed8a722ebafb1c7a004e6b6e74cb"),
    "18": (ORIENTATION, "7d3bf6e371fea099dbc671e6bf9c33c4ba29a7d2abf1f4799ce9abe24ef4f4f1"),
    "23": (TRANSFER, "5709e46580c58b5eea7aa7caf465ae01079e39fe706d106e89b3e302538e81e0"),
    "V": (INDICATOR, "5b4eda13b930a8b9e99a70953cb71e258c90f3dad237b640b91a8e8ea671e912"),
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
    return ledger


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    current = reconciled(Path(sys.argv[1]))
    for subject in DECISIONS:
        row = current[subject]
        print(subject, row["review"], row["basis"], row["eligible_links"], "eligible links")
    print(sum(row["review"] == "open" for row in current.values()),
          "open obligations. No operation or release decision.")
