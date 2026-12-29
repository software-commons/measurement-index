# Traceability and conditions of use

Call `measurement.calibration.assess(raw, expected_digest, decisions=...)`
on the canonical [request](../schemas/domain/calibration.schema.json).
The [example](../research/calibration_example.py) describes a single
result. Each material input and each calibration input names a local
source, a pinned value record and its exact time of use on a common
pinned scale. A source resolves to a calibration step or a terminal
reference. Multiple paths may reach the same step. Never count a shared
contribution twice. The dependence assessment must reconcile shared
standards with the [budget](uncertainty.md).

For every step document instrument identity, conditions, the relation
between standards and indications with uncertainties, the relation from
indication to result, uncertainty contribution, resolution, drift,
correction and residuals. Parent roles identify all standards used to
make that step. Terminal records identify the reference, realization,
applicable dates and limitations. The host verifies these against each
use, the pinned time basis and the complete inventory of material inputs.
A terminal cannot substitute for an undocumented procedure. An omitted
input can only be caught against an independent inventory. Preserve it
as an unresolved use if the input is known and its chain is unavailable.

The step interval [start,end) is a downstream claim of validity for
uses of that step. Require a supported interval and instrument history,
including adjustments, interruptions and the basis for any transfer
between dates. Split discontinuous intervals into separate records.
Do not impose a common recalibration period. An earlier standard may
have been valid when a device was calibrated even if it has since expired.
A device may have drifted before its scheduled check. An in-range date
alone supplies no affirmative evidence. Assess chronology, calibration
scope, units and residual allowance in the corresponding role decisions.
Keep time instants on the application scale distinct from edition dates.

The digest covers the entire request including observed controls.
Every external decision binds that digest, an escaped role path and
the exact immutable reference. Reassess changes. A null premise,
missing source or absent decision withholds support. Document justified
inapplicability by reference. A use outside a declared interval excludes
the chain only if the result, application, material inventory, common
time basis, timed value, source instrument, conditions and validity
are supported. The inventory must warrant the exact paths and uses.
The validity record must establish the interval for that step. Report
all numeric mismatches separately from decisive ones with their premises.
Unsupported interpretation takes precedence over exclusion,
then insufficient evidence (including conflict), then conditional
applicability. Inspect individual dispositions and paths even on refusal.
Invalid pins, ambiguous names, unused records, empty declared intervals
or cycles are malformed. Limits are 256 entries per table and 4096 uses
including parent edges. Exceeding limits or changing profiles is unsupported.

Traceability considers the result, application, inventory, time basis,
dependence and every connected step, use and terminal. The additional
use assessment requires an uncertainty budget, fitness decision, control
plan, actual controls and confounding assessment. It cannot establish
causation. No original observations, device certificates or treatment
assignments are issued here.
