# Independent answers for measurement-index 1.0.0-candidate.2

Run `python -I second-oracle.py` with mi-candidate-second.zip beside the
script. Python's standard library suffices. The script checks ZIP SHA-256
`45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c`
before reading any members. Expected second-cases.json SHA-256 is
`f36035c920fb19c405182ca8f3ce31ff9cf30d786a4acd956f4ea0da0730f9c4`.

## Edition review

I compared knowledge.json by first alias (the specification alone lacks
one), checked stable IDs, and compared decoded record bodies by ID against
candidate 1 (ZIP SHA-256
`ecad73c7a3a74093508965265b181c73af5dc779efde73b952245cd14f22e8df`).
I read the revised foundation guide inside the specification. I adapted
foundation-oracle.py using its accompanying notes for unchanged cases.
I used no builder, Engine code or execution results.

- IDs, labels, aliases, evidence lists and links are unchanged. All 116
  product revisions advance to 2 under the new reading rule. Only 71 body
  digests change, covering the specification (guide and schema) and all
  70 operation descriptions. Allocation and source revision remain separate.
- Every profile entry advertises inspect with no computation. Six description
  routes restrict support to conditional description and explicitly refuse
  computation, including fit, optimize, prove, simulate, specialized-test
  and transcendental. The text also separates interpretation and premise
  failures from execution.
- All operations now distinguish conflict from missing support. Seven common
  routes retain Engine conflict status and null result. Six description
  routes defer to specialist diagnostic precedence. The other 57 preserve
  conflicting evidence and withhold dependent conclusions. This review
  checks the published instructions only.
- I verified attachment and projected body digests. For each of seven
  references I hashed the UTF-8 bytes of the decoded definition, preserving
  whitespace, before parsing. The parsed value encoded as sorted compact
  UTF-8 JSON with final LF has a different digest in every case. All 37
  reference uses match that second digest. These checks show internal
  consistency. They do not authenticate an upstream source.

## Oracle interpretation and limits

Each of seven operations has positive, negative, boundary and conflict
examples. All 28 expect unqualified results. The only evidence statuses
are policy and provisional. Conflict cases challenge a proposed reading
of the data. None exercises an actual conflicting evidence status, receipt,
malformed input, unknown ID or installed domain computation.

- lookup copies projected records verbatim. The pending subject 21 makes
  no holdout claim. The root has no links. Weighted mean remains distinct
  from ordinary mean despite shared dependencies.
- find uses folded alias matching, literal stars and full IDs. Mean
  matches two operations and one reference, ruling out a unique hit.
- compare uses projected digests and explicit equality decisions. The two
  theories share a kind, sample and operation differ, self-comparison is
  reflexive, and common metadata does not imply equal mean bodies.
- direct preserves source order and uses projected labels. Sample mean
  needs ordinary mean. The specification has no prerequisites.
- closure lists each prerequisite once in sorted dependency traversal.
  Search visits 21 before 02 by ID. Discover shares a single root across
  multiple paths.
- select and check accept 0 and the inclusive boundary 2, reject 3 and
  reject 9007199254740991 even if proposed as a latest-version sentinel.
  Uniform revisions preclude testing mixed or unresolved membership.

Because the projection supplies the inventory, literal records, digests
and labels, errors in those inputs can persist in the expected values.
This edition check makes no scientific approval or completeness claim.
