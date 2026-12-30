# Independent static review of existing candidate retention

I inspected the initial retain_event.py, candidate_verification.py, first_edition.py,
offline_candidate.py, offline_worker.py, domain workflow, first-edition and
selected-verification instructions. I did not run project code, inspect live
settings, verify an actual event or authorize selection.

## Findings

1. The last candidate custody check precedes destination creation. A new
   destination inside the checkout, including its Git directory, can modify
   the retained original. Reject resolved destinations inside the candidate
   or trusted tooling tree before writing. Keep replay output outside the
   input and reference directories. For exact repository preservation use
   a separate detached copy and disable optional Git index writes during
   status checks. Compare original bytes independently across the exercise.
2. The handoff digest authenticates supplied bytes only when an independent
   custodian establishes its origin. The run path and marker alone cannot
   prove the event was a final main push, that the log came from this
   attempt or that both required checks completed successfully. The marker
   even precedes the final absence test. Preserve authenticated attempt and
   event metadata, exact raw job logs, protection evidence and both check
   decisions for the same C. Reject local-rehearsal in any release gate.
   Test a timestamped raw log, duplicate markers, development substitution,
   wrong attempts and changed pins. Decorated CLI logs may have extra columns.
3. The initial replay takes an external historical foundation.zip. Its
   digest is checked but retention does not save the file. Preserve the
   pinned reference or establish separate, verified custody before relying
   on offline replay. Retain the image and trusted verifier environment too.
4. The underlying rebuild emits reproduction.json before the final comparison.
   Require successful exit and a separately retained comparison.json digest.
   Intermediate output can exist after a failed kit or trace comparison.
   Replay exercises common traces once after build equality. Preserve the
   independent isolated-record and operational checks as separate obligations.

## Positive boundaries

The initial retention path packs S and the C delta, checks provenance and
the three additions twice and never calls prepare. Both disconnected workers
receive the original candidate identity and therefore follow the existing
selection build path. The outer comparison checks the kit, manifest, all
three retained selection hashes and trace digest. Approval remains null.
These observations cover the inspected code only.
