# Event rate per subject-time

Use `measurement.exposure.rate(raw, expected_digest)` with a pinned [exposure request](../schemas/domain/exposure.schema.json) and the SHA-256 of its Commons Engine canonical encoding. This development adapter implements the numerical rule of the [candidate](../registry/candidates/reference/exposure-rate.json).

## Applying the method

The caller resolves the method, frame, subject grain, clock, time unit, event inclusion, identity, risk and capture evidence pins. Bind all coordinates to one aligned clock and unit before constructing the request. Include only qualifying occurrences. The reader checks pin shape and consistency. A pin alone cannot prove calibration, enrollment, applicability, event identity or complete ascertainment. Preserve the alignment and conversion evidence with the original observations.

Use a positive half-open observation window and positive half-open support intervals [start,end) entirely within it. The subjects table lists enrolled IDs, including those without risk time. An empty interval list with no gap means confirmed zero support. Within each subject sort intervals by start then end and merge overlapping or touching intervals. Each elementary segment contributes its length exactly once whenever any interval for that subject covers it. Sum the resulting lengths across subjects, including simultaneous contributions by different subjects. This produces subject-time, distinct from the global span and the global union.

The exposure field can supply a reconciled total, in which case it must equal the derived denominator exactly. Null requests calculation from the support alone. Require null for an incomplete frame or partial support. A missing capture log does not invalidate a separately complete denominator.

Event IDs are global to this request. An exact repetition counts once. A changed subject or instant for the same ID invalidates the request. Different events can share an instant. Reject events outside the observation window. Find the first merged interval of the event's subject whose end exceeds its instant by binary search. All earlier intervals have ended. If this interval starts later, every later interval does too. Membership therefore requires that this interval exists and its start is at most the instant.

## Partial results and limits

Declare a reason for unknown enrollment in frame_gap, missing qualifying occurrences in capture_gap and incomplete timing support in each affected subject's gap. Null means the corresponding scope is declared complete. A nonlisted subject in an open frame or an uncovered instant for a subject with incomplete support leaves the event pending. The same discrepancies with complete corresponding evidence are invalid. A gap elsewhere does not excuse them. Existing confirmed subjects and intervals are retained. This profile cannot represent uncertain exclusion of an already enrolled subject.

Any gap withholds the rate and reports insufficient support. Otherwise zero denominator is undefined. Positive exposure and no events yield zero. Preserve the ratio, underlying counts, supported and pending IDs, subject breakdown and request. A conditional value does not authorize a comparison or imply independent occurrences, stable intensity or desirability.

The reader supports up to 4096 subjects, 4096 event rows before deduplication and 4096 intervals across all subjects. Schema checks only bound intervals per subject. The runtime also limits names and reasons to 1024 UTF-8 bytes. Use the [exact arithmetic limits](exact.md) across one request. Sort subjects by Unicode code point and interval runs by stable bottom-up merging with widths 1, 2, 4 and so on, taking the left item on equality. Charge comparisons, subtraction, addition and division through the shared budget. Steps refer to a specific input order. The report binds the full request digest.

The [synthetic service and device requests](../research/exposure_example.py) reproduce the [independent examples](../research/reference-cases.md). Device instants are already divided by 24 to express days. The two examples require 39 and 27 scalar calls respectively. Run `python -B -m unittest discover -s tests -p test_exposure.py` for adverse cases and a separate integral-grid check.
