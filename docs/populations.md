# Finite population accounting

Development contract only. Call `measurement.population.account(raw, expected_digest)`
with a Commons Engine document and the digest of its canonical encoding.
See [schema](../schemas/domain/population.schema.json) and
[synthetic inputs](../tests/test_population.py). Consumers must preserve the input with the report.

The frame defines one opportunity grain and one identity space. Each opportunity
has one label per role. Roles are counted across the whole frame. The observation
table uses distinct row IDs and may refer repeatedly to one opportunity or event.
It need not supply all the evidence for a predicate. A reader must never use the
row count as a replacement denominator. Label counts convey no independence claim
or effective sample size. Designs with varying role membership within one
opportunity require a richer design record.

Supply a closure declaration with its basis or a reason the frame is still open.
Frame, rule, basis and estimand names are local references in a pinned input.
This operation does not authenticate their external referents, test the scientific
merit of a rule or infer closure from the absence of more records.

Each materialized predicate partitions the entire declared universe exactly
once into included, excluded and pending IDs. Exclusion only means nonmembership
under that predicate. Its reason and the original event state remain in the
source record. No implicit nesting applies. A failed attempt can belong to both
the attempted and valid populations. Later declarations can combine earlier
sets or the reserved `universe`. For lower and upper membership bounds, union
and intersection act on corresponding bounds. Difference subtracts the upper
right bound from the lower left bound and vice versa. This enclosure can retain
uncertainty for correlated expressions such as an unresolved set minus itself.
It makes no assumption that unresolved decisions are independent.

For each proportion, a definitely included ID definitely outside the denominator
invalidates the request even if counts agree. Open frames or pending memberships
yield insufficient support. Otherwise zero opportunities give an undefined
proportion. Return an exact conditional fraction for a nonempty denominator.
Included counts follow numerator then denominator order. Pending count covers
distinct unresolved IDs across both. One success among two attempts from four
assignments gives 1/2 per attempt and 1/4 per assignment. Preserve both estimands.

Malformed and inconsistent requests raise DataError. Unfamiliar profiles,
operations or exceeded capacities raise UnsupportedOperation. Tables, arrays
and declarations are limited to 4096 entries each and declared sets to 65536
included or pending memberships in total. Identifier limits follow the scalar
profile. Sets in reports use sorted IDs. No cross-frame comparison is authorized.
