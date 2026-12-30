# Independent offline release expectations for MI-1

I derived these cases from the Common interpretation contract 1.0,
its receipt schema at efaa64cf272f219f03ea78433f0db3d05182d8a3,
Commons Engine package.py at a86b40ced8a6c064b47033a14bcfcbd16f16a35f,
Measurement governance and distribution instructions at
c7117c7988ef5c26deb82cf824df1281fbd925fa and delivery plan section 9.
This is a preimplementation review of expected behavior. I ran no project
code, examined no new verifier output and issued no decision.

## Authority boundary

The host supplies an independently authenticated release-list decision
for the intended owner, scope, version and mode. It establishes issuer
authority, applicability, freshness, conflict resolution and withdrawals.
Offline verification cannot detect an undisclosed withdrawal. If the
host cannot establish current standing, withhold current use. An
accompanying checksum, successful CI run, protected branch, preactivation
content review or successful challenge alone cannot authorize release.

Use Commons Engine Approval with the exact externally trusted SHA-256 of
the **raw** receipt and the intended time mode. Match it to the exact
document and canonical evidence inventory. Engine checks the format of
the report, policy and independent review digests and returns them to the
host. The host must also compare their values to the independently
authorized ones. Bind the report to the precise selection/qualification.json
and the corresponding policy to its reviewed policy identity. Keep
interpretation and evidence policies distinct. The independent review
must cover those bytes. A digest cannot establish how a review was done.

Keep the domain assessment, installed adapter, build environment,
dependencies, S, protected C, external event proof and distribution
binding in the external release decision. The receipt schema is closed.
Never add those keys to the receipt, rewrite embedded null approval,
or confer one owner's authority on another. Require actual loaded
implementation evidence and exact attachments. Use a stable host boundary
through delivery, refresh authority before claiming current status and
retain the actual request, response, external inputs, decisions, times
and evidence of the loaded reader. A verified release still needs separate
scientific applicability and operation admission.

## Expected cases

For development, use a wholly synthetic product with a distinct document
identity, artificial review inputs and a controlled clock. Never create
a test approval matching an actual candidate. Each rejection below means
no affirmative release authority. Invalid input may yield a typed error.
Keep unsupported interpretation and missing scientific evidence distinct.

| Case | Stimulus | Expected |
| --- | --- | --- |
| P | Exact current authenticated decision, matching receipt and all bindings, inside interval | Release identity admitted for that scope only. A supported recorded result still needs the operation-specific checks. |
| B | UTC interval from 10:00:00Z until 11:00:00Z on one day | Withhold at 09:59:59Z and 11:00:00Z. Valid at 10:00:00Z and 10:59:59Z. A shorter independent decision interval also constrains use. |
| W | Empty or reversed interval, nonexistent date, offset or fractional instant unsupported by the pinned reader | Withhold. Never round an instant into validity. |
| R | Change only receipt whitespace while keeping its trusted raw pin | Refuse even if the parsed object is identical. |
| S | Missing or extra field, duplicate key, wrong type, invalid digest, status other than approved or unsupported engine | Reject without fallback. |
| M | Independently vary dataset, edition, document or evidence digest while keeping a valid synthetic raw receipt pin for the variant | Refuse against the unchanged expected product. Also reject a changed attachment with unchanged document. |
| A | Independently substitute each of report, policy and review with another valid digest and recompute the synthetic raw pin | Refuse against the unchanged independent authority, even if Engine accepts the digest syntax. |
| E | Hold the distribution constant and substitute another candidate commit or PR proof, or keep C and change a manifest, archive or selection | Refuse. The exact event and content must both match. |
| D | Substitute the domain assessment, adapter, build or dependency evidence one at a time | Refuse even if the common receipt still matches. |
| C | Two unresolved conflicting decisions for one edition, mixed scope, withdrawn decision, stale list or missing independent authority | Withhold. No newest-entry choice, downgrade, alternate publisher or self-approval. |
| L | First check succeeds, then expiry, withdrawal, dependency loss or changed scope occurs before delivery | Withhold the result, preserve both checks and retain the reason. |
| H | Explicit historical instant inside the original interval with independently preserved authority and trust history valid then | Historical only, including when that instant happens to equal the current second. Never reinstate current standing. |
| X | Historical instant outside the interval, inconsistent instants across dependencies, or missing historical authority | Withhold. A current receipt cannot fill the gap. |
| G | Good receipt but policy, provisional or disputed evidence is material, a required capability is absent or scientific approval is missing | Preserve the actual issue. Do not turn receipt success into qualified science or execution. |

Before authorization, real data may establish byte identity and
unapproved outcomes only. After an actual independent authorization,
repeat unchanged requests on the same frozen bytes and compare results,
evidence lineage and limitations separately from authority status. Do
not transfer a prior challenge to a changed C. These expectations alone
do not qualify any production use.
