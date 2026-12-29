# Independent synthetic reference replay

Pre-seal only. I made 38 predictions from reference-questions.json, the seven definition files and public documentation before reading the packet, replay code or expectation sheet. The prefix of reference-reexecution.py before the post-prediction marker and the original printed prediction map have verified SHA-256 digests in reference-reexecution.json. Every prediction remains there. These local hashes support reproducibility and do not prove chronology independently.

## Findings

37 of 38 blind predictions agreed after normalizing exact rational spelling, conditional values, and the censored lower bound. Every numerical value and returned category agreed. The four selected quantile ranks and IDs agreed, including c at rank 3 for q1. The d5 lower bound is 7 ms with no exact result. The exposure calculation partitions each subject timeline at all endpoints and sums covered segments.

For d6 I predicted insufficient support. The packet and fresh run return invalid with diagnostic “unaligned clocks”. I initially collapsed false and unknown alignment. False explicitly violates the common timeline requirement. The replay adapter reserves insufficient evidence for null alignment. I accept the rejection after review and retain the discrepancy. No exact duration is justified in either reading. Input milliseconds were inferred from the conversion edge and cases, then confirmed against the adapter.

From work/measurement-index run ../mi-env/Scripts/python.exe -B ../reference-reexecution.py. The fresh replay reproduces the packet byte for byte, including all diagnostics and disclosures. All 38 expectation rows agree with the replay. The checks cover the raw expectation file, candidate collection and input collection digests, seven canonical definition pins, 37 raw claim links across 28 distinct claim files, case inputs and request digests, and per-case results. The JSON also records observed raw file hashes separately from canonical identities.

The review concerns supplied synthetic cases only. Diagnostic wording and nested report details were compared by replay, without independent blind predictions for every field. The script assumes these fixtures and does not implement a general validator. I did not independently establish premise truth, scientific applicability, release eligibility, external authority or any sealed revision. Admission remains inspection-only. Selection and qualification are null.
