# Paired validation through the inspection package

The [path trials](shadow-paths.md) stopped at the investigation decisions.
This exercise consumes each evaluator's own eligibility, edition and
decision records in a fresh build. It compares all bytes returned by two
builds per phase. It cannot authorize a release or a shortcut in CI.

## Reproduction

Use an isolated, clean checkout of Measurement Index at
`3efb23b72535e749b7c943a9307903136ab147fe`, with full history.
Supply SCES at `ab26f278422772f2d9e5d4dd016407d14372a710`
and Commons Engine at `a86b40ced8a6c064b47033a14bcfcbd16f16a35f`.
Make the Engine importable, install the pinned validator requirements
and use a fresh external destination. The observation used Python
3.13.5 on Windows. Independently establish the trusted base before
running. Hold source and tools fixed throughout.

```sh
python -B -m research.integrated_shadow ../sces c167f41ed328cf33d6c3343db29cd1a3e18cf30b ../paired-3efb23b
```

Require a successful exit and `complete.json`. Check its two summary
digests against the raw files, each summary's log digest against
`registry.json` and the two build summaries against the corresponding
files. Preserve local logs privately because they include machine paths.
Paths, clock and execution times vary. Within a phase, both evaluations
must agree including the assessment instant. Compare across phases after
removing only the top-level assessment time from the registry result.
Require identical product bytes throughout.

The 11 products cover two inspection archives, the inputs, resolution,
branch and reference reports, package receipt, reader review, synthetic
consumer archive, dependency plan and independent comparison. The
inspection archive retains its own historical source identity. No product
is read from a previous build as a substitute for construction.

## Observation

| Phase | Full registry (s) | Trial registry (s) | Full products (s) | Trial products (s) | Reused schema calls | Reused investigations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cold | 140.16 | 11.12 | 20.58 | 20.28 | 0 | 0 |
| Warm | 133.64 | 7.57 | 20.70 | 20.58 | 2,672 | 37 |

A separate reviewer [checked the saved data](../research/equivalence-observation.md)
with a standalone reader. Copy the [checker](../research/equivalence-observation.py)
from this documentation revision beside the external `paired-3efb23b`
directory and run it there with Python without optimization.
The process exited successfully. All 44 product files matched their
pins, the recursive certificates agreed and neither phase fell back.

| SHA-256 subject | Digest |
| --- | --- |
| Completion file | `2791bf29c560e5335da6c4a53ce2b322be41e3704e4e6fdfcaf27e8d69c90c27` |
| Cold summary | `ce4350c3a2d210b10c7ad4fc8a7e7a31833bc52ce69df75c8f645d4523453f5b` |
| Warm summary | `6ef07d385ab103786a0ae09e4dcb755918fa2ce37543123bd366569605d97440` |
| Registry result excluding assessment instant | `03a2257cd0cb9bc2919921858f1bac57e28573b7c0633cc2de671fabe1c281da` |

Each history batch covered 1,440 entries and each registry path visited
1,336 distinct records once in registration and once in eligibility.
The cold trial already uses batched history reads. The timing difference
between full and trial includes this change even when reuse is zero.
One consecutive pair cannot isolate a causal speedup from caching or
establish a release throughput estimate.

## Limits and remaining tests

The [earlier controls](validation-shadow.md) remain mandatory. The trial
records every eligible skip and repeats the complete downstream build.
The two lanes share construction code, a process and a quiescent checkout.
Their equality cannot detect a shared specification error. The trial
still rejects an active publication selection. Require independent
read-set review including absent lookups, changed dependencies and
withdrawals, selection and release-path checks, two independent clean
builds and fresh qualified-candidate verification before relying on
incremental results for decisions. Keep running all required full checks.
