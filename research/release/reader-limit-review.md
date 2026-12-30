# Independent reconstruction of the reader limits

I checked the retained development observation mi-limits-154a against
the distribution with SHA-256
252808b20b62eb2ee50b6270d3c3ccf49da62505e1eb6e1b8b4555b2017dd852.
The archived driver and working copy both hashed to
a2026c7b3a15055cf689557a5aa9eb19e0a906c19a4c9333599f8cdf682b4782.
The actual library hash was
2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772.
I inspected the packaged source and observation files and used separate
standard-library calculations. I did not import the project, rerun the
containers, measure host load or independently authenticate the producer.

## Result reconstruction

For each boundary I independently encoded requests at the limit minus
one, the limit and the limit plus one. All 21 byte counts and SHA-256
values matched. I constructed the expected full responses, including
traces and exact diagnostic paths, and matched all 21 output hashes.
The seven excess inputs returned the expected unsupported diagnostics.

- At depth 32 the literal with 31 negations is false. Depth 33 reaches
  the extra child path. For the repeated conjunction the expanded node
  count grows from two by doubling and adding two, reaching 4,094.
  Additional negations produce 4,095 through 4,097. The extra final
  expansion reaches /definitions/0. I reconstructed the preorder visits,
  including every repeated dependency.
- The 1,024-byte key uses ASCII. This checks the exact byte boundary
  but does not discriminate character counting from byte counting.
  The rational literal is two raised to one less than the bit count.
  This series checks parsing and rendering. It cannot establish that
  every intermediate operation observes the same bound.
- The 1,048,576-charge series directly exercises the meter. It does
  not measure the maximum cost of a compound calculation.
- For square all-ones matrices every output coefficient is the axis
  count. At 64 axes all 4,096 entries match, with 262,144 products and
  as many additions including accumulation from zero.
- Multiplication by 277 permutes the residues modulo 65,536. The short
  frame excludes 65,259, above the middle. Its median is 32,767. The
  complete frame yields 65,535/2. I recovered contributing labels by
  the modular inverse of 277 and checked ranks and interpolation weights.

I reconstructed the duration lookup from the knowledge document,
including identity, the selected row and all eight evidence keys cited
by the operation, row, facts and links. Its unqualified response digest
was a3755e6ed8e2134cfd9ab728f3b3f39bb05a8935515c258c399d998bdab7d5d3,
matching the retained observation. No approval was present.

## Measurement scope

The first Engine import took 168.099 ms, opening and validating the
foundation 97.212 ms and the first lookup 0.388 ms, rounded separately.
These are intervals in a fresh process after staging the files. They
exclude container startup and initial archive work. They do not establish
cold storage behavior. The validation interval concerns product loading,
not the SCES release suite.

The maximum recorded process high-water mark was 79,504 KiB for the
sample sweep. RSS includes staging, interpreter, request generation and
all three sizes in each process. The timings exclude request generation
and expected-answer checks. They use different clock readings for
elapsed and CPU time. No individual timing is a throughput or worst-case
guarantee. One-axis-at-a-time probes cannot bound simultaneous maxima.
Keep these observations separate from protected edition qualification.
