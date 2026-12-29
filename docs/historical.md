# Comparing observations across releases

Use [the pair profile](../schemas/domain/historical.schema.json) with
`measurement.historical.compare(raw, expected_digest, assessment, left, right, rule, understood=..., decisions=...)`.
This development operation adds release identity to the ordered
[reuse assessment](reuse.md). Use canonical Commons Engine digests.
The host supplies the independently expected pair digest. The pair
pins the assessment, which commits to the exact operation, use,
ordered history digests, observations, dimensions and rule.

1. Resolve each release locally under its own contract. Verify owner,
   dataset, edition and canonical release document digest. Verify the
   release binds the exact observation and history, including methodology,
   dependencies and experimental conditions. For external archives require
   equivalent independently checked bindings. Support /left or /right
   only with that verification and authority for the requested use.
   An absent target is unresolved. Do not redirect to a newer edition.
   Use one owner and digest per dataset edition.
2. Call with an empty dictionary to enumerate bindings. Require a host
   assessment specific to this pair for each [reuse role](reuse.md).
   Keys hash the object with scope equal to the pair digest, premise equal
   to the role path and claim equal to the inner binding digest or, for
   each endpoint, the release object. Resolve meanings explicitly.
   Pass verified dispositions under those keys. Never take them from
   the pair document.
3. Read the outer outcome and retain its dispositions. The nested review
   assumes both endpoints are warranted. Neither a positive nor a
   negative conclusion transfers to unidentified endpoints. Unsupported
   endpoints or inner interpretation yield unsupported interpretation.
   Otherwise endpoint evidence gaps, conflicts or exclusions yield
   insufficient evidence. With both endpoints supported the per-use
   review controls. Structural contradictions raise data errors. An
   unfamiliar profile raises the engine's unsupported operation error.

Only the outer check binds both releases. Separately check the actual
comparison calculation, including uncertainty and any decision rule.
