# Agreement and strict order on a fixed roster

Call `measurement.paired_ratings.summarize(raw, expected_digest, rubric_bytes)`
on the [request](../schemas/domain/paired-ratings.schema.json) and the
pinned [rubric](judgment.md). See the [example](../research/ratings_example.py).
The contract retains two distinct named raters on 1–256 distinct
observation records. Use one administration, population and rubric.
Check roster completeness, observation and rater identity, training,
occasion, order, monitoring, missingness and uncertainty separately.
The reader checks exact pins. It cannot detect omitted rows without
external roster review. A different panel or rubric requires a separate
design. Do not join instruments by display code.

Keep original ratings before consensus. When equality is permitted
report exact matches over all rows. For permitted order, take each
unordered pair of rows once. Compare within each rater by the rubric's
declared order. Classify as concordant if both changes have the same
strict direction, discordant if they oppose, or tied on the first,
second or both raters. First means first in sorted rater identifier
order. Reversing the two rows reverses both directions, preserving
the class. The five counts exhaust n(n−1)/2. Report concordant over
concordant plus discordant, explicitly conditional on both comparisons
being strict. With no such pair the fraction is null and undefined.
Retain all tie counts. No label subtraction, tie breaking, adjustment
for chance, population inference or independence of pairs is assumed.

A missing response or typed gap withholds both summaries. Scope
mismatches take precedence with all gaps retained. Repeated identities,
alias digests and structural contradictions fail validation. Size
limits or unknown profiles are unsupported. Counts use at most 32,640
pairs and the reported fractions are reduced exactly. Output describes
the submitted roster only. Evidence remains unverified. No automatic
assignment of a final category or qualification of a reliability method.
