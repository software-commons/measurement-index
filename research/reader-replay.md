# Replay the operation controls with the inspection reader

Build the [obligation report](obligation-review.md) and
[reader](consumer-kit.md) first. From the same trusted source checkout
run the following in a byte-preserving shell.

```sh
python -I -B -S research/reader_replay.py ../reader.zip ../third.zip ../rows.json > ../controls.json
```

Require exit zero and output SHA-256
`23b4cb921a93d9668688c7ef763c1aeffd5496d527c8ae8e348c06c4461630bb`.
CI compares two builds of each input before this replay. The harness
checks all three pins before import, loads the verified reader from a
fresh temporary ZIP and checks the origin of every loaded Measurement
and Commons Engine module. The data ZIP is never on the import path.

The trusted laboratory supplies the original case builders, synthetic
grants, host procedures, expected answers and grading. This includes
the protocol for deciding whether the duration endpoints are aligned.
The kit supplies the actual public modules used by those procedures.
Running the harness requires the checkout. The separate
[inspection example](../consumer/README.md) works without it. Neither
exercise qualifies a live observation or evaluates a downstream campaign.

## What matched

* All 573 [registered controls](operation-reconciliation.md) matched by
  ID, operation, branch and complete receipt digest. Every scoped role
  review agreed with the candidate body. Direct conflicts are recorded
  on operations. The separate conflict supplements remain separate.
* All 38 reference requests and complete responses matched their recorded
  digests. For each of seven definitions the harness checked that every
  field other than revision and evidence remained unchanged. It matched
  each of the 37 claim identities and verified the corresponding use,
  including 20 narrower scopes, against both definition digests. This
  licenses no transfer of old evidence outside those conditions.
* The [two-location convention](../docs/scalar-diagnostics.md) passed
  the [180-case suite](diagnostic-review.md). For the 30 disagreements,
  reported names the node or payload rejected by this reader and inspect
  names the field to examine. Historical agreement remains class-only.
  Never infer a repair or a runtime trace from a static refusal.
* For duration d6, explicitly false alignment violates the common timeline
  requirement. Retain the historical prediction of insufficient evidence
  alongside the invalid result. Changing only the flag to unknown withholds
  the subtraction as insufficient. Changing it to true yields a conditional
  three milliseconds on the supplied synthetic coordinates. Neither flag
  establishes actual clock quality.

## Limited findings

The 41 controls without retained roles are tests of declared local behavior.
The harness rejects any claim use attributed to them. Twenty-five check
malformed inputs. Eight address counterexamples such as an undefined
statistic or a duplicate opportunity. Two preserve missing readings. Six
return conditional numbers. See the [independent arithmetic and scope
assessment](finite-examples.md) for the six numerical results, two
missing cases and the duplicate challenge. The other cases retain the
specific restrictions recorded with their control receipts.

The reader returned the checked values, ranks, contributors, gap locations
and duplicate refusal. For the two sums, additivity and a complete,
nonduplicating frame must be established externally. For singletons and
endpoints, use the profile's finite conventions only. For the missing
cases, refusal follows the complete-input rule even when every numerical
completion gives the same statistic. A supported example with no retained
role supplies no scientific evidence for the operation. Preserve the
independent sample review's scope and the original narrower decisions.

The local findings do not settle source eligibility, operational authority,
withdrawal behavior, the undisclosed challenge or release approval. Repeat
against the exact candidate and authorized reader before any transfer.
