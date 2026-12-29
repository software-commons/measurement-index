# Range, guard and Pareto development expectations

Prepared independently on 2026-12-29 UTC against software-commons/measurement-index
04d60943e56e01e9c41e671aeba47115ad3fbced. Counted the PSV at 10:18:20Z.
I used docs/observation-limits.md, docs/pareto.md, docs/operation-admission.md
and the observation-limits, pareto and rational schemas in schemas/domain.
The history oracle supplied the format. I did not inspect reader code or tests.

Use independent synthetic requests with revision 1 profiles, exact distinct
pins for distinct records, canonical bytes and independently expected digests.
Use rational integers over 1, brackets for included ends and parentheses for
excluded ends. Preserve every typed gap with its reason. Each row starts
fresh. Expected outcomes describe meaning, with errors given by class.
Conflict includes mixed membership in R8 and G8 and conflicting evidence
in P8. Mixed membership assumes the support itself is warranted.

## Range via measurement.limits.assess

Use one event, origin, clock, quantity, unit and population. Pin all scope
fields including timeline and protocol. Assume completed, succeeded, accepted,
valid, eligible and complete. Supply reason and receipt for observed exact
or bounded interval-censored readings. In R4 use unobserved and missing,
keep the reason and timeline and omit receipt and support. Assume the host
confirms authority, observation-scope, endpoint-support where applicable,
applicability, compatibility and analysis-rule for the exact request.
The reference is a fixed set. Even a single shared endpoint rules out
disjointness, but cannot establish containment of the rest of R8.

## Guard and Pareto via measurement.pareto.assess

Pin consumer, scenario, roster, comparison and uncertainty rule. Each
alternative has its own subject and evidence. Pin measure, unit and
mathematical direction for each coordinate. Assume approved roster, scope,
orientation, compatibility, uncertainty and guards for the request,
including explicit review of no guards for P. These approvals warrant
the recorded gaps as gaps. They supply no missing coordinates.

G uses (x,t) with x minimized and t constraint-only under a pinned rule
allowing t <= 2. Use a=(1,2), b=(2,1), c=(0,3). In all comparisons a and b
pass and a dominates b. In G2 c dominates both. Otherwise omit c from
the pair basis. G3 retains a definite disqualification. G4 and G8 leave
an incomplete omission, so the a,b comparison only supports a conditional
frontier. G8 has a bound, with no missing coordinate.

P uses (x,y) with x minimized and y maximized, a=(1,3) and b=(2,2).
Keep mathematical directions unchanged when reversing preference in P2.
P3 permits both a strict x advantage and a tie for a, with y always equal.
Neither an opposing gain nor guaranteed dominance follows. P4 and P8
have no surviving pair or comparative frontier.

## Admission

For each case 7 first establish historical admission of case 1 with the
installed reader, supported features, authenticated packages and receipts,
and trusted scientific decision at one fixed valid UTC second. Keep that
instant, use, decision, reader and all other host inputs fixed. Change
only the stated Boolean or preference in the request and recompute its
digest. The changed input cannot use the original grant. Stop before
calculation and release. For an admitted replay require matching start
and refreshed finish checks. Replay supplies no current authority.

These are synthetic predictions only. No execution result, scientific
validation, qualification or publication decision is claimed.

## Additional host conflicts outside the PSV

Keep the exact R1 bytes and all other reviews favorable. Conflicting
endpoint-support review leaves the reading unwarranted. Expect unresolved
evidence and no Boolean despite arithmetic containment. With exact G1
bytes and only the guards review conflicting, expect unresolved evidence
for the comparison and no frontier. Withhold any affirmative screening or
pair decision. Both conflicts concern the host's evidence for a premise.
R8 and G8 instead admit the evidence and have realizations on both sides
of the predicate.
