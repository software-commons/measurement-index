# Measurement Index 166a saved-file review

I found no discrepancy in the comparisons below. I used isolated Python
with the standard library and read local files only. The checkout HEAD and
recorded source were e8aace3798447a427fdc6b93441f446b3659667f. The detached
candidate recorded across the event, environment and parity configuration
was 11938ccd1b4a1dc00af4a203dec3f1c093ad946f.

| Saved file | Recomputed SHA-256 |
| --- | --- |
| mi-detached-166a/retained.json | c9d8f5f4c476d017959e8b726c63ea9bea02ec779347b06884d1821e5ecee10d |
| mi-rebuilt-166a/reproduction.json | 1bb8d85afd696fe72ca2d66cd05851c3ded8fbb80e2c845fad2e2f3cfa78b3e8 |
| mi-dist-166a/distribution.zip | e24d3d0ca1df83974aa9516e4475d592202d244c94a729e9ea25aa62b048f1e3 |
| mi-parity-166a/results/cold.json | 771b3dc621c662e4916d9bc1451368891ce6eff533a3c30a998ff986153ab6bf |
| mi-parity-166a/results/warm.json | 8ae828be5ff6eaab7813ee7f1b037c0d4343212aae1cc3e14b26bfdee7995fea |

## Offline builds and distribution

The three supplied anchors matched. Reproduction embeds the retained identity
and digest. I recomputed the inventories of 10 inputs, six selection files
and both output sets. Each set matched all nine output digests and totaled
9,780,385 bytes. Corresponding files had distinct file identities and equal
bytes. Both check logs matched the reproduction text.

Both consumer copies and the distribution passed CRC, unique-name and
complete member hash checks. Of 252 members, only README.md, candidate.json
and inventory.json differed between candidate and distribution. The latter
manifest omits the detached candidate field. The event binds both manifest
digests and both archive digests. All four product files and three selection
files matched physical copies and manifest pins. The knowledge document,
foundation, library and report agreed with routing. The report digest was
f05bcb1fca0385a419dba3d347153ed74e0ea990e3c9d5687c24d59825824d0a.

Both forms contain domain.zip with SHA-256
00ff05123d77dd96d68a48959ac40bc8a1c0da86a6179a2ed3969df4e34ae2ed.
Its manifest accounts for all 170 payloads and pins the routed library as
predecessor. The two inner ZIPs passed CRC and unique-name checks. Aside
from their manifests, only measurement/covariance.py, docs/covariance.md
and docs/quantity-methods.md differed. The predecessor versions matched
the three retained legacy files. The new versions matched the checkout
and parity inputs, and both reading guides matched the domain versions.
The incomplete-pair code now dispatches two multiplications followed by
an explicit compare through the same meter. This verifies packaging and
source text only. The routed reference library remains separate.

## Saved parity results

Status was 0 with empty stderr. Both summary lines matched raw hashes,
counts and recorded durations. Full and alternate results agreed in each
phase, including both build records for the same 219 claims, publication
digest and claims and report digests. I recomputed the result hashes using
sorted compact UTF-8 JSON with a final newline. Only the time field differed
between phase results. Both input maps had the same 2,834 entries.

Each batch count matched 1,450 history entries. Each full lane logged
2,684 checks and 37 rebuilt investigations. Cold shadow matched the calls
and rebuilt 37. Warm shadow changed only call actions to reuse, matched
all 1,342 witness entries to result inputs and rebuilt zero. Its prior
and current graphs matched the cold graph.

This inspection did not execute the product, validators, campaigns or
examples, reconstruct pack history, authenticate worker isolation or
independently validate scientific claims. Agreement on one unchanged
selection cannot establish behavior after changes or exclude shared errors.
Approval fields in the reviewed manifests were null. This is a local
consistency check and confers no qualification, release or use authority.
