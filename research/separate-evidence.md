# Isolating common evidence and receipt checks

These controls supplement the [common dossiers](common-dossiers.md).
They reuse seven questions and leave the original review bytes intact.
Read the [predictions](separate-oracle.md) before examining the
[observations](separate-review.md). No synthetic evidence, trust anchor or
engine status here authorizes an actual result.

Run in the [pinned environment](../docs/governance.md) from this checkout.

```sh
python -B -c "import sys; from research.separate_evidence import replay, encode; sys.stdout.buffer.write(encode(replay()))"
python -B -m unittest tests.test_separate_evidence
```

Preserve stdout as bytes, the exit status, runtime and checkout identifiers.
The first command emits the 49 requests and results, including the live
field order for comparisons. The second checks the full canonical digest
and runs the additional receipt tests. Keep these counts separate from
the original 420 branch obligations.

## One change at a time

The fixture assigns 23 keys to seven operations, four records, eight
facts and four links. Only one status changes per intervention. Reversing
record order is a separate control with a recomputed source digest.
Equal semantic results do not permit approval transfer between documents.

Withdrawing or disputing the named operation prevents a value. Withdrawing
a relevant record or fact can instead leave the original observation
visible, a field unknown, or a membership unresolved. A withdrawn edge
can leave an apparently complete dependency order and no field gaps.
The trace still reports the withdrawn key and the overall result remains
unresolved. Never use a nonempty list, resolved link or empty gap list as
independent authorization. Unused keys are negative controls. The filter
also retains an unrelated missing revision in its baseline.

## Receipt boundary

The additional developer tests use a process-local simulated clock and
synthetic receipts. They exercise the inclusive start, exclusive end,
expiration after opening, explicit historical replay, changed document
and changed evidence inventory. The cached engine checks time but cannot
observe a change in the host's external trust list. The host must refresh
its trusted inputs and withhold a provisional result when the decision
is withdrawn. See the [admission and finish checks](../docs/operation-admission.md).
The simulated current status in the test does not establish a trusted
release or demonstrate an external service.
