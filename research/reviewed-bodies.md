# Scoped body review

Input is the [use resolution](use-resolution.md), plus the three exact
candidate-inputs, branch-decisions and reference-assessment reports used
to make it. From the repository root in the pinned reader environment,
with the files in the parent directory, run this Python check.

```python
from pathlib import Path
from commons_engine import digest, encode, parse
from jsonschema import Draft202012Validator
from measurement.reviewed import check
from research.reviewed_bodies import prepare, SCHEMA

names = ("candidate-inputs", "use-resolution", "branch-decisions", "reference-assessment")
reports = [parse((Path("..") / (name + ".json")).read_bytes()) for name in names]
entries, bodies, sources, tasks = prepare(*reports)
grammar = parse(sources[SCHEMA].encode())
Draft202012Validator.check_schema(grammar)
validator = Draft202012Validator(grammar)
for body in bodies.values():
    validator.validate(body)
result = check(bodies, owner="software-commons/measurement-index",
               expected_digest="b7b6811521bd59124e03d8eab641ea5d514bfe56d75140b3a3808c6724820399")
print(result["admission"], result["uses"], result["pending"])
```

The pin addresses the canonical object keyed by selector. Preserve opaque
identities in the distribution. Schema validation checks the body shape.
The [cross-check](../measurement/reviewed.py) then checks occurrence
consistency under the trusted set digest. A supplied digest cannot attest
to its own source. The [reading rule](../docs/reviewed-foundation.md)
governs interpretation. Expected output is inspection-only, 2359 uses and
one pending subject, 21. Its 26 preliminary links have no finding or basis.

An independent development reviewer compared the 116 bodies by opaque ID
against the prior ZIP. The two amended theory bases agreed with independent
reconstruction. The remaining 36 theory findings were unchanged. All
1,919 control occurrences matched the 573 control decisions. Seven new
definition revisions preserved the mathematical fields and changed only
revision and scoped uses. The 37 design axes retained their meanings after
rebinding to the successor. This comparison covers the body digest above.
The reader and distribution still require separate qualification.

The joint tests also recompute a digest after each synthetic mutation to
check that an otherwise well-pinned stale design, transferred role, lost
limit, fabricated pending finding or altered amendment fails the internal
checks. Independent digest trust is tested separately. The generated
schema SHA-256 is
`c46ccdb0dd0bae4a6a5f4cc040ffd8ae872ba95ff5261a08af87a9ee9d3967f2`.
