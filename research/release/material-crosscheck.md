# Independent distribution materials comparison

I used standard-library Python without project imports to read the local
rehearsal distribution with SHA-256
`252808b20b62eb2ee50b6270d3c3ccf49da62505e1eb6e1b8b4555b2017dd852`,
the detached candidate copy and the Engine checkout. I reconstructed the
population from the delivered claims, verification report, referenced files
and source checkout before comparing it to the inventory with SHA-256
`cea13194e31295dfafb08995082bdeb8ca59919e7c33f5afa30d2e0a2a95b171`.
The reconstruction used no network or campaign data. The initial assumption
that dispositions inherited claim filenames failed for revised claims.
Resolving disposition targets by kind, ID and revision instead recovered
the exact report input digest.

## Findings

- The three ZIPs had 251, 118 and 171 distinct entries respectively.
  Each internal hash inventory matched and all three complete member maps
  matched the materials report. The 239 reading entries included 14
  byte changes relative to local source. Their source digests matched
  the transformation inventory. I did not independently regenerate the edits.
- All 219 delivered claims and dependencies matched their checkout records.
  I followed basis and upstream references and compared the resulting
  source sets for each claim. Of 51 registered source records, 42 were in
  scope. Their locator and reuse fields were present. The specification
  carried 41. The remaining selected source was mi-projection-four revision 1.
  I checked source rows, terms and record digests against all 51 files.
- For each report verification I checked its record digest, referenced
  claim digest, phase, supported conclusion and recorded execution identity.
  Each claim had one research and one independent-review entry with distinct
  executions. The 438 entries used 84 distinct execution IDs with no
  overlap between phases. These counts cannot establish reviewer independence
  by themselves. The inventory linked each phase to the expected execution.
- I followed artifact paths and checked their declared hashes. With adoption,
  dispositions and records the resulting 1,274 paths and digests matched
  the inventory and reproduced inputs_sha256 using sorted compact JSON
  with a final LF. Of 108 registered artifacts, 103 entered that set,
  including 84 inspections, eight reproductions, eight methods, two
  structural files and one source PDF. The specification embedded eight
  methods. The outer reading copy also included finite-quantiles-2.md
  and rank-2.md. Neither the SI PDF nor the structural source artifact
  occurred as a whole member by digest in any of the three ZIPs.
- The 834 named specification texts matched the reported hashes.
  All except the generated reviewed-record grammar matched checkout bytes.
  I verified that grammar's delivered digest only. Engine modules, LICENSE
  and NOTICE matched their checkout bytes. Both outer credit copies matched.
  The remaining reader members except the generated library index matched
  source files.

The inspected checker included execution matching and a source-blob check
in addition to the historical text reader. This comparison concerns the
saved rehearsal inventory only. I did not run that checker, independently
authenticate Git custody, reopen scientific publications, assess individual
passage rights, authorize distribution or verify a protected candidate.
Keep permission and final-edition verification separate.
