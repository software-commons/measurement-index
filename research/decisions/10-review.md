# MI-1 question 10 independent synthesis and implementation review

Execution calibration_scope, Codex, 2026-12-29T07:39:32Z to 2026-12-29T07:40:53.8800346Z UTC.
Candidate 2164ea2ee3cc8fb50dbb6f44b411479ad78bd38c
- research/decisions/10.md SHA-256 cd417c9977f0a2a4556aeef3418ef2e8d3cf6fa8484c38a0c86f5051ab5a8e09
- research/discovery/calibration.md SHA-256 63bf0a76eeadbc6a3fb40f08c6abc26ea982c8ee1bd2d97a5b10a300633c67b5

## Scope and discovery pass for question 10

I reviewed the 14 linked revision statements before the synthesis and reused existing independent source assessments for 13 active revisions. The June 2012 design-block revision 2 supersedes the undated first version. This review supplies no new source verification, publication qualification or operational approval.

The metrology, resource, design, handbook, unit-citations and calibration logs cover the trace, precision, design and clock screens for this decision. VIM to NIST is a dependent citation. The interval and drift checks challenge a fixed schedule and automatic instrument attribution. The nanoBench forward screen and alternative overhead methods limit transfer. The inaccessible POSIX page, ISO abstract and incomplete-block lead do not control these exact claims. Retain wider design and reproducibility work under 13 and 12. I found no material unresolved lead for this bounded question.

## Scientific reasoning passes within scope

Before reading the decision I tested a target of 5, indication 7 and estimated correction 2. Increasing displacement by 1 leaves residual 1 after correction. A contrast of 6 permits effect and period contributions (6,0) or (0,6). Endpoints 1/8 and 7/8 both floor to zero. Withholding one of two necessary paths blocks positive support. The chain needs both calibration relations and uncertainty at each step. Fitness and confounding require separate judgments.

For equally weighted readings 5,7,9 and corrections 1,2,3 the corrected population variance is 2/3, matching 8/3 + 2/3 − 2(4/3). A change of additive overhead from 3 to 5 adds 2 to the difference. A shift contrast of 2 remains compatible with either target or instrument change. The profile delegates actual inventory completeness, calibration merit and dependence evidence to the host. No device approval or causal inference follows.

## Challenge fails pending a correction

The six test_calibration.py tests passed with ../mi-env/Scripts/python.exe -B -m unittest discover -s tests -p test_calibration.py. An additional missing parent blocked traceability. A changed input label a/b~ escaped to a~1b~0 and invalidated old approvals.

In research.calibration_example.example() set links.right.parents.standard.time to q(10), the shared link's excluded upper endpoint. Set time_basis to None, encode and assess with every available binding supported. Both traceability and use return excluded. With an intact request and only /time_basis conflicting, the same exclusion occurs. A conflict on the use value or shared conditions also leaves the exclusion intact. The numerical outside_interval diagnostic is correct. Its interpretation depends at minimum on a supported common time basis. The unconditional promotion of expired to excluded in measurement/calibration.py violates research/boundary.md and the plan's minimum sufficient premises rule at line 367. A conflict on fitness alone is immaterial to an otherwise established interval exclusion.

Keep the diagnostic, specify and require support for the premises establishing this use, scale and interval before relying on that exclusion, and test missing and conflicting essentials alongside unrelated gaps. Retest the changed profile and decision independently. Question 10 remains open for this implementation challenge.

## Reassessment passes at 607a8f52382451a1867e7ef29f72764fb354e1c8

Retested 2026-12-29T07:41:33.6044207Z UTC. Both decision and discovery SHA-256 values were rechecked and unchanged. The updated schema, documentation and evaluator require explicit validity evidence. The inventory warrants the paths and uses. The evaluator distinguishes numeric mismatches from exclusions established by all eight applicable premises. All seven targeted tests passed.

I separately replayed the upper-endpoint counterexample. Conflicting time basis, timed value, source conditions or validity each now yields insufficient evidence on both outputs. Conflicting fitness leaves the established exclusion intact. With a second mismatch on input a at 12 and conflicting shared validity, only a remains decisive. Removing the common time basis then makes both inconclusive. The original defect is resolved. Scope, discovery, substantive reasoning and the question-specific challenge pass at this revision. No further blocker found for 10. This does not close other questions, exhaustive branch qualification or protected approvals.
