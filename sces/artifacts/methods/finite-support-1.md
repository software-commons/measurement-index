# Finite observations and exposure

These are five local mathematical models of calculation within a
procedure in the sense of VIM 2.6. VIM supplies terminology only.
No adoption of these choices by JCGM is implied.

Assume exact rational coordinates, complete capture and stable identities
within one declared procedure. Each element has one resolved membership.
A repeated record with inconsistent membership or value is outside the
model. Resolve pending eligibility, missing data and incompatible clocks
before attempting a point calculation. Do not infer independent sampling
from distinct IDs.

1. Distinct. Start with a closed finite frame F. Each eligible report
   identifies one member. Form E from the resolved eligible IDs and
   count the elements of F intersect E after checking E is a subset of F.
2. Share. Require Q contained in E contained in F by identity. Divide
   the size of Q by the size of E only for nonempty E.
3. Union. Use a finite list of intervals [s,t) with s < t in one time
   unit on a common axis. Length is t minus s. Define covered length by
   summing the widths of disjoint covered cells.
4. Exposure. Give each of finitely many subjects its own interval list
   under the union model. Each distinct event belongs to one subject
   and must occur on that subject's support. Divide the count by total
   subject-time only if positive. Contrast with an explicitly different
   denominator using covered elapsed time across subjects.
5. Center. Use one aligned reading per distinct eligible ID, with an
   interval or ratio representation and separately justified equal
   weights. Apply the same exact affine map to every reading, with
   positive multiplier and a shift permitted by the scale. The mean is
   the sum of readings divided by the number of IDs for positive size.

These calculations neither select a frame nor validate a measurement,
instrument, exposure convention, unit conversion or empirical claim.
They give no estimator for an unobserved population.
