# Reader work bounds and measured limits

The first-edition [boundary](../boundary.md) specifies mathematical work
and representation limits. They apply jointly. One permitted input size
cannot override a different exceeded limit. Check each operation's domain,
evidence and authority separately. The following are engineering controls.

## Work accounting

- The [product reader](../../measurement/product.py) charges at most 4,096
  records and 4,096 edges across the supplied products. It rejects derivation
  depth above 32. After ordering, one reverse scan collects required nodes
  in a set. One forward scan emits each selected record once. A diamond
  contributes multiple edges and one shared prerequisite. Common lookups,
  sorting, evidence checks and archive verification are additional work.
- The [scalar compiler](../../measurement/expression.py) counts repeated
  dependency expansions, references, both conditional arms and operator
  nodes. Reject a 33rd level or a 4,097th node. Each visit descends into
  each required child at most once. For the doubling probe, the initial
  reference and literal cost two nodes. Each level doubles that count
  and adds a reference and operator. Ten levels cost 4,094. Counting only
  distinct definitions would miss the excess with three more negations.
- [Arithmetic](../../measurement/exact.py) charges at most 1,048,576 steps
  on one meter, including nested power multiplications. For a nonzero
  exponent of magnitude at most 4,096, binary powering needs at most
  13 accumulator products and 12 squares, plus the original charge and
  at most one reciprocal. The 4,096-bit bound applies to checked
  intermediates even if a reduced result would fit. The token bound
  counts UTF-8 bytes. The step probe exercises the meter directly.
- [Linear products](../../measurement/linear.py) with output, contracted
  and input counts m, k and n require mkn multiplications and mkn additions
  from zero. At 64 per axis that is 524,288 scalar steps before any other
  work. The two coefficient grids and output contain 12,288 cells total.
- [Sample ordering](../../measurement/sample.py) uses stable merges. At
  65,536 values the 16 passes need at most 16 × 65,536 − 65,535 = 983,041
  comparisons. Linear rank and interpolation add at most five arithmetic
  applications. The test uses a one-unit system without conversion edges.
  The odd multiplier 277 permutes residues modulo 65,536. Omitting the
  final residue 65,259 leaves median 32,767. The full median is 65,535/2.
  Weighted inputs consume two scalar slots per observation.

These counts bound the named kernels. They do not bound arbitrary input
bytes, platform costs, aggregate memory or independently executed specialist
procedures. Enforce package limits, request size and host resource controls
before evaluation. Reject unsupported limits without truncation. Never
reset a meter mid-operation to admit additional work.

## Offline observation

The [independent reconstruction](reader-limit-review.md) checked all
21 requests and full output digests, the exact seven refusals and the
unapproved lookup. The [logs](limits-observation/config.json) cover
the retained development distribution dated by its own selection. Each
family used a fresh Linux process in a separate capped offline container
with CPython 3.12.16. A family measured below, at and above the bound in
that order. Values below are single observations at the bound. Peak
resident memory covers the whole process, including staging and all three
trials. Timing excludes request generation and result verification.

| Family | Bound | Elapsed ms at bound | Peak KiB for family |
| --- | ---: | ---: | ---: |
| [Depth](limits-observation/depth.json) | 32 | 0.701 | 34,428 |
| [Expanded nodes](limits-observation/nodes.json) | 4,096 | 82.457 | 34,456 |
| [Integer bits](limits-observation/bits.json) | 4,096 | 1.530 | 34,332 |
| [Meter charges](limits-observation/steps.json) | 1,048,576 | 429.047 | 34,440 |
| [Square axes](limits-observation/axes.json) | 64 | 3,341.536 | 39,232 |
| [Sample scalars](limits-observation/samples.json) | 65,536 | 6,400.845 | 79,504 |
| [Token bytes](limits-observation/token.json) | 1,024 | 0.129 | 34,336 |

The [first duration lookup](limits-observation/lookup.json) used a fresh
reader after staging. Import took 168.099 ms, product opening and validation
97.212 ms and the first query 0.388 ms. Peak resident memory was 32,288 KiB.
The query remained unqualified. The filesystem cache was uncontrolled.
Product opening excludes SCES checks and full distribution qualification.

## Reproduce

From the trusted verifier checkout with the pinned local image available,
supply the verified distribution file, external digest and new external
directory. The [runner](capacity_check.py) starts one [probe](reader_limits.py)
at a time without a network or image pulls. Keep the original observations
and use separate directories for each repetition.

```sh
python -B -m research.release.capacity_check "$ZIP" "$DIST" "$OUTPUT"
```

Require exit zero and all eight logs. Compare input and output identities,
sizes, statuses, environment and library. Explain measurement variation
separately. This rehearsal supports retaining the tested limits pending
confirmation on the protected distribution. A change in the library
requires a new reviewed probe binding. Require fresh stress measurements
and independent reproduction on the actual candidate before sealing.
No latency target, guaranteed memory ceiling or permission to execute
untrusted code follows from the observed timings.
