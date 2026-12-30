# MI-1 wording corrections

The [source-use inspection](source-use.md) found that two policy claims
retained wording inconsistent with the intended paraphrase treatment.
The owner directed replacement and independent review, including a
search for similar problems. No exception to a source condition was
requested or granted. Preserve the original source credits with the
earlier copies. Earlier statements and their uses remain historical.

## Investigation

Keep the original scientific discovery cutoff, editions, cited passages,
measurands, scope restrictions and claim IDs. The change is confined to
the expression of supported statements. Use the actual later dates for
verification and implementation evidence. Never backdate a receipt.
A conflict of meaning, applicability or source would require a separate
substantive investigation before reusing any decision.

The inspection started from the 219 selected claims. Grouping by each
direct citation gives 31 policy uses, 163 uses from the public reader
screen, nine quantile uses, eight SI uses, seven Luce and Narens uses
and one internal implementation observation. Trace derived statements
through their premises too. The two additional indirect source pairs
are described in the original review. The screened statements were
compared with retrieved text after case folding and splitting words
at punctuation. Search for shared sequences and inspect context.
A shared sequence can be a method name, a necessary term, mathematical
notation or ordinary connective language. A low score cannot establish
independent expression. Record partial access separately.

The policy check used Git blobs and considered complete short statements
as well as longer overlaps. The public reader returned portions of works.
The UN survey guide was available through the Statistics Division's
[Series F 98 copy](https://unstats.un.org/unsd/Demographic/sources/surveys/Series_F98en.pdf).
The Parsons introduction was visible in indexed text. Neither an index
snippet nor a title supplies new scientific support. The quantile
comparison used local images of printed pages 361–363. Check the three
definitions and median separately from the four derived examples. No
page image accompanies the package.

## Boundaries of the new assessments

Both phases reopened the adopted policy text for the affected claims.
SCIRS requires installation separate from data. It does not impose one
installer or environment per extension. Pinning a receipt alone cannot
establish certification. A decisive Boolean result leaves any material
gap visible. Current status requires a fresh authorization check.

For the scientific revisions retain the limitations of each specific
source. The [GAO illustration](https://www.gao.gov/assets/gao-20-195g.pdf#page=130)
covers expenditure in resource units including labor hours. A cash-only
reading would be too narrow. For the National Academies definitions the
[Executive Summary in the publisher PDF](https://researchcompliance.caltech.edu/documents/25314/25303.pdf#page=24)
was available through a secondary host. Check the title, year, DOI and
passage against the canonical reference. Preserve the actual acquisition
route in the verification evidence. This is the same publication and
provides no independent corroborating source.

## Preservation

The first candidate research packet reused a principal execution identifier
already bound to an earlier trace. SCES rejected the isolated copy. Retain
that attempt externally. The accepted set must use new research and
independent-review executions, each with its own inspection events.
Supersession leaves every earlier record intact. Follow the predecessor
disposition's successor to the new revision and verify both phases for
that revision. The wording correction supplies no publication rights,
activation or authorization.

## Rebuild the provisional projection

Use the commit containing the 29 restatements before the fifth structural
inspection. From that trusted source checkout, with the pinned Engine
and original third inspection archive, run

```
python -B -m research.release.restatement "$SOURCE" "$THIRD" "$ENGINE" "$NEW_DIRECTORY"
```

The 178 new files comprise 29 claims, 29 dependencies, 58 verification
records, four traces and 58 dispositions. The [builder](restatement.py)
checks the fourth structural inventory before deriving the new one.
It preserves each citation, verification lineage and shared trace owner,
updates 1,233 use bindings and replaces 13 repeated statement labels.
The selection and specification previously carried three occurrences
of each of the two originally flagged statements. The specification
held one as evidence and one as a use description. The selected claim
was a third occurrence. Recheck all locations in the actual distribution.
Keep the resolution ledger for independent inspection. Nothing in this
step activates a selection or approves the new structure.

## Independent reconstruction

The frozen implementation input is 8523dbcdb303cbdc5560b31328c685b524479894
at 2026-12-30 06:19:28 UTC. The new implementation claim and both reviews
postdate that observation. The complete registry includes 1,640 files.
It preserves the 1,451 predecessor files, the 178 additions above and
eleven records and artifacts for the fifth structural observation.
Of the eleven, the disposition retiring the previous structural claim
belongs only to history. The new 219-claim selection requires 1,278
inputs including 103 scientific artifacts, 436 scientific verifications
and ten structural inputs. The fifth structural claim is descriptive.

The [review script](fifth-verify.py) is retained with repository LF
endings. To reproduce the [original record](../../sces/artifacts/structural/mi-structural-map-five-replay.json)
use an empty external workspace with trusted clones named measurement-index
and engine containing the referenced commits, the pinned third package
as ledger-third.zip and the four rebuild outputs above in mi-projection-five.
Create the previously absent mi-map-five/sces/artifacts/structural directory.
Reconstruct the script's original CRLF bytes before running with assertions
enabled. Do not run in a workspace containing an earlier replay record.

```python
from pathlib import Path
from hashlib import sha256
source = Path("measurement-index/research/release/fifth-verify.py").read_bytes()
script = source.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
assert sha256(script).hexdigest() == "5932d078db46ef63bb2255b59ac84af51fc1199b783e1f6bb15db45869c67418"
with Path("fifth-verify.py").open("xb") as output:
    output.write(script)
```

Run `python -I -B fifth-verify.py` from that external workspace. Compare
the output bytes to the retained replay. The independent reconstruction
agreed on 351,502 bytes. Thirteen mutations changed the encoding. These
are inventory comparisons. Separate tests exercise reader rejection.
The generated grammar came from the pinned third package.
