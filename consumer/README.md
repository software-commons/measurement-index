# Offline inspection reader

This development kit reads Measurement Index 1.0.0-candidate.3. It carries
a synthetic downstream example. No scientific approval, authorized
calculation or release is supplied.

## Start here

Obtain the reader ZIP and foundation ZIP separately. Verify both complete
SHA-256 values against independent trusted pins before executing anything.
The kit contains executable Python source. Its internal manifest serves
as a file inventory and cannot authenticate the program that checks it.
Never execute a knowledge package. The example requires CPython 3.12 or
3.13, a writable temporary directory and no installed packages.

```sh
python -I -B -S reader.zip third.zip
```

The program copies the verified data into temporary files, checks the
scoped evidence bindings, looks up duration and inspects a synthetic
request spanning two owners. Expect 116 foundation records, seven
references, 218 claims, 2,359 uses, 19 operation addresses and 43 links.
The common lookup is unqualified. Removing semantic support prevents
interpretation. Removing computational support prevents execution.
Even with both inventories, admission stays withheld because no trusted
receipts accompany the data. No range is computed.

## Using the library

After verifying the reader, unpack it into a dedicated trusted directory
for Python imports. Keep data outside that directory. Start with
[product inspection](docs/product.md), then read the
[foundation rule](docs/reviewed-foundation.md) and the
[dependency plan](docs/dependency-operations.md). The [example](__main__.py)
shows the public calls and a compact result. Inspect the returned
inspection object for full per-record lookups and diagnostic details.

Use independently pinned inputs in dependency order. Supply your own
owner, namespaces, exact document digests and operations. Keep host
capabilities and reader identities under host control. The declarations
in example/host.json simulate one host for this test only. Never trust
a data publisher to provide these settings. The fixture plan maps exact
addresses to operations. The synthetic owner imports the duration
reference while retaining ownership of its range definition. Changing
the plan, data or method requires fresh review.

For independent work follow the [admission rules](docs/operation-admission.md).
Keep unknown meanings, unavailable computation, insufficient evidence,
incompatible observations and missing authorization separate. An owner
can inspect its own records offline without registering them upstream.
This kit conveys no authority to publish a Commons decision.

## Contents and boundaries

For this edition read measurement/profile.json in the foundation ZIP.
For each opaque key in records, read measurement/records/{key}.json
from the same ZIP. Select by the body's selector after validating
identities. The seven ref/ entries carry the exact definition text and
its digest. The specification entry supplies evidence by record path,
use restrictions in bindings, method text, schemas, edition guides,
verification digests and artifact metadata. Some evidence requires
separate authorized custody. Never substitute a historical definition,
or infer permission from a digest. Subject 21 is pending.

The manifest identifies the adapter and Engine source revisions and
hashes each payload file. The entry point and this guide are bound by
their own hashes. The indexed domain schemas are in schemas/domain.
Use the exact embedded rules for this edition. The kit's companion
guides preserve local links and point out-of-kit repository links to
the pinned revision. These historical examples, draft definitions,
governance files, evidence and tests are optional background. No
network access is needed for the exercise. Compare sources.psv for
original file digests and kit.json for distributed bytes. The Engine
source is unmodified. See its
[license](commons_engine/LICENSE) and [notice](commons_engine/NOTICE).
They cover the Engine. Distribution of Measurement material remains
subject to separate rights review.
