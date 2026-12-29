# Independent change review of the 22 prior decisions

Bounded pre-seal review by Codex GPT-6, execution /root/amendment_review on 2026-12-29 UTC. Repository revision `31536259cc55c4136d9153ff8d0078d62b0db046`. The reviewer inherited project context. This is a change assessment of retained material. It is neither a blind source review nor a release decision. No new source acquisition, experiment, repository build, implementation challenge or downstream qualification was performed.

**Findings.** Two findings need revised text, three retain their text with a changed sampling premise, four challenges retain their finite witnesses and 12 searches retain their restrictions. One search, power, needs an explicit further exclusion. Every row needs a fresh link to its effective parents before transfer. All earlier reviews remain historical. No prior digest by itself establishes a new decision.

## Inputs and method

| Inspected object | SHA-256 |
| --- | --- |
| Candidate 3 archive | `815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b` |
| Evidence use resolution | `78244d15a2bdb1569f90d833f254c148fa0bff68e47a72063191cb98673a6e09` |
| Historical cold registry from 3efb23b | `bb334ec03a4470b34c407f97a50cecfc0f8da7a9d2a45bf11081f13e480554c5` |
| research/claim-links.psv | `a8d558854d7d0b292eb281460dd6cc4b3522e7e0539e385b5b0202b0f2cd0437` |
| research/decisions/challenges.psv | `2967845ffa9ef34b90d847556fe149e05a3d128efa5f0de4b0cea2605339ec26` |
| research/decisions/searches.psv | `923889f96e898a14f8df9280ca105f031cf2efe9ae246143d3d9be5e44499a45` |

I read the five decisions, review findings and corrections, assignment tables, scope notes and earlier search and challenge assessments. I used a separate standard-library traversal of the historical registry and ZIP bodies. For each selected row I compared the exact local revision bytes against the recorded claim digest. For each surviving link I checked the embedded claim digest and a matching use by the subject or one of the assignment's listed parents. A match establishes traceability only. I compared each candidate finding against its original decision text and checked direct uses against the effective subject basis.

Of 101 historical link occurrences, nine are superseded, 87 remain traceable and five are excluded. They count occurrences across rows, not independent observations. The five exclusions are sensitivity-units r1 for 08, I and search/power, sensitivity-cluster r1 for search/power, and inference-perturb r1 for search/prior. Only two of these are new removals from subject bindings in the use resolver. Search assignments require separate attention. Keep the distinction between unavailable reinspection and an adverse finding on the truth of an attribution.

## Subject findings

| Row | Required direct parents | Disposition and independent check |
| --- | --- | --- |
| 08 | None | Replace the citation with the proposed finite example. Group means 0 and 1 contribute equally to 1/2, while one zero and three ones give 3/4 over members. These are two targets on the same partition. Neither identifies a treatment effect. Retain 27 direct links with limits-detectability r2 and its supersession. No group trial attribution survives through sensitivity-units. |
| I | 08, 12, 13 | Use revised 08 and the six retained links. Keep partitions, sampling paths and the separate host warrant for independence. Enumerating all fair binary vectors with multiplicities (1,1,1,1), (2,2) and (3,1) gave variance 1/16, 1/8 and 5/32. The last gives 8/5 only under the stated inverse-size law. No empirical design effect or cluster correction follows. Earlier eight- and seven-link reviews describe their respective inputs only. |
| D | 02, 06, 08, 19 | Rebind revised 08. Retain text and five uses. Intersecting abc with abde yields ab. Relative to planned, attempted, successful and valid counts the shares are 1/4, 2/5, 2/3 and 1/2. This finite reconciliation requires no inference from group assignment. Preserve unresolved membership. |
| M | 08, 13, 14, 23 | Rebind revised 08. Retain text, five uses and the missing-control correction. For t=2, p=3, c=6 the contrasts are −7 and 5 with mean −1. Order balance cannot remove the residual here. Keep the overlap and assignment conditions and the distinct reasons for a missing mate and unknown control. No causal identification follows. |
| S | 08, 11, 22, 23, 24, 25 | Rebind revised 08. Retain text and six uses. Exact rational evaluation of 1−(99/100)^n at 2, 10 and 300 gives 0.0199, about 0.095618 and 0.950959. Replaying the same draw leaves 0.01. This conditional illustration requires no Ahn attribution or power planning rule. |

