# Reconstructing the individual mean

Call `measurement.pooling.verify(raw, expected_digest, individual_bytes, grouped_bytes, system_bytes)`
with a [pooling request](../schemas/domain/pooling.schema.json), two
[sample records](sample.md) and their common unit system. Pin all documents
by canonical Commons Engine digests. The individual sample requests a
mean. The grouped sample requests a weighted mean of group means with
group-size weights. Supply one group identifier per eligible individual
in the membership map. Bind that choice of partition in the review.

Replay both summaries and rebuild each group size and exact mean before
accepting the aggregate. Check aliases, rosters, exclusions, identities,
scale, conditions and measurement meaning independently. Rounded summaries
require another supported method. Withhold results for open frames or
missing readings, memberships or weights. With complete inputs reject
empty declared groups, inaccurate summaries or sizes, and disagreements
with direct reconstruction. A closed empty roster with no groups has
undefined mean. Relative weights address a different target. No sampling
inference or variance estimate follows. Results require host review.

Each sample uses the finite sample limits. Rebuild group sums in sorted
individual ID order and check means in sorted group ID order using a
separate bounded rational budget. For unavailable individual data retain
the more limited conditional group calculation with its own evidence.
Do not claim a verified partition from aggregate information alone.
