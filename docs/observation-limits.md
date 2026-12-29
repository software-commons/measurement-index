# Observation limits and reference comparisons (development)

The [request schema](../schemas/domain/observation-limits.schema.json) represents one scalar observation and a reference on one common basis. Invoke measurement.limits.assess with canonical Commons Engine bytes, the independently expected digest and current host decisions. This adapter reads a projection of downstream evidence. It never modifies the source, selects a population, estimates a distribution or assigns a preference.

## Independent axes

Keep occurrence, outcome and acceptance distinct. A failed attempt can yield a valid observation of expenditure. No attempt or a blocked dependency supplies no attempt outcome. The timeline reference preserves the sequence of attempts, prior results, time, incidents and overhead. The reason identifies why this row has its present state. The host checks the projection against that timeline and the declared protocol.

Eligibility follows the pinned inclusion rule. Validity follows the protocol and evidence. Coverage reports whether the population or observation window is complete, partial, truncated or unknown. Truncation affects who is observed and must be assessed separately from censoring of a particular value. A rule for analysis of incomplete observations belongs in the treatment reference. Unknown coverage cannot justify a complete-population assertion.

For an exact observation supply an explicit rational, including for zero. For a bounded observation supply a lower bound for right censoring, an upper bound for left censoring or an ordered pair for interval censoring. Partial information can use any of the three bound shapes. Every endpoint declares inclusion. A singleton uses the exact form. Require a separate receipt for any numeric support. For a missing scalar, keep the evidence or value state such as disputed, unobserved or undefined, retain the timeline and reason and omit numeric support and its receipt. A disputed record or a disproven claim cannot be silently transformed to numeric zero.

## Evidence and meaning

The consumer must resolve the exact pins and derive each decision outside the request. Use binding(request digest, premise) for the following checks. Reassess expiration, withdrawal and conflicting evidence on each use.

| Premise | Required check |
| --- | --- |
| authority | Verify the owner, records, immutable revisions and applicable qualification. |
| observation-scope | Bind the actual event, origin, clock, window, population, units, quantity and timeline. Verify that the event is meaningful for this subject. |
| endpoint-support | Confirm the exact reading or every bound and inclusion flag against the receipt and observation mechanism. Verify clock resolution, rounding stage and detection limits. |
| applicability | Check the protocol, validity, coverage, inclusion rule and whether any exclusion applies. |
| compatibility | Establish one comparable basis and permissible relation for the target and reference. |
| analysis-rule | Verify assumptions and the rule for missing or incomplete evidence, including censoring, truncation and the specific question asked. |

An explicit exclusion, invalid observation, excluded population member, inapplicable or undefined target precludes comparison. Otherwise unsupported required interpretation takes precedence over unresolved evidence. A missing scalar, unresolved validity or eligibility, conflict or absent approval supplies no Boolean. Unsupported operators and malformed data fail separately. An admitted comparison remains conditional on the external evidence. Nothing here authorizes construction of an independence claim or treating a statistical interval as certain containment.

## Truth conditions

For eq, lt, le, gt and ge take the Cartesian product of the supplied nonempty rational sets. Return true when every pair satisfies the relation, false when none does, and insufficient evidence for mixed truth. This is conservative when an application knows further dependence constraints. For in-range the right operand is a fixed set. Return true for containment, false for disjointness and insufficient evidence otherwise. The reference is supplied by the consumer. No domain threshold is chosen by this repository.

In the [synthetic example](../research/limits_example.py) an observer establishes noncompletion through time 10. An eventual completion time known to exceed 10 cannot satisfy a deadline of 10. If the lower endpoint is included instead, equality remains possible. A separate meter may show exactly 10 units spent. If termination makes eventual completion undefined, use the undefined state. Losing the window record alone establishes no survival bound.

The [finite enumeration](../tests/test_intervals.py) tests all 27 shapes formed by three reference points and their open and closed variants. Each open cell and exterior ray has at least two witnesses, so a pair in the same cell can be ordered either way or equal. This test covers the listed fixtures. It does not certify scientific applicability, arbitrary precision limits or any downstream model. See [research scope](../research/discovery/limits.md).
