# Checking strict agreement of reference designs

Use [assess](../measurement/design.py) for one narrow question. Given
independently established findings for two methods, do the designs meet
all the reference's conditions for strict substitution? For example, two
quantile methods might have the same sample, inclusion rules, probability,
rank estimator, endpoints and tie convention. If one concerns transaction
cost and the other concerns duration, the quantities still differ.
Report an alignment violation. Even complete agreement on the seven
axes cannot reverse it.

This source adapter works with the scoped reference bodies. The
[inspection ZIP](../research/consumer-kit.md) predates the adapter.
It contains the context matcher only for this task. The adapter does
not change the identity, permitted actions or approval of an archive.

## Trusted inputs

First validate the product, evidence, owner and complete set of bodies
under the [reading rule](reviewed-foundation.md). Use the reference
body and its independently pinned canonical digest. The host must
independently assess the two exact methods, evidence and applicability,
including rights, qualification, freshness and withdrawal. Do not
trust a digest or capability list supplied by the pair. If a host cannot
verify the origin and scope of an assessment, stop before calling the
adapter. A host can verify an assessment that explicitly reports gaps.

```python
from measurement.design import assess

result = assess(reference_bytes, assessment_bytes,
                expected_body=reviewed_body_sha256,
                expected_assessment=verified_assessment_sha256,
                understood=host_meanings,
                resolve=offline_resolver)
```

Both inputs use Commons Engine JSON. The expected digests address their
canonical encodings. A body carries its definition text and design
rule. Each rule use includes the definition ID and canonical digest.
An understood meaning adds a slash and the axis key to that use.
Supply a set of meanings independently implemented and reviewed for
the requested use. An old rule or capability for the previous definition
cannot stand in for the current one.

## Pair assessment

| Required field | Meaning |
|---|---|
| profile | `measurement/reference-design/1` |
| body, design | Canonical SHA-256 of the whole reference body and of its current design rule respectively |
| pair | Exactly left and right method references, in order |
| evidence | Reference to the reviewed evidence record for this pair |
| admission | Exactly left, right and alignment, each established, violation, unresolved or unsupported |
| findings | One entry per named axis, each agreed, different or a [typed gap](context.md) with status and reason |

Method and evidence references each have a fully qualified id, positive
integer revision and lowercase SHA-256 in sha256. Preserve the original
assessment, source bytes and asymmetrical findings in the host archive.
The evidence record must bind both methods, the target definition,
basis for each admission and axis, any conversions, scope and limitations.
Supply a trusted local resolver taking id and revision. It returns the
exact nonempty bytes or None for an unavailable record. The adapter
checks all three raw digests. A mismatch rejects the assessment. Missing
records are named by role in missing. In that case the trace describes
only the submitted assertions. Neither agreement nor a violation can
be established from those assertions. Even a matching digest cannot
authenticate the host or establish the truth of the supplied findings.

Establish each method's individual prerequisites before reporting it
as established. For alignment verify a common quantity or construct,
compatible measurement scale, support, units and admissible transformations
for the pair. Include the reference-specific requirements in the
[seven decisions](../research/design-review.md). A known violation
defeats strict use. Unresolved includes absent or conflicting evidence.
Unsupported means the host cannot interpret the requirement. Never use
equal labels, equal numerical results or identical omissions to establish
agreement. Another use, such as linking different instruments, requires
its own reviewed rule.

## Reading the result

Malformed packets and scope substitutions fail before comparison. An
unknown profile or unsupported rule raises UnsupportedOperation. Within
this profile apply the first applicable row.

| Findings | Conditional outcome |
|---|---|
| Unknown required meaning or unsupported admission | unsupported-interpretation |
| Any missing method or evidence record | insufficient-evidence |
| A violation or any established axis difference | invalid-comparison |
| Unresolved admission or any remaining gap | insufficient-evidence |
| All three admissions established and every axis agreed | valid-comparison |

The report retains the pair, evidence reference, assessment digest,
body and definition digests, admissions, and [matching trace](context.md).
The trace projects one pair gap onto both sides. These entries refer to
one finding. Only the outer outcome answers the question. A valid result
establishes conditional agreement of these designs only. It confers no
authorization to use an instrument, pool samples, infer equivalence or
order observed outcomes.

## Reproduce the development results

Use the [third package and obligation report](../research/obligation-review.md)
and pinned Engine. Run the following in a byte-preserving shell.

```sh
python -B -m research.design_checks ../third.zip ../rows.json > ../design.json
```

The expected SHA-256 is
`aa6cd2c52eac35cecd24940b49ae6e1c300052abd48e2e038e528cfb45a27139`.
Each reference contributes four trials per axis, one agreement,
one prior rule, two mixed findings, one pair of violations, four missing
record trials and nine single admission changes. Across 37 axes and
seven references the 274 synthetic trials yielded 7 valid, 72 invalid, 123 insufficient,
65 unsupported and 7 rejected for stale rules. The fixture digests
address invented labels. No real method or evidence was admitted.
The [independent mathematical enumeration](../research/design-review.md)
counts a different population of abstract cases. No exhaustive
execution claim follows.

## Independent adapter check

The initial adapter relied entirely on the host to check byte availability.
An independent probe supplied an all-zero evidence digest with an assertion
of established alignment and obtained conditional agreement. The revised
adapter requires a resolver. The [separate challenge script](../research/design-oracle.py)
checks the successor quantile rule and the revised implementation directly.
From the project root with Commons Engine 1.1.1 installed run
`python -I -B research/design-oracle.py ../third.zip`.

The independent execution and local replay returned 32 records with digest
`e2ce351541b1ddb9271d656ec645bb515f14ef94dab53fae11b622297bea9e60`.
One was conditionally valid, four invalid, nine insufficient, three
unsupported and 15 rejected. In particular, the all-zero digest now
rejects available mismatched bytes and withholds judgment when the bytes
are absent. The reviewed script SHA-256 is
`e1bdc5120512771a27f75e62fdd5a44a541b15b59c69fd45df4d9b8897ee2e17`.
These are development checks, with no authenticated release decision.
