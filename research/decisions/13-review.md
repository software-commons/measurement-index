# Independent review of MI-1 question 13

Reviewed commit e11cc4e847ffedd927b733bce2425239070f90f6 in a separate Codex execution (design_scope). UTC checkpoints on 2026-12-29 were 08:02:21 for the claim reading and 08:03:17 for the independent probes. SHA-256 of reviewed bytes follows.

- research/decisions/13.md A2E09544E283F527A80379F332207964BE2B97313773C790400D75AB213F8EAB
- research/discovery/experimental.md D18555CF3157CE976EDF9E786C60F1EE9C314193CBDECE998438584AE3397864

## Scope and substance

Pass for the research decision. Before reading the rationale I read all 18 linked revision statements and limits. Assignment determines which units could independently receive treatment. A distinct measurement record does not supply that property. Matching needs correspondence, blocking constrains nuisance variation and balance alone cannot establish identification. A recorded indication and the procedure realizing a result require separate checks. My period-only example gives early 6 and late 9 for both arms. B minus A is +3 under AB and −3 under BA. Equal weighting gives zero. Counting AB twice gives +1 without any treatment effect, as checked with exact fractions. A repeated record can therefore change the answer as well as inflate the apparent unit count.

I reused the existing source reviews and checked supported, independently reviewed dispositions for the 15 applicable claims, including revision 2 of design-pair, design-block and design-balance. No new source verification or authority is claimed. Randomization, masking, actual exposure and deviation requirements are bounded design judgments. The selected definitions give no causal guarantee. Two machines read twice still supply only one machine per arm. A scorer offset of one reproduces a true one-point contrast. Adding two only to B after A moves the equal-order contrast by one. With identical binary margins, agreeing pairs yield strict and inclusive probabilities 0 and 1, crossed pairs yield 1/2 and 1/2. No response in the unseen arm is determined by a single observed arm. Enumerating the four sign combinations gave identical C and interaction columns (1, −1, −1, 1). Reusing the larger error of +1 and −1 adds zero independent observations.

## Discovery

Pass at this scope. I checked the design and pair handbook windows, repeat follow-up, and causal and longitudinal first twenty against search.psv, design, inference, lineage and experimental logs. The family citation passes in summary-pass, distribution and inference-scope suffice at family level only. Correction and contrary checks include incomplete blocks, dependence and alternative identification assumptions. The unavailable crossover text and untranslated thesis supply no required premise. Neither a covariance estimator nor an incomplete-block recovery rule is selected. A competing estimator cannot eliminate the exhibited equal-data explanations without additional assumptions. Keep the separate longitudinal investigation open. Reopen for a new design, analytical method, source correction or changed warrant semantics.

## Implementation challenge

Pass for the stated comparison. From the repository, ../mi-env/Scripts/python.exe -B -m unittest tests.test_protocol tests.test_matched passed 13 tests. I also changed each of unit, period, treatment, block and conditions separately in event zero, added a distinct event, and reversed order in separate protocol examples. All seven exclusions survived an unrelated learning conflict. Disputing any one of the 35 applicable warrant occurrences separately gave insufficient evidence. Assignment, deviation policy and inventory are common. Order depends on chronology independently authenticating the ordered keys. An extra event needs its source. Changed values need their source and allocation, plus chronology for period or blocking for block. These conclusions depend on the host actually verifying the meanings specified in docs/protocol.md.

For isolated block, replication and site differences, disputing roster, assignment or matching withheld exclusion, as did disputed environment for site. An unrelated washout conflict preserved each established exclusion. This agrees with docs/matched.md. Distinct labels cannot establish independent replication. The sequence check detects departures and flags order risk without estimating effects.

No question 13 research blocker found. This assessment does not close the full operation and boundary inventory, protected approvals, separate research obligations or publication gates.
