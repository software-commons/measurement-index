# Guarding common metadata reads

A dependency query can report the links recorded for a reference.
Whether those links are scientifically necessary is a different question.
The descriptive inventory cannot support that decision. Use the local
host guard for requests limited to reporting the recorded data. Leave
the underlying Engine response unchanged.

## Host contract

Install the independently authenticated [host module](../measurement/recorded.py)
alongside the trusted offline library. The host is a separate file.
Never install code from a data archive. Verify loaded code paths,
installation integrity and the exact data archive before use. The
rehearsal uses SHA-256 of the canonical object containing the library
ZIP digest under `library` and the module file digest under `host`.
The release authority must authenticate the entire installation,
including its dependencies and platform.

Call `read(operation, raw, purpose=..., refresh=..., replay_at=...)`
with canonical argument object bytes and a purpose fixed by the host.
On each refresh independently recover the following ordered tuple.

1. The exact Engine instance for the authenticated product and mode.
2. The digest of the verified installation.
3. The independently assessed basis for this request. Return
   `recorded-values-only` solely for a permitted descriptive use.
   Any reliance on allocation, prerequisite or routing discretion,
   unknown applicability or mixed purpose prevents this designation.
4. Exact decision bytes or None.
5. The independently trusted decision digest or None.

Use the [operation decision](operation-admission.md) fields with profile
`measurement/recorded-use/1`. The scope binds the profile, installation,
Engine identity including approval, operation, argument digest, purpose
and recorded basis. The decision must cover the exact scope digest.
A request cannot supply its own purpose, basis, evidence standing,
installation assertion or trust root. Treat the scope in a refusal as
diagnostic information only. Do not authorize a request merely because
an operation is available or the policy entry exists in the ledger.
The gate records the observed classification in assessed_basis. The
scope states the required basis, even when the actual classification
is unknown or contrary.

Maintain a stable read boundary until delivery. Recheck the validity,
expiry, rights, withdrawal, applicability and conflicts of the decision
and product on each refresh. A changed scope or decision, absent
receipt, nonlocal trace, failed check or exception bars use of the
provisional result. A successful historical replay is limited to its
original instant. Retain the exact request, decision, both gate reports
and any accepted response under appropriate access controls. Keep a
withheld result private. Direct inspection via the Engine remains
available separately and carries no additional host authorization.

## Reproduction

Build the [detached selection](../research/release/combined-selection.md).
Run these commands from the project root with a fresh trace path and
the expected trace digest pinned in the domain workflow.

```sh
python -B -m research.release.combined_traces ../combined-four ../traces.json
python -I -B -S research/release/isolated_recorded.py ../combined-four ../traces.json "$TRACE_PIN"
```

Replay the 28 common cases against the reviewed expected evidence and
the [four explicit exclusions](../research/use-resolution.md). Search
records both matching evidence and the complete population consulted.
Counterfactuals use separate in-memory documents. The seven operations
each face malformed input, unavailable operations, missing authority
and a method-specific counterexample. Direct traversal also has a
separate unavailable external target. Exercise both structural and
operation authority under conflict, withdrawal and insufficient evidence.
The host issues four refusals per operation in the unapproved rehearsal.
Evidence-bearing success and revocation in the host unit tests use a
synthetic dependency diamond. Neither exercise issues a release receipt.
The [independent reproduction](../research/release/recorded-review.md)
records the original findings and the follow-up checks.
