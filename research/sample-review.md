# Finite sample review

Can a reader compute the requested finite summary on the supplied frame
and refuse a result when membership, value, scale or method prevents it?
The [profile](../docs/sample.md) defines types, units, estimator choices,
mathematical cases, assumptions and limits. The caller chooses the target,
eligibility, grain, units, estimator and weights. No population inference
or desirability judgment follows.

A separate reviewer received the profile, schema and repository instructions
without the implementation or its tests. The [60 answers](sample-oracle.psv)
provide the operation, inputs, expected status, exact result when applicable
and reasoning. The frame lists a, b and subsequent letters in order. Count
uses dummy tokens for cardinality. A question mark denotes unknown and a
dash means unused or empty. Coordinates are synthetic and in one unit.
All references are placeholders. Never resolve them as qualified evidence.

Run `python -B -m research.sample_controls` with the pinned reader.
Preserve stdout bytes and require zero exit. The [adapter](sample_controls.py)
checks the answer sheet digest and compares the expected status and exact
rational value, requiring no value on refusal. Developer checks additionally
verify gap retention, unverified evidence, request identity, applicable
metadata and diagnostic paths. The developer also checks the exact
contributor IDs, one-based ranks and upper weight for the eleven successful
order calculations. In q07 choosing c instead of a preserves the numeric
answer but violates the stable tie order. The independent answer does not
grade every trace field, contributor or explanation.

The [operation briefs](operation-briefs.md) map conditional results to
supported arithmetic, insufficient inputs to missing, undefined results to
domain counterexamples and invalid inputs to malformed requests, including
semantic violations. For example, ordinal means and individual readings with
group-size weights violate the rules even when their fields have valid
shapes. A new estimator outside the understood vocabulary is unsupported.
The answer sheet cannot express duplicate IDs or contributions outside the
frame. Keep those separate [membership tests](../tests/test_sample.py).

This is a development exercise. Independent execution, authority checks,
scientific evidence for the selected measurement and actual membership,
additivity and denominator verification remain open.
