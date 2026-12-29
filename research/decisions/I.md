# I · Experimental units

Use the reviewed premises in [08](08.md), [12](12.md) and [13](13.md).
All seven direct links use revision 1. See [inference discovery](../discovery/inference-scope.md)
and the [design pass](../discovery/experimental.md). Restrict
the [reader](../../measurement/experimental_units.py) to the
[exact matched protocol](../../docs/matched.md). Its output reconstructs
the submitted design and cannot supply a missing one.

Call `measurement.experimental_units.reconstruct` with the same arguments
as the matching check. For each role group the row keys by label, with
pair membership separately. Scope each label to the request and role.
A group in one partition nests in a group in another if its rows are
a subset. Inspect intersections for crossing. Preserve partial rosters
on refusal. List labels reaching more than one declared replication.
These are questions for the dependence review. A repeated period label
across studies is not necessarily reuse of a person. Conversely two
different labels could hide one person. Verify the crosswalk, membership,
sampling stages and identities externally. The exact independence warrant
must cover all intersections. Use that count only for its stated partition
and only when the comparison passes. An independent replication study
additionally needs the separate new-data check of sampling-replicate.

Design-assignment and design-dependence distinguish the assignment
unit and dependence among its readings. For two machines with one
treatment each, taking two readings per machine cannot create more
than two assigned machines or a second machine within either treatment.
With one common site even the site count is one. An observational unit
may be the machine measured twice or a particular job on that machine.
Specify that choice. Inference about future sites needs its own
sampling and inferential design. The [tests](../../tests/test_experimental_units.py)
change the observation unit, preserve the assignment unit and expose
overlap even when two labels suggest two replications.

Sampling-stages requires preserving the selection path. A subsample
taken at conditional probability 1/4 after a first-stage probability
of 1/2 has weight 8 before adjustments. Replacing this with the first
stage's 2 loses the second stage. Require the applicable response and
poststratification adjustments, frame and eligibility. The [inference
tests](../../tests/test_inference.py) reject an interview weight for
an exam sample or a variance rule that disregards the planned clustering.

Under four independent fair binary draws the mean has variance 1/16.
Duplicating each of two independent draws gives 1/8. For the same
statistic with the specified independent reference this is a variance
ratio of 2. An independent mean with equal variance in this model
takes two draws. For unequal repeats 3 and 1 the variance is
(9 + 1)/64 = 5/32, giving equivalent sample size 8/5 under the same
inverse-size law. This fractional precision equivalent is neither
a count of machines nor a degrees-of-freedom rule. Use survey-effect
and survey-variation only with the specified same-size sampling
reference. The unequal-repeat calculation motivates checking size
imbalance and dependence. Use sensitivity-units for the level of
inference under group assignment. No universal
design effect follows. The reader leaves effective sample size null.

Stop at reconstructing the bounded design, challenging substitutions
and refusing automatic independence. Reopen on changed partitions,
warrants, eligibility, sampling reference or model. No fit or actual
independence finding follows.
