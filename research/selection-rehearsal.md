# Isolated evidence selection and withdrawal

This exercise connects the pinned [SCES and interpretation procedures](../docs/governance.md)
to the [third inspection package](scoped-package.md). It exercises the actual
index registry, with no production selection, enrollment, tags, authorization
or downstream experiments. It does not close the [scientific obligations](obligation-review.md).

## Reproduce

Use the project environment with the exact Commons Engine installed for isolated
Python, both pinned organization checkouts and the complete source Git history.
Provide the reviewed use-resolution JSON and candidate 3 ZIP as external inputs.
The programs check their digests. All output paths must be fresh and outside
the project. Run from the project root.

```sh
python -B -m research.selection_lab ../selected ../sces ../use-resolution.json
# Set PIN to the full qualification digest printed on successful SCES exit.
python -B -m research.selection_projection ../selected ../use-resolution.json "$PIN" ../third.zip ../local.zip
# Set ZIP_PIN to the independently checked archive digest, distinct from the document digest.
python -B -m research.active_traces ../selected ../commons-policy ../third.zip ../local.zip "$PIN" "$ZIP_PIN" > ../selected-traces.json
python -B -m research.selection_withdrawal ../selected ../withdrawn ../sces ../commons-policy ../use-resolution.json ../third.zip ../local.zip "$PIN"
```

The first command fetches one local source into a detached repository
without configuring a remote. It creates a selection only there. SCES
checks the base history and builds the artifacts twice. A new assessment
time changes the selection and report digests. Always take the expected
digest from a trusted build, never from a package claiming its own authority.
The comparison checks the input closure, claim bodies, identities and
research and review records. The protected validator remains responsible
for scientific record eligibility and artifact generation.

The second command makes a distinct local edition. Only the common
source, edition fields, an added limitation and the exact evidence
bindings change. The common evidence status describes SCES support for
the particular claim revision. It confers no rights to broaden its use.
All domain attachments retain the reviewed restrictions. The policy entry
remains separate. Neither the earlier archive nor the current project
gains an active selection.

The [trace check](active_traces.py) calls the pinned interpretation
checker with the active pointer and report, without fixture mode. It
allows the reviewed third projection with selected claim status, bound
source and edition, and the optional exact rehearsal limitation.
Require the original document digest after reversing only those edits.
Check the embedded texts against the registry and the decoded claims
against the selected artifact. Any other change requires new review.

Replay the independent [case](third-cases.json) and
[trace](trace-expected.json) expectations under the selected identity.
Require each complete response to match the earlier one after replacing
the identity and fetching the same evidence keys at their selected
status. Keep the full search population audit separate from the
evidence shown for matching records. Check selection, advisory,
embedded sources and package again before returning the report.
Use immutable inputs in controlled custody throughout. Endpoint checks
alone cannot detect a temporary change followed by restoration.

The last command makes a new detached checkout, records the active
predecessor in its local history, adds an advisory covering all selected
claims and archives the local pointer. It tests refusal both before and
after removing the pointer, runs SCES against that predecessor and
rechecks the original in the first checkout. The historical check uses
the earlier state explicitly. Offline possession alone says nothing
about current authorization.

## Measured rehearsal

Source `b71d3d5cdc4644060b8e86d856e8cd270937633b`, local edition
`1.0.0-rehearsal.1`, evaluated 2026-12-29T17:49:49Z. SCES returned all
five passing gates in the double build. There were 245 registered claims,
218 selected, 251 dependency edges, 436 verification summaries and
1,264 distinct input paths. Selection was limited to the
[reviewed scope](use-resolution.md).

| Object | SHA-256 |
|---|---|
| Selection | `8adec3e81fa0a04c92ae0eee25d783f5285fa1dc2e10a9b78bc8107000ff1672` |
| Input map | `34c21f125e5ef4bcd91a0b4da593eabb0816366c8ad426dc29b54eaeb15d9c45` |
| Claims | `7612e859a96f6882b4f151d5e1ee557e9bedb5d5c3816960fb0022ee780fee96` |
| Qualification | `578c4c8aac01ffea96389d0979bab239ead976609ee0f6f3bd5c09c5370ba0df` |
| Knowledge document | `725faabe5909f11063e27b682569316a14a476f2bd12a9f73bd68a83fc8d1bfe` |
| Rebuilt ZIP | `348c9bfebee735af7484ffadbde22a403321c29f0e71adb852321c21c2bccb4b` |
| Selected trace report | `e3c72357fdcee6f4aa56f0850f908d6f714afafe7dd317fd539a140272608888` |
| Advisory at 2026-12-29T18:01:08Z | `940ce45b1f16c45c0c96bdca21a2c07115cd835f7d30109afd8cf122bfbbf1f7` |

The pinned organization checker ran without fixture mode on Commons Engine
1.1.1. The 28 unchanged [cases](third-cases.json) passed, with null approval
and publication false. The 18-node duration graph stayed inspection-only.
An unrecognized profile and a subtraction request both returned unsupported
interpretation. Recognizing the features enabled inspection only.

An independent read-only execution checked the report pin, all input
digests, selected claims, dependencies and paired verification records
with distinct research and review executions. It reproduced the common
document byte for byte from the ancestor, checked all 117 attachments
unchanged and resolved all 4,905 field evidence links to the selected
revisions and unchanged local policy. All 116 records exposed only
inspection and no computations. The identity-only profile contained no
foundation grant. This check covered continuity and recorded bindings.
Scientific requalification, withdrawal and approval were outside its remit.

The checker refused the ancestor against the successor report, a wrong
report digest, the advisory with a stale pointer and the absent pointer.
SCES validated the withdrawn registry against local detached predecessor
`aea0c06f87a5692982d71c2c7c24611fa8c27ecf` with no active publication.
The predecessor commit is local and varies with commit time. Selection,
report and claim bytes survived unchanged. The historical interpretation
check again passed all 28 cases at 2026-12-29T18:05:10Z.

The [independent trace review](active-trace-review.md) subsequently
verified the preserved detached state. Its 28 responses remained
unqualified with 3,283 trace evidence occurrences. Four searches
covered all 116 records each. The checker matched all 728 embedded
texts and 218 claim bodies. These checks concern this historical
selection only. A fresh selection changes the report digest.

A real release still requires two clean builds, protected checks against
the active candidate, independent qualification and an exact trusted
decision. This local test has no approved receipt or trust list to revoke.