The historical I, D, M and S snapshots all bind 08 at `0a33fa9b270cd4544d6a3c9ee317198609b5ac5d4c28a66438301cdad81d60b2`. The scoped 08 text has digest `27f2e9e134b7b80b344f5f1ed4ec86d1922fc4f9219bb46a7af7fef732614849` and basis `5010f7833007cfd221e079845c549839a36483ada7c76f2b49acc8b30190af46`. The scoped I text has digest `8b55844f5f26e574c4444adade3e904eb1b79909d3f3e6dca06cebad0158159d` and basis `443645eeccbc0381e9863772be382eb4899f27541d5f53663777354467f4fcd9`. Revised I also needs an explicit link to revised 08. D, M and S retaining their previous text and basis cannot establish that new edge. Preserve original snapshots and record an external reviewed mapping over the actual scoped bodies, use restrictions and direct parent identities. Propagate that mapping through all assignments below. Keep the complete earlier group pins as historical evidence only.

## Challenges and discovery assignments

“Retain” below means the bounded content survives this change subject to the parent mapping above. Search dispositions describe discovery limits and do not supply evidence of their own. I did not repeat searches or verify their exhaustion.

| Row | Required direct parents | Disposition and limit |
| --- | --- | --- |
| gap/7 | 06, 08, I, D | Retain. Swapping fixed weights on 1,0 gives 3/4 and 1/4. The variance expansion has coefficients 10/16 for v and 6/16 for c. Require the appropriate frame and covariance. |
| gap/8 | 02, D, C | Retain. Three events may occupy one item. In the separate first-event example, exposure 2+6 gives 1/8 per unit-time and 1/2 units affected. Censoring adds no event. |
| gap/9 | 08, R | Retain. Enumerating 400 ordered pairs gives 39 with at least one high estimate. Selection changes the miss rate under the declared independent law. |
| gap/10 | 13, I | Retain. Two machines contribute three duplicate readings each. Squared weights sum to (9+9)/36 = 1/2 over independent machines. Six readings do not create six assignments. |
| search/causal | 08, 13, M | Retain target, overlap and joint assignment restrictions. Matching cannot warrant exchangeability. |
| search/design | 10, 13, M | Retain block, nuisance and order checks. Keep block and balance r2 and their histories. No fitted estimator or calibration claim. |
| search/detection | 08, S | Retain limits-detectability r2 for the specified discrepancy and risks. Exclude the disputed null labels and planning calculation. |
| search/equivalence | 08, 14, S | Retain both one-sided requirements within the reviewed model. Keep geometric containment and a separately calibrated difference test distinct. |
| search/longitudinal | 13, I, L | Retain the challenge to visit selection, order and shared ancestry through those parents. Import no covariance or estimating method. |
| search/missing | 08, 19, C | Retain alternative mechanisms and the limit of observed fit. No identification or imputation policy follows. |
| search/nonresponse | 08, 19, C | Retain separate sufficient factorization and posterior conditions, including parameter and prior restrictions. No converse or blanket ignorability. |
| search/pair | 13, M | Retain design-pair r2, actual correspondence and period and carryover checks. Equal counts or labels alone do not suffice. |
| search/power | 08, I, S | **Revise.** Exclude sensitivity-cluster r1 as summary-only and sensitivity-units r1 as withheld for unavailable reinspection. Keep only the assignment, repetition and dependence challenges under the revised parent findings. No direct source remains for this row. No external group-trial attribution, simulation claim, planning formula or universal design effect. |
| search/prior | 08, 24 | Retain the inference-dominance caution only within its stated perturbation. Keep inference-perturb r1 excluded. Separate checks are a local requirement. No posterior algorithm follows. |
| search/repeat | 08, I | Retain assignment versus reading identity via design-assignment and design-dependence. Require independent justification of replication. |
| search/sample | 08, D, I | Retain frame, weights and stage requirements. The stated single path (1/2)(1/4) gives inverse weight 8 before adjustments. No independence variance follows. |
| search/statistic | 06, 07, 08 | Retain the distribution and sample conventions, selection limits and review of unusual values. No universal outlier rejection rule follows. |

The historical search/power entry excludes only sensitivity-cluster. The historical authority-scope note and source-authority review still retain the separate section 1 attribution. Neither can restore the withheld use. Preserve them with a successor-specific override. The application of inference-scope to S remains limited to the separately reviewed conditional challenges. These checks cannot close publication gates, transfer evidence to omitted uses or authenticate the older source or experiment receipts.
