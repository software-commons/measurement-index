# History, time support and endpoint change development oracle

Prepared independently on 2026-12-29 UTC. The PSV was counted at 10:11:00Z.
Base software-commons/measurement-index 21d184d6b8c0fe9f989c0053175e3e55ce343c12.
I used docs/history.md, docs/time-support.md, docs/change.md, docs/reuse.md,
docs/operation-admission.md and the history, time-support, change and rational
schemas in schemas/domain. The membership oracle supplied the format.
I did not consult reader code, tests or developer fixtures.

Each row starts fresh. Use revision 1 profiles, consistent synthetic pins
with distinct IDs for distinct records and canonical document digests.
Write integers as reduced rationals over 1. Recompute reader input pins
for each variation. Error expectations specify only the class.

## Sequence via measurement.history.trace

Use one subject, clock, method and population. Give each occurrence its
own observation and revision. In array order use root r at 0, then a from
0 to 3 and b from 0 to 2 each inheriting r, then c from 3 to 4 inheriting
a and b with reconciliation. Bind exact parent revisions. Use an actor
and role, distinct transition pins, empty interventions and one charge
A, B or C respectively. The fork at r has successors a and b.

Letters in inherited and added lists denote sets of individual states.
Retain each added state's observation and its own charge once. The closure
of c is r,a,b,c. Removing the closure of a leaves b,c even though b ends
at 2. The closure of a lacks b, so b to a is a broken baseline selection.
S4 is a host precondition only. The contract defines no missing-history
reader result. Do not invoke trace, synthesize a root or treat absent bytes
as malformed supplied JSON.

## Interval via measurement.temporal.coverage

Use one aligned clock, time unit, period covering [0,9), scope F, activity,
resource kind, identity rule, equal effort rule and coverage evidence.
Lowercase tokens are events of revision 1 and capitals are resource IDs.
Missing is empty except in I4. Retain merged supports. I1 and I3 have
union [0,6) and the two original per-resource intervals. I2 has [0,6)
and [8,9) both globally and for P. In I4 keep only [0,4) and the missing
token with reason. All figures there are for known support alone. Never
close the missing interval at a censoring bound.

## Delta via measurement.change.change

Use S1 and its two distinct observations in order r then c. Pin a delta
assessment, matching rule and use, with understood meanings, relevant
subject, method and population, and evidence for all required matches.
Assume no unresolved dimensions. Use one common ratio unit in the pinned
system and one shared projection pin. Declare continuous support over
all added edges with evidence unless overridden. D3 supplies evidence
of a break instead. D4 keeps the observation and projection with a typed
gap. Retain assessment and conditional scope. Outcome descriptions express
contract meaning, without prescribing literal reader strings.

## Historical scope

For each case 7 establish historical admission of case 1 at a fixed valid
UTC second. Keep the original trusted decision, packages, receipts, use,
reader, related inputs and replay instant. Change only the named field.
The changed request must fail admission before execution and release.
These are scope checks. The replacement by itself remains structurally
valid. Historical replay confers no active authority.

These synthetic cases predict selected outcomes only. They establish no
observed behavior, scientific validity, qualification or publication right.
