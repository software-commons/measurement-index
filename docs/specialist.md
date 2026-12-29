# Describing specialist procedures

Development interface `measurement.specialist.inspect(raw, expected_digest, understood=..., decisions=...)` accepts the [descriptor schema](../schemas/domain/specialist.schema.json) using Commons Engine canonical JSON. See the [synthetic publisher](../research/specialist_example.py) and [inference research](../research/discovery/inference.md). This is an inspection of method declarations, independent of any particular observations.

## Contract

Identify a procedure as fit, optimize, simulate, transcendental, prove or specialized-test. Pin the target, mathematical meaning, applicability conditions, uncertainty, precision, algorithm revision, implementation, environment, verification procedure, refusal rules, reproduction requirements and limitations. A hypothetical procedure can reference an explicit record of unavailable implementation. Its implementation decision must remain unresolved. Never treat that record as executable support.

Name 1–64 inputs and 1–64 outputs. Each references its meaning, shape, scale, unit, domain and availability policy. Include explicit inapplicability records when a concept has no scientific meaning for a port. The signature covers required parameters and typed outputs, including nonnumerical outputs such as certificates. Record implementation-specific stopping criteria, seed policy, convergence, error bounds, dependencies, versioned environment and uncertainty propagation in the corresponding contract records.

| Operation | Required specialized content | Reason to withhold an external result |
| --- | --- | --- |
| fit | Model, estimand, data support, estimation criterion and diagnostics | Target unidentifiable under the stated assumptions |
| optimize | Objective order, feasible region, solver, tolerances and witness | No supported feasibility or optimality evidence |
| simulate | Initial state, dependence, random source, seed stream, repetitions and error assessment | Unsubstantiated precision or missing state |
| transcendental | Domain, branch, approximation and rounding bounds | Branch ambiguous or error outside tolerance |
| prove | Statement, assumptions, logic, proof object and independent checker | Statement changed or certificate unverified |
| specialized-test | Hypothesis, sampling and assignment units, reference law, multiplicity and decision rule | Unverified design assumptions or altered testing family |

Supply 1–64 assumptions, each with a condition, evidence, challenge and failure consequence. Add domain-specific ones here without changing the common vocabulary. Address each of four questions explicitly or pin a rationale for inapplicability.

- **Missingness** records the mechanism, pattern scope, parameter relationship and inferential framework. Distinguish qualification for one observed pattern from a property across possible patterns.
- **Causality** records the estimand, treatments, assignment, overlap and confounding. A numerical difference between matched rows alone cannot establish these premises.
- **Bayesian analysis** records the prior, likelihood, dependence between prior components, perturbations and diagnostic interpretation. Record the sensitivity of the actual quantity of interest.
- **Identification** records the parameter space, observable law, identified set and assumptions. Specify what can be bounded when a single value cannot be recovered.

## Interpretation

Every reference carries an ID, revision and digest. Require 1–64 named semantic features. The host supplies a set of digests of canonical feature references and independently reviewed decisions keyed by binding(descriptor digest, premise). Validate actual referents outside the inspector. The contract and signature checks cover the declared mathematics, types and completeness of the feature inventory. Assumptions, numerics, reproduction, implementation, verification, applicability and limits need separate reviews. Review every question, even an inapplicability rationale, and every named assumption. Any revision requires fresh bindings.

The report preserves the descriptor, declared_applicable list, unmet features and all decisions. Only an independently established exclusion of applicability gives inapplicable. Otherwise unsupported interpretation takes precedence over a failed premise, then insufficient evidence for conflicts or unresolved decisions. Complete support yields conditional-description. No interpretation authorizes a calculation. All six operations always return unsupported-computation and inspection-only. No implementation is loaded and no output value is emitted. An external application needs a separate capability decision and evidence for the exact run, inputs, outputs and scientific use.

## Interpretation result names

After structural validation apply the first matching row. Keep all premise
decisions in the report even when a higher priority condition decides.

| Condition | interpretation |
| --- | --- |
| applicability excluded | inapplicable |
| required feature missing or decision unsupported | unsupported-interpretation |
| any other premise excluded | failed-premise |
| unresolved or conflicting decision | insufficient-evidence |
| all supported | conditional-description |

A missing required output unit reference raises DataError before any
interpretation. Use an explicit inapplicability reference for a unitless
concept such as a proof certificate.

## Small counterexamples

The [tests](../tests/test_specialist.py) use finite arithmetic to challenge interpretation. They do not run the referenced procedures.

1. For two equally weighted units with ordinal potential values 0 and 1 under each condition, pairing identical levels gives weak and strict benefit probabilities 1 and 0. Swapping the control levels preserves both marginals but gives 1/2 and 1/2. The marginals alone cannot select a pairing.
2. With a likelihood ratio of three and prior probability p, the posterior probability in a two-state example is 3p divided by 3p + (1 − p). Changing p from 1/10 to 1/2 moves the answer from 1/4 to 3/4. This demonstrates dependence on the prior without choosing an acceptable one.
3. Let X always be observed and Y be binary. Set the probability of missing Y to 1/2 at X = 0, and to 1/4 or 3/4 according to Y at X = 1. For a realised record with X = 0 and Y missing, both completions give the same probability. This fails for the other X value. A realised condition cannot warrant the stronger universal claim.
