# Corrected reader development rehearsal

This is an unapproved local rehearsal of the [pair correction](pair-correction.md).
It gives no authority to distribute, adopt a selection, seal a candidate or
start downstream qualification. No campaign data or services were used.

## Reconstruction and validation

Repeat the [offline procedure](offline-candidate.md) with source
`e8aace3798447a427fdc6b93441f446b3659667f`, disposable selection
`11938ccd1b4a1dc00af4a203dec3f1c093ad946f` and the retained inputs
identified below. Use fresh directories. The detached selection is local
to the rehearsal. Exact replay requires retaining its original Git objects.

| Input or result | SHA-256 |
|---|---|
| Retained manifest | c9d8f5f4c476d017959e8b726c63ea9bea02ec779347b06884d1821e5ecee10d |
| Selection report | f05bcb1fca0385a419dba3d347153ed74e0ea990e3c9d5687c24d59825824d0a |
| [Reproduction](rebuild-166.json) | 1bb8d85afd696fe72ca2d66cd05851c3ded8fbb80e2c845fad2e2f3cfa78b3e8 |
| Consumer | f91505f09d83ec60b312960d0874fa1ed87a91e33d85cdee16c0c57e6037545f |
| Projected manifest | 512a60a2528fb3b58c1298b2243c1fc8f3d0591813404050f6ac73004e20a429 |
| Materials | 66bf0d6f3fc99051c648dab809c9b0608e79dcc56c45f93f1ad42b47a9a87989 |

All nine outputs matched byte for byte. The [paired validation](edition-parity.md)
used the source verifier unchanged. Full and trial outputs agreed for
219 claims. Cold times were 37.00 and 28.32 seconds, warm times 35.60
and 23.22 seconds respectively. Warm reuse covered 37 investigations
with 1,342 witnesses. See [independent inspection](rebuilt-review-166.md)
for the boundaries of the check. The unchanged inputs exercise reuse,
leaving changed-input equivalence to the mutation tests.

## Corrected reader limits

From the repository root with the pinned image already available, use
the trusted rebuilt distribution and a fresh output directory.

```
python -B -m research.release.capacity_check --domain ../mi-dist-166a/distribution.zip e24d3d0ca1df83974aa9516e4475d592202d244c94a729e9ea25aa62b048f1e3 ../fresh-domain-check
python -B -m unittest discover -s tests -p test_domain_limits.py
```

The second command verifies the [saved records](domain-observation/)
and substitution checks. Compare fresh trial identities, request sizes,
request and result hashes and diagnoses against the saved records.
Timings and memory are observations specific to each run.

Eleven serial disconnected workers each had half a CPU and 512 MiB.
All 21 generic trials agreed with the historical observations.
The 12 additional trials agreed with the [advance predictions](domain-expected-166.json).
They vary dense input size, output size alone and each side of a
cross-product comparison. See the [independent derivation and audit](domain-oracle-166.md).
Host checks were strengthened after capture and applied to the saved bytes.

Dense 63 and 64 axis cases took 5.36 and 5.50 seconds. Each of the
4,096 cells at 64 axes was 4160. Separate 65-axis cases rejected the
input and output axes respectively. Both comparison directions preserved
an evidence gap at 4,095 and 4,096 bits and reported unsupported
arithmetic at 4,097. Peak recorded process RSS across groups was
77,544 KiB. These samples establish neither a worst-case runtime nor a
general memory ceiling. The reviewers inspected saved evidence and did
not perform an independent release rebuild.
