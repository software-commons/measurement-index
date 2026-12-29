# Reference evidence and calculation decisions

Use the [pinned environment](../docs/governance.md) and rebuild the
[branch decisions](branch-decisions.md) first. From the repository root
use a byte-preserving shell and the exact SCES checkout. Keep output outside
the tree.

```powershell
python -B -m research.reference_assessment ../sces ../branch-decisions.json > ../reference-assessment.json
```

The expected SHA-256 is
`edbd620e691bf7f6e1a832adde110fc2e024e411719f557e29ba9d9c24158e46`.
The command recomputes candidate inputs with fresh eligibility checks.
The unit suite reuses the test manifest and recomputed branch decisions.
Only the former checks current eligibility. Neither authorizes publication.

## Interpretation

The [scientific review](reference-science.md) and [use table](reference-science.psv)
cover 37 applications of 28 individual claim revisions. Keep each accepted
use within the stated grounds. On each of the 20 narrower uses carry the
reason as a restriction and replace any broader assertion before selection.
For instance, household survey coverage cannot prove an actual event
frame complete. A procedural analogy cannot discharge a local obligation.
Keep the 17 other decisions tied to their exact uses as well. Independent
scan lineage, the precise callback wording and authenticated receipts remain
limited as recorded in the review. No revised source or local instrument
inherits validation automatically.

The report binds each use to its claim file, hash, disposition, original
wording, definition, allocated identity, subject lead and operation decisions.
Follow the pinned branch report for the complete evidence restrictions
including opening conditions. The per-operation omitted roles alone cannot
establish admissibility. The [design rules](reference-conditions.md)
describe a separate, conditional substitution test. Their presence here
does not extend the scope of the earlier science or calculation reviews.

## Independent computation

The [reviewer's record](reference-reexecution.md) and [result](reference-reexecution.json)
preserve the pre-comparison predictions. The join reconstructs the blinded
requests from the pinned packet using sorted compact ASCII JSON without a
terminal newline. It runs the exact [script](reference-reexecution.py) in a
temporary workspace with both inputs, compares the entire resulting file and
retains its request and result hashes. Preserve the script's mixed line endings
for the original prediction prefix. The script assumes these fixed synthetic
inputs. Reproduction checks agreement with recorded bytes and cannot prove
review chronology.

For d6 the blind prediction withheld a result as insufficient. Explicit false
alignment violates this method and is invalid. Unknown alignment remains
insufficient. Keep the discrepancy. For j3 and j4 the science note uses
“unavailable” generically. The roster expands a missing C to **unobserved**.
No reason for absence can be inferred. The [additional tests](../tests/test_reference_roster.py)
supply explicit unobserved and unavailable slots in separate requests.
The input identities differ. The two known responses in j3 still conflict,
while j4 still lacks a complete panel. Both pairwise comparisons withhold a
conclusion. Preserve both levels of reporting.

These are pre-seal results. All earlier files and candidate bytes remain
unchanged. Recheck a successor against its own evidence uses, conditions,
admission gates and public reader.
