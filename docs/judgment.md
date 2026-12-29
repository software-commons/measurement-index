# Anchored single-item judgments

Development operation `measurement.judgment.compare(raw, expected_digest, left_bytes, right_bytes, mapping_bytes=None, supported_links=frozenset())`
takes a [request](../schemas/domain/judgment.schema.json) pinned by its canonical
Commons Engine digest, two [rubrics](../schemas/domain/rubric.schema.json)
and an optional directional [recoding](../schemas/domain/scale-change.schema.json).
The caller must resolve each evidence reference and check applicability.
A successful conditional comparison has no authority to validate an instrument.

## What a rubric describes

Give each code a nonempty anchor. A nominal list declares membership only.
For an ordinal scale, list the codes in increasing order. Only the order
counts. A code named 9 can precede a code named 1. Neither numerical distance
nor desirability follows from these strings. Bind language, use, construct,
population, validity, administration, instructions, manual, scoring, rater
training and monitoring. A new instrument or translation has its own digest.

Each observation binds the rubric, population, administration and full
expected panel. Use one pinned rater record per roster ID. Keep the rater's
original code or typed gap. Retain a disagreement even if a third response is
missing. Only complete unanimous panels yield a category here. No majority
vote, exclusion of dissent, consensus editing, imputation or numerical
interrater reliability calculation is implied. A different procedure needs
a separate declared method. Preserve original ratings after adjudication.

## Interpreting an outcome

Both manuals must permit the operation. Nominal equality and ordinal
comparison can be meaningful under an applicable rule. Averaging category
codes is excluded. An unfamiliar operation yields unsupported interpretation.
A grounded exclusion yields invalid comparison. An unsupported use,
administration or population match, unresolved panel or absent cross-form
evidence yields insufficient evidence. A valid result compares left to right.

For different rubrics, require a declared link status. A supported link must
bind a warrant for both forms and the specified use, its uncertainty and a
complete bijection from left to right. The reader checks both ordered domains,
the map and its digest. Numeric sorting, reversing an ordered mapping or
silently reusing the same labels across versions cannot substitute for that
link. The profile does not compute psychometric equating. Unsupported mappings
require their own evidence and interpretation capability.

Mapped and incompatible links require an independent host decision. The
first call returns a link binding computed over the profile, ordered left
and right rubric digests, operation, use and full link record. The host
checks the exact evidence and passes only independently supported binding
digests in `supported_links`. A binding by itself is never approval.
Changing either rubric or the link inputs invalidates that support. Use
fully qualified identifiers throughout. The same record identity and
revision must resolve consistently across both panels and their rubrics.

For example, if observers using the same manual assign the first category to
one response and the second to another, the first is lower under that rubric.
This does not establish a particular difference in ability or even support
the intended inference about ability. That step requires independent evidence
for the proposed construct, population and use. See [research scope](../research/discovery/instruments.md)
and [synthetic checks](../tests/test_judgment.py).

Retain the pinned input, rubrics and any mapping for replay. The current
profile supports up to 4096 categories and 4096 raters per side. Exceeded
capacities or unknown profiles raise UnsupportedOperation. Contradictory
identities, undeclared categories, malformed links and other invalid records
raise DataError.
