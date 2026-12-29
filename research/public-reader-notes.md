# Independent synthetic rehearsal

Run from the repository root with Python 3.13 and the
[two pinned archives](extended-kit.md) in the parent directory.

```sh
python -I -B -S research/public_reader.py ../extended.zip ../third.zip
```

The program checks both archive digests before parsing their contents. From the application it reads only example/references.json. It reads the ledger's measurement records to find the seven pre-seal reference bodies. The implementation used public documentation, including the finite references, elapsed, context, expressions and reference design guides. It did not run or inspect packaged source, tests or previous result files. No external research or package installation was used.

Two isolated runs returned identical 2,055-byte UTF-8 JSON with sorted keys, compact separators and one final LF. The SHA-256 was `8650a0d741cfd601d164b6d81ff3d60b7c6d6e730f8b6e14a9aafeda82f78fc0`. Capture the stdout byte stream directly to preserve line endings.

## Expected values

| Reference | Value and supporting detail | Axis varied |
| --- | --- | --- |
| duration | 1160 − 420 = 740 ms, endpoint end | clock-basis |
| eligible-count | 2 members, a and c | completeness |
| empirical-quantile | 3 s, rank 3 of 4, contributor c after b in the tie | endpoints |
| exposure-rate | 3 events divided by 4 units of merged exposure = 3/4 | ascertainment |
| ordered-judgment | A, B and C unanimously chose mid, zero-based position 1 | administration |
| proportion | a and c among a, b, c and d = 1/2 | ascertainment |
| sample-mean | (1 + 1 + 9) / 3 = 11/3 s | estimand |

Each row uses its lexicographically first axis for three independent variations. The unchanged findings yield valid-comparison. A different finding yields invalid-comparison. A typed unavailable gap yields insufficient-evidence. Removing the selected meaning from the understood set yields unsupported-interpretation. Each outcome appears seven times across the 28 trials. All other conditions stay fixed. The first three trials assume every meaning is understood.

## Limits and discrepancies

The canonical hashes for these objects match when compact sorted JSON includes the terminal LF. The body, definition, design, duration support and finite assessment bindings checked by the reader all matched. The pair and review hashes match canonical JSON strings of their synthetic IDs. No discrepancy with the arithmetic or the decision table was found. Comparison against another implementation is left to a separate reviewer to keep this reading independent.

This is a fixed-input calculation and comparison exercise. The reader assumes the supplied artificial findings and support availability, including the invented method and review labels. It does not resolve external claims or nested finite support, verify the ledger's full chain of authority, or authenticate any evidence. It handles only the exact examples, including the single-clock case, complete populations, aligned samples, complete unanimous panel and unconditional same-label rules. It does not implement general schema validation, missing-record precedence, unit bridges, or arbitrary replacement inputs. The changed assessments are in-memory thought experiments with no separately issued evidence. No use, publication, release or scientific approval follows.
