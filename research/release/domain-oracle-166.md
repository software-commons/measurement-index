# Independent development review of six covariance probes

Predictions fixed before driver inspection. Scope is synthetic arithmetic under the corrected reader, valid pins, inexpensive unit resolution and otherwise valid documents. No observations, qualification or resource guarantees follow from this calculation.

## Oracle

From docs/covariance.md (Calculation and limits, Exact evaluation order) and docs/exact.md (Scalar contract), write J for an all-one square. With U = I + J and C = J, every row sum is n+1, so every output cell equals n(n+1) over denominator 1. The quadratic form is squared length plus squared sum, strictly positive away from zero. After k pivots the remaining block is I + J/(k+1), since each elimination subtracts J/((k+1)(k+2)). Every pivot is positive and every update runs. For m remaining indices after a pivot, the charge is m divisions and m(m+1) multiply/subtract calls. The two product stages cost 2n³ + n²(n+1). Excluding units, this gives

| n | Validation | Products | Total | Expected |
|---|---:|---:|---:|---|
| 63 | 85,281 | 754,110 | 839,391 | 3,969 cells each 4032/1 |
| 64 | 89,376 | 790,528 | 879,904 | 4,096 cells each 4160/1 |
| 65 | — | — | — | UnsupportedOperation on axis count |

For symmetric 3 by 3 U with diagonal (1, 2^(n−3), missing), U01 = U10 = 1/2 and other off-diagonals zero, only pair (1,0) has both diagonals. Multiply to obtain 2^(n−3)/1 and 1/4, then compare 2^(n−1) with 1. This takes three scalar calls including a failed comparison. The left cross product has exactly n bits. At 4095 and 4096 expect insufficient support with only the missing third diagonal and no value. At 4097 expect UnsupportedOperation on the comparison, before reporting gaps. Even at 4097 the largest input occupies only 4095 bits.

## Static review after predictions

Reviewed local research/release/domain_limits.py (SHA-256 a20905fd427297eba80f0e44927544ba6a6cce22aea3ba8edfe9b247e87a01cf) and capacity_check.py (97d7218d7d167cfba5d490dbe6ea34e3bd45e59605b0e2d12a0082885feeccc1), including reader_limits.py delegation. Local governance sources were the adopted SCES standard and research protocol at ab26f278422772f2d9e5d4dd016407d14372a710 and action review protocol at efaa64cf272f219f03ea78433f0db3d05182d8a3. This is a development note only.

The pair generator fills the two unspecified pairs involving index 2 with ones in both directions, whereas the pre-inspection example assumed zeros. This changes request bytes but neither pair has two known diagonals. No known variance is zero. Both pairs therefore skip the arithmetic pass. Use ones in any digest reconstruction. The sole gap is /covariance/2/2 with reason absent. Sources measurement/covariance.py, linear.py and exact.py imply exact exception strings `/inputs: axis count` and `integer-bits`. The trial expectations agree with the arithmetic.

Remaining limitations and challenges

* Both dense dimensions exceed the cap together. A missing output-only guard would pass unnoticed. The axis exception suffix alone cannot tell which guard ran. The large comparison tests the left cross product only. Neither timing nor the error suffix proves the precise internal failure site.
* A returned mapping with an unsupported field containing the expected reason would satisfy the over-limit checks even without a raised exception. Track the exception explicitly if exception behavior is under test. Within bounds the driver checks cells or gap semantics but skips returned model, system, outputs, evidence_status and the dense empty gaps. A full expected output hash comparison can close the metadata gap.
* confirm checks selected fields of live subprocess output. It ignores request digest, size, output digest, unit system and Python version. It would accept a changed output digest or a missing one. Verify saved records separately against independent reconstruction and retained file pins. The helper and adapter are identified separately and the new mode runs nine cases, excluding lookup.
* peak_kib is the Linux process high-water mark for an entire case including startup, archive handling, model construction, three sequential trials and verification. It cannot isolate the boundary size or establish a general memory requirement. Each trial times the operation after input encoding and before result hashing. Prior imports and allocations can affect later trials. No experiment was run in this review.

## Revised driver, twelve predictions

The subsequent driver a2bbbe03578a79b746f503f4e2a7530bd033d14e44a7e2fa0a3b5a3d06587ea8 checks exact refusal paths, requires exceptions for these four families, and checks full result metadata. With one input and n outputs, every output equals that same input, so every covariance is 2/1. With 65 outputs expect `/outputs: axis count`. In the right-hand probe the odd numerator 2^4096−1 stays unreduced over 1, 2 or 4. The squared coupling is 2^4094. Thus the right comparison product is 2^(n−1), while the left remains 2^4096−1. The first two comparisons pass. For 4097 the comparison exceeds capacity before the smaller left side can establish a contradiction.

Before receiving any observations, reconstructed the requests and complete responses (including exception envelopes) with only Python standard-library integer arithmetic, Fraction, json and hashlib. Used ASCII sorted compact JSON with a trailing LF, the one-second synthetic unit system and the generator's exact cell labels and metadata. The output constant is the input count times its successor. Recorded both byte counts and both SHA-256 digests per trial in domain-expected-166.json, file SHA-256 e1ff3888fa8caa59efc6a19949c81e49ee447ee8bc6f2f1694f51adb84fcc4d5. No project code was imported or run.

## Saved observation check

Disposition — all 12 covariance trials match the pre-run predictions, and all 21 generic trials match the historical observations. Compared n, request digest, input byte count, output digest and exact error including location or null for every trial. Verified three ordered trials per case, common system digest, Python build, positive elapsed and CPU times, positive case peak and null approval. The new directory contains only configuration and eleven cases. The seven historical comparisons cover axes, bits, depth, nodes, samples, steps and token. Lookup is excluded. The worker, image and options match the historical configuration.

Recomputed SHA-256 over raw bytes, with no text or newline conversion. Directory pins hash the UTF-8 bytes of Python json.dumps of the filename to raw digest map with sort_keys=True and default separators, following tests/test_reader_limits.py.

| Object | SHA-256 |
|---|---|
| mi-domain-166a, 12 files | 30888cd0029fb685a2ee3643c841de4768dbe2be6e175093f42f1754b54785e4 |
| research/release/limits-observation, 9 files including lookup, matches historical test | b95ddb62ec95dd08f3e7e409a8238b27811f3cac90cd03c4f4dcc555af959518 |
| domain_limits.py, matches predictions and configuration | a2bbbe03578a79b746f503f4e2a7530bd033d14e44a7e2fa0a3b5a3d06587ea8 |
| reader_limits.py, matches helper and historical driver | a2026c7b3a15055cf689557a5aa9eb19e0a906c19a4c9333599f8cdf682b4782 |
| mi-dist-166a/distribution.zip, matches configuration and all eleven records | e24d3d0ca1df83974aa9516e4475d592202d244c94a729e9ea25aa62b048f1e3 |
| Unique domain.zip in distribution, matches driver and all eleven records | 00ff05123d77dd96d68a48959ac40bc8a1c0da86a6179a2ed3969df4e34ae2ed |

The embedded measurement/covariance.py, linear.py and exact.py match local source bytes. The historical records identify a different distribution and library. Agreement covers these saved examples only. The logs store digests rather than payloads, so output sizes are predictions only. Generic comparisons share the historical generator and establish agreement without independently deriving those 21 answers. Static inspection cannot authenticate execution, reproduce timing or memory usage, establish performance guarantees or confer qualification. No experiments were run.
