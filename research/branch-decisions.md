# Decisions on branch evidence

The unit here is a control and its proposed evidence roles. A control
can have several roles or none. Acceptance covers only the stated use.
It does not approve the operation, qualify a method, authorize a release
or independently select any claim. A restriction changes which uses can
be carried forward from the proposal.

| Review | Operations | Regular branches | Controls | Accept | Narrow |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Common](common-assessment.md) | 7 | 42 | 49 | 48 | 1 |
| [Sample](sample-assessment.md) | 8 | 48 | 80 | 72 | 8 |
| [Scalar](scalar-science.md) | 15 | 90 | 136 | 136 | 0 |
| [Series](series-science.md) | 28 | 168 | 224 | 217 | 7 |
| [Coordinate and specialist](coordinate-assessment.md) | 12 | 72 | 84 | 77 | 7 |
| **Total** | **70** | **420** | **573** | **550** | **23** |

The 573 controls include 57 explicit conflict cases for 56 operations.
The 14 other operations resolve disputes through the separate
[supplement](operation-reconciliation.md). Neither those probes nor
the additional candidate counterfactuals are new observations in the
original register. The 30 scalar location differences remain class-only.

## Read one decision

Start at operations and resolve each branch's case keys in controls.
For each key the receipt digest addresses the complete original control
in its [family packet](control-reexecution.md). For common operations
look inside raw.controls. The assessment digest addresses the exact
decision row under the same key in the family assessment. Follow its
proposed and retained roles, restrictions and source locators. For
common decisions read the synthetic control separately from its
projection observations. For other families consult the retained
control-specific rationale and the associated reviewed subject decisions.

Consider op/guard, supported, order-G1. The unbounded upper guard and
the bounded containment result have different domains. The series
assessment restricts the reading to the demonstrated support. Retain
the original guard, reduction, limits and exact response. Do not import
that bound as a default for another measurement.

## Reproduce and retain

Use the [pinned environment](../docs/governance.md). Generate the
[register](operation-reconciliation.md), [projection review](projection-review.md)
and all five family assessments as documented above and in the
[research index](README.md). Store them together outside the checkout
with the original names. Run with byte-preserving stdout.

```powershell
python -B -m research.branch_decisions .. > ../branch-decisions.json
```

Expected SHA-256
`60c8ab8710dcdcd01f7bb4c78da7f24cfb9968c12e0191c5f62a5a5e94c85f57`.
The join enforces complete and disjoint case assignment, original
receipt and report hashes, branch membership and exclusive direct or
supplemental conflict coverage. The test suite rebuilds the family
reports before joining. Only a fresh SCES check can establish current
eligibility.

## Publication consequences

Candidate 2 records the earlier proposals. Preserve those bytes.
For its successor reconcile the mappings against this review before
promoting any status. In particular exclude uses outside their source
scope, retain conditional roles and separate diagnostic conventions
from normative obligations. A withheld link cannot supply an
affirmative premise. Reassess effects on every dependent field,
operation and reference. Carry forward exact unchanged decisions only
where scope, prerequisites, freshness, implementation and trust still
match. Recheck changes independently. Keep the scientific ledger and
protected decisions separate from these role counts.
