# Executing the six finite references

Use [the reader](../measurement/finite.py) on the exact definition
text from a verified [scoped reference](reviewed-foundation.md).
It implements the six named finite methods in the table below. Use
[elapsed duration](elapsed.md) for the remaining reference.
This is a source adapter developed after the historical inspection
kit. A conditional result grants no scientific or publication authority.

## Host contract

```python
from measurement.finite import evaluate

report = evaluate(definition_bytes, packet_bytes, trusted_packet_sha256,
                  resolve_claim=claims, resolve_support=records)
```

Use Commons Engine canonical JSON for the request and definition
digests. The packet has exactly these fields.

| Field | Required meaning |
|---|---|
| profile | `measurement/finite-reference/1` |
| reference | One of the six names below |
| definition | Exact canonical digest of the referenced revision |
| input | Method-specific record described below |
| checks | One host finding per required key |
| assessment | Reference to the host's reviewed assessment with id, revision and sha256 |

The host obtains the expected digest independently. It verifies applicability,
qualification, use authority, freshness and withdrawal, resolves identities
and checks that the assessment covers this exact definition, intended use,
findings, input population, supporting records and methods. No request can
authorize itself. Preserve the original input and the complete assessment.
For example, two event labels may refer to the same opportunity, or be
scoped to different systems. A hash cannot decide that question.

Each resolver takes an ID and integer revision. It returns the exact bytes
or None for absence. Resolve SCES claim IDs within the pinned definition
owner. Resolve support identities within the separately established host
scope. Reject ambiguous names and imports. The adapter checks claim bytes
and all supplied support references, including nested method, clock, panel
and rubric references. Frame labels and rule names internal to population
records are scoped by the assessed input. The host verifies their content.

## Method inputs

| Name and revision | Input | Exact checks keys |
|---|---|---|
| eligible-count 3 | population and select, naming one set | grain, identity, eligibility |
| proportion 3 | population and select, naming one proportion | grain, identity, eligibility, ascertainment |
| exposure-rate 3 | The [exposure request](../measurement/exposure.py) itself | identity, enrollment, clock, risk, unit |
| sample-mean 4 | request and system for an individual arithmetic mean | identity, quantity, unit, equal-weighting |
| empirical-quantile 3 | request and system for the individual inverse-empirical quantile | identity, quantity, unit, ordering |
| ordered-judgment 2 | row, manual and use for one ordinal panel | identity, validated-use, training, administration |

Each finding is verified, unresolved, violation or unsupported. A verified
eligibility rule can still have unknown membership. A verified clock policy
can coexist with incomplete event capture. Preserve those gaps in the
underlying record. Use the [specific review limits](../research/finite-support.md).

- For [population records](../measurement/population.py), count distinct
  eligible identities only after reconciling reports. Keep included and
  pending sets, closure and the named predicate. One confirmed numerator
  with two confirmed denominator members and a pending numerator is not
  a point estimate of one half. Check containment by identity.
- For rates, first merge overlapping supports per subject. Add the tagged
  contributions, even when subjects overlap in wall time. Enrollment,
  event identity, ascertainment and half-open boundaries remain necessary.
  An identical event on the same subject and instant contributes once.
- For [samples](../measurement/sample.py) verify a single aligned interval
  or ratio coordinate system. Reject group summaries and a substituted
  quantile estimator. The inverse rule selects a contributor at
  max(1, ceiling(np)) for positive sample size. Preserve repeated values
  on distinct IDs. Ties use ID order only for provenance.
- For [judgments](../measurement/judgment.py) supply one row using the
  judgment profile's side format and the complete manual. The reader
  checks administration and population against the manual, and use
  against the requested application. It preserves sparse slots as
  unobserved, distinct from an explicit unavailable response. Positions
  are zero-based indices in the declared order. They give no distances.
  A category requires unanimity and no missing slots. A known conflict
  survives missing ratings. No comparison partner is required.

## Reading results

Malformed data, identity substitutions and contradictory inputs raise
DataError. Unsupported profiles or limits raise UnsupportedOperation.
The adapter uses the local readers to validate and calculate, then
checks the support records before exposing a result. After structural
checks an unsupported host finding yields unsupported-interpretation.
Missing support or claims yields insufficient, followed in precedence by
a violation giving invalid and unresolved findings giving insufficient.
None of those responses contains a result.

Otherwise read status and the result trace. Only conditional has a
value. Undefined includes division by zero and an empty sample.
Insufficient preserves the reasons or input diagnostics, such as
an open frame. Conflict retains individual ratings. A failed method
is never a zero. A unanimous category outside the manual scope is
withheld. Every report carries conditional authority only. Check
[comparison conditions](reference-design.md) separately.

## Reproduction

With Commons Engine 1.1.1 installed, use the [inspection package and
rows](../research/obligation-review.md) from the same checkout. Preserve
stdout as bytes.

```sh
python -B -m research.finite_checks ../third.zip ../rows.json > ../finite.json
python -I -B research/finite-verify.py ../third.zip ../rows.json
```

The 32 historical cases and 31 evidence bindings reproduce report
`00860f59daeea37235dcbe2bf93c65ed2167bb7b74e7c0c89510ece0c114c61d`.
The [reviewer](../research/finite-verify.py) also checked 69 additional
probes with digest
`58df7692b40096029bd137e2c17512ba43948ed5c2bc4ba8b40541f8361895f6`.

The initial reader resolved missing rubric records in input order.
Reversing j1 fields changed output digest
`e9d59bcaeab2c791646ff73dd0c0ef74d5e97119d34dedbbff308f8df6bd9f80`
to `22f0ff90e081e25672328d6626c971e2d531dba1e0df504e89158b3f1ed1bd71`
for the same request
`0ebc9597be54cc6917f8eb65be4e1e8e9c91313acdfabe0518f69439ad364559`.
After rejecting conflicting pins, the corrected adapter resolves each
distinct ID and revision once in sorted order. The reviewer verified
reversed fields for all six methods. The independent harness also
corrected its initial assumption about gap locations to use /values/
followed by the ID. The synthetic records do not establish actual
validity, enrollment or a release grant.
