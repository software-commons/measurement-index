# Offline handoff of an eligible event count

[The runnable example](role_handoff.py) uses fictional records held by
six consumers. These are illustrations of the open contract. No registration,
live repository, publication, or approved execution is involved. Each role
keeps its own exact reference. No role assignment is built into the reader.

| Role | Local decision or fact |
| --- | --- |
| Language | The example construct emits an event. |
| Capability | The condition concerns eligible emissions in the observed frame. |
| Context | The planned population contains eligible IDs a, c and d. |
| Workload | Plan four IDs a through d for the named batch. |
| Observation | The actual frame contains a, b and c. Eligible reports c, a, a contain one repeat. Completeness is stipulated only for this frame. |
| Atlas | Set a minimum of three eligible events in this frame. Changing the minimum to two changes the decision without changing the count. |

One stable ID identifies one event in this synthetic population. The
intersection is a and c. The missed planned ID d is outside the realized
frame. Do not infer a batch total, rate or number of independent replicates.
If completeness is unknown the example withholds the decision. A conflicting
report or mismatched population fails the fixture checks.

## Run against verified artifacts

Use an isolated interpreter and a trusted copy of the script outside the
consumer folder. Verify each distribution and the installed library
independently first. Supply file digests for the library and foundation
archives and the canonical document digest for knowledge.json. Use the
exact event manifest, not a version label, as the source of the latter two.
Follow the three fresh invocations in the domain workflow. For each run use
a new external output file and preserve the original bytes.

```sh
python -I -B -S role_handoff.py "$FOLDER" "$LIBRARY" "$ARCHIVE" "$DOCUMENT" "$EDITION" "$REVISION" > "$NEW_OUTPUT"
python -I -B -S role_handoff.py compare "$PREVIOUS" "$CURRENT" "$REPLAY"
```

The comparison covers the fourth rehearsal and the fifth projection.
It requires identical old and replay bytes, a changed edition and document,
a revision change from 4 to 5, and a stable definition and result. Even
with identical arithmetic, do not mix pins. Each of the six private copies
is individually challenged with a moving edition, different document,
revision, kind and namespace. The reader with missing schema support
must abstain. The declared feature set here simulates an installed host.
It does not turn the local calculation into an authorized reader result.

Keep output with the exact candidate, inputs, interpreter and script pins.
After an advisory, exclude the affected lock from current use. Preserve
its historical replay. Only an independently eligible unaffected edition
can support current rollback. Otherwise abstain. See the separate
[withdrawal and recovery tests](../selection_checks/transitions.md).
Repeat the handoff against the protected release bytes before taking
release credit. This example establishes no downstream scientific result.
