# C · Censoring and availability together

Use [19](19.md) for mechanism, ascertainment and the distinction
between selection and loss. Use [22](22.md) for timing. Reuse the
parents' discovery screens, including the exclusion of [censor
hits](../discovery/limits.md) 13 and 14 on distribution and rate
tests. Use the three dated revision 2 censor premises. The
revision 1 sensitivity and MAR premises constrain inference.
Evidence for a bound alone establishes no response mechanism or
inference. No fitted censor model is chosen.

## Last inspection

Suppose an event persists and is continuously ascertainable through
the last negative inspection L. Under the actual protocol the event
time T is defined, even if follow-up stops. With complete detection
T > L. If L belongs to a set with finite infimum a, every admissible
pair has T > a, regardless of whether a is attainable. One tick
of size 10 between floored endpoints gives L in (0,20). Both
(L,T) = (2,3) and (12,13) fit. By contrast a floored duration
of 10 gives L in [10,20) and rules out T ≤ 10. Neither supplies
a finite upper bound for T. An actual intervention preventing
the event can make that target undefined or change it to a
counterfactual. Do not silently censor in that case.

The [joint challenge](../../tests/test_ascertainment.py) projects
these constraints under synthetic receipts. The real host must
verify the projection and all [six premises](../../docs/observation-limits.md).
A timeout with verified noncompletion through 10 can exclude completion
by 10. If only the resource charge is known to be 10, report that
separately. A failed outcome or lost trace alone establishes neither
a completion time nor right censoring. Retain blocked attempts, invalid
runs, exclusions and unresolved observations separately. Reconstruct
selection and vary plausible missingness assumptions, even with equal
observed fit. Keep realised and everywhere restrictions distinct.

## Exposure challenge

Two items enter at time 0. One exits on an event at 2 and the other
is confirmed event-free through 6. Count one observed event, two
items and 8 item-time units at risk under this exit rule. The observed
rate is 1/8 per unit. The fraction with an event by 6 is 1/2 under
full ascertainment through their respective exits. If the second
trace ends at 3 instead, verified exposure is 5 and the observed rate
is 1/5. Its event by 6 is unresolved. The full fraction may be 1/2
or 1. Keeping just confirmed events as a denominator erases the
uncertainty. The test for a single target authorizes no pooling.
D separately addresses selection rules.

Stop at this conditional composition. Reopen for changes in detection,
ordering, support, eligibility or underlying evidence. No operation
qualification or domain intervention policy follows.
