# Scalar diagnostic locations

This candidate convention applies to the [scalar reader](expressions.md)
for the two static checks below. Retain the exception class and complete
message for the pinned reader. Distinguish the reported location from the
field to inspect when correcting an input. Neither location licenses a
repair or continued evaluation.

| Failure | Class | Reported location | Field to inspect |
| --- | --- | --- | --- |
| Known operator with a present argument array of the wrong length | DataError | Operator object | Its args array |
| Literal with a well-formed but unknown scalar type name | UnsupportedOperation | Literal payload | Its sibling type field |

The operator and list together determine arity. The location identifies
the operation that rejected the list. For unsupported literal interpretation
the payload is the value the reader cannot interpret. Changing the value
alone cannot establish support for its declared type. Report the unsupported
type alongside the location. The reader does not assert the value is invalid.

Root paths begin at /result. Descending into an argument appends /args
and the zero-based index as separate segments. A referenced definition
uses /definitions and the exact key, escaping ~ as ~0 and / as ~1 in
that order. A literal payload adds /literal to the containing path.
A compiler rejection can occur in an unselected branch. Do not infer
an evaluation trace or an executed operation from that rejection.

This is display and interpretation policy for the declared reader.
It preserves existing messages. It does not prescribe diagnostic text
for another implementation. In particular, identifiers can contain
colon and space. Do not split human-readable messages to recover
machine paths. Derive the locations from the typed syntax and check
the complete diagnostic against the pinned reader when replaying.
Malformed objects, missing keys, non-array arguments, invalid type
names, budget failure and runtime errors have other checks. No general
pointer convention for those failures is established here.

Apply each row only when the reader reaches that check. Earlier structural
checks take precedence. A well-formed type name here is a nonblank string
within the reader's identifier byte limit. The direct reader can distinguish
an unfamiliar name from malformed data even when a closed schema would
reject that name before the reader runs. Preserve which layer rejected
the request.
