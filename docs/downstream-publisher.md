# Publish a downstream definition for offline inspection

In a disposable rehearsal an independent publisher defined a local
allocation of three toy tokens per eligible event. The publisher owns
the identity, rule, evidence, operation, round boundary and exclusions.
The upstream reference defines only the meaning of an eligible count.
An existing operation on the reference can supply that meaning through
inspection. Nothing in the shared package computes or authorizes the
allocation.

The [complete publisher](../research/owner_rehearsal.py) uses the public
[product format](product.md), [dependency plans](dependency-operations.md)
and Commons Engine. The author had the two development archives, their
guides, schemas, examples and public APIs. See the
[author's observations](../research/owner-rehearsal-notes.md).
The following details supplement those frozen guides.

## Keep three digests distinct

Construct the specialized body and profile first. Set the common
body_sha256 fact to the digest of the canonical **body bytes**. Bind
each attachment by its own digest in the common document. With a
complete common document object and attachment mapping, use

```python
from commons_engine import digest, encode, package_bytes

files = {"measurement/profile.json": encode(profile),
         f"measurement/records/{key}.json": encode(body)}
document["attachments"] = {name: digest(raw) for name, raw in files.items()}
archive = package_bytes(document, files)
document_pin = digest(encode(document))
archive_pin = digest(archive)
```

The **document digest** identifies the exact knowledge edition in a
link or plan. The **archive digest** checks distribution bytes. Bind
both through trusted channels before consumption. The example computes
its own regression pins within a temporary directory. It makes no trust
decision about an external publisher.

## Open the products

Load verified dependencies before the product importing them. Each
Input takes a local Path, canonical document digest, owner, sorted
namespace tuple and optional approval object. A one-element tuple
requires the trailing comma. Supply exactly the declared namespaces.

```python
from measurement.product import Input
from measurement.dependency_operations import inspect

inputs = [Input(base_path, base_pin, base_owner, base_namespaces),
          Input(owner_path, owner_pin, owner, (namespace,))]
view = inspect(inputs, key, operation, plan=plan_bytes, expected=plan_pin,
               semantics=meaning_pins, computations=kernel_pins)
```

Derive required operations from the reviewed definition and its
prerequisites. Bind plan_bytes to a separately checked plan_pin. A
plan address joins the document digest and local record ID with a slash.
Pin each supported feature as the digest of its canonical reference
object including ID, revision and digest. Separate the semantics a
host understands from the computations it supports. A declaration
in a package cannot install a reader or confer permission.

## Read the report

Find a row in view["dependencies"] by its exact address. Do not assume
a position in the list. Retain the entire report including gaps.

| Report field | What to inspect |
|---|---|
| row["missing"] | Required schema or rule references the host does not understand |
| row["calls"][name]["declared"] | Whether this record declares the requested operation |
| row["calls"][name]["missing"] | Required operation meanings absent from host support |
| row["calls"][name]["unavailable"] | Computational features absent from host support |
| view["capability"] | Unsupported meaning takes precedence over missing computation. Both gaps survive. |
| view["admission"] | Inspection only, even with every feature present |

Check the specialized body, units, import roles, scope and evidence
independently. In this example, the owner must verify the body count
pin against the imported definition, the exact factor and the closed
round condition. Neither the generic reader nor a feature match proves
these properties. Reject stale revisions and reassess changed inputs.

For the [admission call](operation-admission.md) use the dependency
variant with the same plan. Inspect admission and outcome before
attempting any use. A refusal may include an absent reader list or
issues. For example a no-receipt issue identifies a document and
no-trusted-decision reports a missing host decision. Do not infer
approval from an absent or empty issues field. A permitted operation
also requires a successful final check before releasing the result.

## Reproduce the exercise

Use the [pinned application and data](../research/extended-kit.md)
and a byte-preserving shell. No active claims or real observations
are needed. Keep external artifacts immutable.

```sh
python -I -B -S research/owner_rehearsal.py ../extended.zip ../third.zip > ../owner.json
python -I -B -S research/owner_probes.py ../extended.zip ../third.zip > ../owner-probes.json
```

The first program constructs the owner archive, checks the two input
pins again after use and discards the temporary archive. The integrator's
[second program](../research/owner_probes.py) independently rebuilds
the plan by expanding the set of prerequisites until stable. It reuses
the same publisher. Both obtain 20 upstream inspections and one owner
operation. Removing the direct prerequisite invalidates the plan.
Requesting the owner's operation on the reference produces unsupported
interpretation. Removing both kinds of support preserves both gaps.

Three counterfactual packages change the imported definition digest,
factor or scope. They deliberately reuse the record revision while
changing the document digest. Each passes structural inspection and
feature matching. The local review rejects each. These are disposable
test inputs, never valid successors. Even the unchanged example lacks
receipts for both products and a trusted decision. No allocation ran.

| Output | Required SHA-256 |
|---|---|
| owner.json | `ee9a5193c7d236ab52a97764a3da60728a6be21e1e4d4e2392549d248773526c` |
| owner-probes.json | `2a40271d47c368067925e930b077e7db6424ec5a5f2c4eef0944b92b1fd35f71` |

These checks cover a pre-freeze example with simulated support.
They cannot qualify a scientific method or replace the independent
challenges against a sealed edition.

## Adopting a different edition

The [upgrade exercise](../research/release/owner-upgrade.md) moves the
same publisher to the combined rehearsal edition. Even when the imported
definition bytes are identical, check the new document, entry revision,
reading rule and dependency plan. Issue a revised owner record when
changing its required link. An old plan bound to the previous document
cannot authorize a new one.

## Defining local units and a formula

The [independent loom publisher](../research/release/external_consumer.py)
shows a complete two-record manifest. Its [author's report](../research/release/external_consumer.md)
records an interoperability issue with the packaged quantity guide.
For [reviewed quantity use](quantity-access.md), use these exact strings.

| Field | Required value |
| --- | --- |
| Operation on both entries | `derive` |
| Record kind for the unit system | `units` |
| Record kind for the method | `formula` |
| Single required edge from the formula | `role="basis"`, `kind="units"`, `dependency=True` in Python |

Match the target namespace, ID, revision and package. Bind the method's
`system` field to the canonical unit body digest. Inspect the ordered
`dependencies` array. Expect the units first and the formula second.
Each row names an owner and ID. Its `record` contains the entry, body
and lookup. Verify all three against the publisher mandate before use.
The schema filename `unit-system.schema.json` does not supply the record
kind. Using `unit-system` consistently on the entry and its link passes
structural inspection but the reviewed adapter cannot interpret it.

From the repository root, with the [combined rehearsal](../research/release/combined-selection.md)
in a sibling directory, run

```sh
python -I -B -S research/release/external_consumer.py ../combined-four/library.zip ../combined-four/foundation.zip
```

The owner defines a repeat as seven picks for this example. Five repeats
less nine picks leave 26 picks, or 26/7 repeats. The direct arithmetic
uses invented inputs. The reviewed operation withholds the result.
The example uses the shared specification without importing a shared
record. The allocation example above exercises a shared record dependency.
