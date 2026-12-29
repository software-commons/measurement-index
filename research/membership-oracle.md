# Finite membership development oracle

Prepared independently on 2026-12-29 UTC. The PSV was checked at 10:04:37Z after correcting a numbering offset.
The base was software-commons/measurement-index at a495f085919596abf2ca727c5a8cbe7d964ee854
(committed 2026-12-29T10:01:53Z). I used docs/populations.md, schemas/domain/population.schema.json
and docs/operation-admission.md, with research/quantity-oracle.psv for format.
I did not consult implementation, tests or developer fixtures.

## Reading the scenarios

Use measurement/population/1 with frame F and closed basis "complete roster".
The universe is a,b,c,d. Give each opportunity its own ID for each of the five roles.
Rows r1,r2,r3 refer to a,a,b with repeat labels t1,t2,t3 and events e1,e1,e2.
Thus one event appears twice and two opportunities have no observation rows.
Count opportunities throughout.

Letters before ? are included, letters after it pending, and all remaining
universe IDs explicitly excluded. A dash means no included or pending IDs.
Each letter denotes a separate ID. Use sorted IDs. Unless overridden,
declare A and then B where shown as materialized predicates. The literal
universe is reserved and needs no declaration. Declare C if shown.
For U, I and D declare result R with A on the left and B on the right.
For P the result is A itself with op predicate. Give each declaration a
nonempty rule. Request one proportion of the result over universe unless
C is specified, with an estimand naming that comparison. Each numbered
variation starts fresh. Use a matching canonical digest for reader checks.

## Derivation and limits

For each ID take the included flag as the lower bound and the included
or pending flag as the upper bound. Apply OR or AND separately to both
bounds for union or intersection. For difference require definite A and
impossible B below, possible A and absent definite B above. Report pending
exactly where the flags differ. In D4 the lower set is a and the upper
set abc. An unresolved operand need not leave the result unresolved.

Fractions give included counts in numerator then denominator order before
reduction, with zero pending and an exact value. In missing cases count
distinct unresolved result IDs once and retain the known counts without
a point estimate. In case 3 of each operation the denominator has equal
size but omits a definite member. Case 8 violates the partition even if
a later operation could mask that ID. Error expectations concern class only.

For case 7 establish valid historical admission for the first request at
one fixed UTC second. Preserve the same grant, trust, reader, use, packages
and replay instant. Change only the request's frame field and check admission
again. The digest changes even though the arithmetic would be identical.
Withhold execution and release. This checks host scope binding separately
from population accounting.

These synthetic expectations cover selected contract branches only. They
establish no execution result, scientific validity, actual authority,
qualification, publication approval or exhaustive coverage.
