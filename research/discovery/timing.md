# What a matching duration can establish

Follow-up to [operational analysis](operational.md) for 01, 14 and 22.
The [method](../../sces/artifacts/methods/timing-procedure-1.md) states
three distinct models. The only external premise is the role of model and
calculation in a procedure under [VIM 2.6](https://jcgm.bipm.org/vim/en/2.6.html).
The synthetic assumptions do not characterize any real application.

## Consequences under those assumptions

For a responsiveness construct, choose an event pair and specify the
clock and calculation. With ideal timestamps the result is the difference
between the readings at those events, scaled to a time unit. Different
event pairs can agree on one trace and disagree on another. Conversely,
different coordinate conventions can give identical durations for every
pair when both readings share the same origin shift and the change in
rate is compensated. A common scale alone leaves a possible alignment
error. Even a common grid need not resolve two events.

Keep three decisions separate.

* A procedure identity check can require exact event semantics and model.
  See the [conditional comparison controls](../../tests/test_context.py).
* A numerical bridge requires its own warrant. Under the exact affine
  assumptions, substituting the transformed readings proves cancellation
  for the same events. It cannot identify the events or establish a
  real instrument's calibration.
* A recorded duration at finite resolution can be zero. It establishes
  neither zero physical time nor a positive interval of activity. The
  [time controls](../../tests/test_temporal.py) use exact subtraction for
  readings, and require separate positive support for occupancy. Do not
  insert a fictitious tick. A missing endpoint supplies no exact duration.

These are necessary distinctions for conditional interpretation. A claim
of empirical proxy validity, transfer to another population or substituting
one protocol for another still needs its own evidence. The represented
relation, operational realization and model each contribute a separate
premise. Retain competing accounts and their scope limits in the linked
analysis.

## Contrary and correction searches

Web reader, 2026-12-29 at 05:40 UTC, English. Listed in returned order.
No correction changing the cited 2012 entry was identified. Timing
standards and clock hardware can violate the synthetic assumptions.
They cannot disprove the algebra within the declared domains. The adverse
cases expressly vary the endpoint, offset and resolution. The floor bound
does not cover drift, jitter, censoring or an unspecified quantizer.

`site:bipm.org "measurement procedure" 2.6 JCGM 200 corrigenda change VIM`

1. [f0e1ad45-d337-bbeb-53a6-15fe649d0ff1](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf/f0e1ad45-d337-bbeb-53a6-15fe649d0ff1) — Same vocabulary origin, no independent corroboration
2. [2.6.html](https://jcgm.bipm.org/vim/en/2.6.html) — Same vocabulary origin, no independent corroboration
3. [f0e1ad45-d337-bbeb-53a6-15fe649d0ff1#page=34](https://www.bipm.org/documents/20126/2071204/JCGM_%20200_2012.pdf/f0e1ad45-d337-bbeb-53a6-15fe649d0ff1#page=34) — Same vocabulary origin, no independent corroboration
4. [VIM4_CD_210111b.pdf#page=30](https://www.bipm.org/documents/20126/54295284/VIM4_CD_210111b.pdf#page=30) — Draft outside cited edition
5. [f0e1ad45-d337-bbeb-53a6-15fe649d0ff1](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf/f0e1ad45-d337-bbeb-53a6-15fe649d0ff1) — Same vocabulary origin, no independent corroboration
6. [JCGM_200_2012.pdf#page=85](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf#page=85) — Same vocabulary origin, no independent corroboration
7. [JCGM_200_2012.pdf#page=81](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf#page=81) — Same vocabulary origin, no independent corroboration
8. [2.7.html](https://jcgm.bipm.org/vim/en/2.7.html) — Other entry, no replacement for 2.6
9. [2.5.html](https://jcgm.bipm.org/vim/en/2.5.html) — Other entry, no replacement for 2.6
10. [2.41.html](https://jcgm.bipm.org/vim/en/2.41.html) — Other entry, no replacement for 2.6
11. [2.22.html](https://jcgm.bipm.org/vim/en/2.22.html) — Other entry, no replacement for 2.6
12. [2.1.html](https://jcgm.bipm.org/vim/en/2.1.html) — Other entry, no replacement for 2.6

`site:w3.org resource timing responseStart requestStart equal timestamps timing same procedure boundaries`

1. [WD-resource-timing-2-20210301](https://www.w3.org/TR/2021/WD-resource-timing-2-20210301/) — Specific browser protocol outside the abstract trace model
2. [resource-timing-1](https://www.w3.org/TR/resource-timing-1/) — Specific browser protocol outside the abstract trace model
3. [WD-resource-timing-2-20200123](https://www.w3.org/TR/2020/WD-resource-timing-2-20200123/) — Specific browser protocol outside the abstract trace model
4. [WD-resource-timing-20151028](https://www.w3.org/TR/2015/WD-resource-timing-20151028/) — Specific browser protocol outside the abstract trace model
5. [WD-resource-timing-2-20190516](https://www.w3.org/TR/2019/WD-resource-timing-2-20190516/) — Specific browser protocol outside the abstract trace model
6. [WD-resource-timing-2-20190307](https://www.w3.org/TR/2019/WD-resource-timing-2-20190307/) — Specific browser protocol outside the abstract trace model
7. [WD-resource-timing-20110524](https://www.w3.org/TR/2011/WD-resource-timing-20110524/) — Specific browser protocol outside the abstract trace model
8. [WD-resource-timing-2-20200218](https://www.w3.org/TR/2020/WD-resource-timing-2-20200218/) — Specific browser protocol outside the abstract trace model
9. [CR-resource-timing-20140624](https://www.w3.org/TR/2014/CR-resource-timing-20140624/) — Specific browser protocol outside the abstract trace model
10. [WD-resource-timing-20150924](https://www.w3.org/TR/2015/WD-resource-timing-20150924/) — Specific browser protocol outside the abstract trace model
11. [WD-resource-timing-20151023](https://www.w3.org/TR/2015/WD-resource-timing-20151023/) — Specific browser protocol outside the abstract trace model
12. [WD-resource-timing-2-20200818](https://www.w3.org/TR/2020/WD-resource-timing-2-20200818/) — Specific browser protocol outside the abstract trace model

`site:nist.gov clock offset time interval measurement difference frequency scale time synchronization`

1. [time-and-frequency-z-f](https://www.nist.gov/pml/time-and-frequency-division/popular-links/time-frequency-z/time-and-frequency-z-f) — Real clock context outside the ideal affine and grid models
2. [time-and-frequency-z-ti](https://www.nist.gov/pml/time-and-frequency-division/popular-links/time-frequency-z/time-and-frequency-z-ti) — Real clock context outside the ideal affine and grid models
3. [nbsmonograph140.pdf#page=251](https://nvlpubs.nist.gov/nistpubs/Legacy/MONO/nbsmonograph140.pdf#page=251) — Real clock context outside the ideal affine and grid models
4. [2488.pdf#page=9](https://tf.boulder.nist.gov/general/pdf/2488.pdf#page=9) — Real clock context outside the ideal affine and grid models
5. [462.pdf#page=2](https://tf.nist.gov/general/pdf/462.pdf#page=2) — Real clock context outside the ideal affine and grid models
6. [NIST.TN.2189.pdf#page=13](https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.2189.pdf#page=13) — Real clock context outside the ideal affine and grid models
7. [how-do-we-know-what-time-it](https://www.nist.gov/atomic-clocks/how-do-we-know-what-time-it) — Real clock context outside the ideal affine and grid models
8. [nistspecialpublication559r1.pdf#page=56](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication559r1.pdf#page=56) — Real clock context outside the ideal affine and grid models
9. [1496.pdf#page=5](https://tf.nist.gov/general/pdf/1496.pdf#page=5) — Real clock context outside the ideal affine and grid models
10. [timekeeping-and-clocks-faqs](https://www.nist.gov/pml/time-and-frequency-division/timekeeping-and-clocks-faqs) — Real clock context outside the ideal affine and grid models
11. [time-and-frequency-z-ch-cy](https://www.nist.gov/pml/time-and-frequency-division/popular-links/time-frequency-z/time-and-frequency-z-ch-cy) — Real clock context outside the ideal affine and grid models
12. [commonviewgps.htm](https://tf.nist.gov/time/commonviewgps.htm) — Real clock context outside the ideal affine and grid models
13. [think-you-know-what-second-it-will-likely-change-next-decade](https://www.nist.gov/blogs/taking-measure/think-you-know-what-second-it-will-likely-change-next-decade) — Real clock context outside the ideal affine and grid models
14. [time-and-frequency-z-st-sy](https://www.nist.gov/pml/time-and-frequency-division/popular-links/time-frequency-z/time-and-frequency-z-st-sy) — Real clock context outside the ideal affine and grid models
