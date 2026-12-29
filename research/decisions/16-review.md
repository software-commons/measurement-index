# MI-1 question 16 independent review

Codex /root/vector_scope, inherited model, 2026-12-29T08:48:17.1486078Z UTC. Reviewed software-commons/measurement-index commit 450c2ea035b0d14a580a5fc4eab2d97cfe0076af. SHA-256

- research/decisions/16.md 5ee4cd3f2dc1c7a08515c381281f3d19019cde4fef5f166866216dba54d6ad40
- measurement/covariance.py b2ce7d9a1bf8ee63ebb56191d84badab97a7c135761c8551dbdfb6405cef0d56
- measurement/linear.py 262aec0bb588bfb694efe52ad1a1a65e602823aacfaf3da8f8f0668f4d48edc3
- measurement/pareto.py 399d31319164af27884ca9ab07cfed87559b66ac14ae1ed1e7e048e93501e14c
- tests/test_basis_change.py 8eb28db3a6e33e95a0a2afa1dfaaf2ab0091e1f73baa21bf74723ed34510f021

## Discovery and substance pass within scope

I read the 11 linked statements and contracts and calculated a separate adverse example before reading 16.md and its discovery rationale. Ten retained claims have matching SHA-256s and supported conclusions in both prior executions. The supersession event targets gum-propagation revision 1. Only gum-propagation-r2 supports revision 2. Reused existing source reviews without reacquisition.

For model, index and dependence searches I checked the uncertainty, propagation, composition and orientation follow-ups. The 102 backward chain, GUM-6 forward check and correction searches address the distinction between exact linear propagation, local derivatives and implicit solvability. The handbook citation checks and dependence lead dispositions suffice for overlap and attribution. The Deb citation and contrary pass applies to the objective order after eligibility screening. Unavailable method selection material supplies no premise. No open lead identified for these limited uses.

With independent equiprobable signs a,b, enumerate X=(a,2a+b), Y=(X1+X2,X1−2X2). Directly averaging four outer products with Fraction gave covariance triples (11,12,22 positions) of (1,2,5) and (10,−11,13). Both propagation and reverse using rows (2,1)/3 and (1,−1)/3 matched. This numerical check treats the inverse in compatible coordinates. The committed test additionally reverses units. For the author's example (X+Y)(X−Y) has expectation 4−9 for centered inputs, even at perfect correlation. The inverse restores each component by cancellation. Contrasting (2,0) with (1,1) gives opposed gains, but the first transformed coordinate ties and the second favors the first alternative. Preserving the original order requires transporting preferences. A projection has no automatic ranking authority.

## Schema and targeted computation pass

The linear and covariance schemas require named nonempty bounded maps, evidence pins and explicit value or gap cells. The reader checks exact shape, unit pairing and covariance constraints. Physical basis and admissibility remain external obligations of the pinned mapping evidence. Matching labels cannot prove them. My unilateral relabel failed with DataError and a rank operation raised UnsupportedOperation. Pareto comparison preserves unresolved pairs and tests strict gain separately. Incomplete covariance checks give no completion guarantee.

I ran ../mi-env/Scripts/python.exe -B -m unittest on tests.test_basis_change, tests.test_linear, tests.test_linear_sensitivity, tests.test_covariance, tests.test_pareto, tests.test_uncertainty, tests.test_uncertainty_limits, tests.test_agreement, tests.test_historical and tests.test_matched. All 54 passed.

## Impact on 09, 14, B and M

Standalone propagation now rejects conflicting digests for the same evidence ID and revision before evaluating gaps. A distinct revision with a different digest remained conditional. I repinned the enclosing 09 budget after introducing the conflict and saw DataError at /pins with both complete and missing coefficients. The budget already checked both references together later. Earlier rejection can change diagnostic precedence on multiply defective requests. No valid budget result changes. Agreement imports only the unchanged _validate function. Neither 14 nor B or M depends on the new call. No scoped decision needs reopening for this change.

No blocker for this bounded synthesis and implementation review. Full branch coverage, protected approval, qualification and downstream proofs remain separate.
