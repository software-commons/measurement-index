# Resource and clock leads retained at H

Follow-up for later A, E and 22 review on 2026-12-29 UTC. The
[H assessment](../decisions/H-review.md) did not rely on these papers.
No assertion of correctness, method adoption or additional premise.
Retain these leads independently of that closed scope.

At 08:53 UTC resolved [resource search](resource.md) ranks 2 and 4
via [OpenAlex IDs](https://api.openalex.org/works?filter=openalex:W7225267635%7CW7254427913&select=id,title,doi,publication_date).
The public landing pages were inaccessible in the web reader.
Inspected the public Zenodo API metadata and retrieved each sole PDF
in memory via the file link in the API record. The metadata displayed
CC BY 4.0 for each. First text display failed on a non-ASCII symbol.
Retry at 08:54 UTC used UTF-8 and selected page excerpts with pypdf.
Font mapping warnings on initial extraction preclude reliance on
extracted equations. No full text redistributed.

* [DataWatts](https://zenodo.org/api/records/23963311), 8 pages,
  SHA-256 `cf5242d8ac20754839d3f68db698a44548e33091f9a17418dcd4fd1286b2d09d`.
  Screened PDF pages 1, 2 §3.4, 3 and 7 §8 for partition invariance,
  field-specific limitations and scope. Challenge later resource uses
  with split and merged intervals, separate allocation from observation
  and hold useful work fixed. Exclude platform results and score choices.
  No runtime, adapter or performance claim is necessary.
* [What a Clock Must Preserve](https://zenodo.org/api/records/25618595),
  99 pages, SHA-256
  `7c8d913a7c678593db420e7fc56c4f3b2128ffa4371c704989a00cc5a7829eb1`.
  Screened metadata and PDF opening pages 1–2. Inferring elapsed time
  from events without timestamps lies outside the named clock API
  attribution. Require separate evidence for elapsed time when the
  observable record cannot distinguish a rate change from a duration
  change. No theorem, convergence or calibration result from this
  work is adopted.

Reopen primary passages and obtain governed independent evidence before
using either work as support. The applicable later scope reviews must
decide the sufficiency of these exclusions.
