# Reading the seven shared references

Use `measurement.reference_reader.read(key, operation, raw, refresh=...,
resolve_support=..., understood=..., system=...)` in a trusted offline
host. It supports the shared foundation only. Other owners can supply
their own installed readers under the same [admission contract](operation-admission.md).
No application code is taken from a knowledge package.

* The key is the exact foundation record ID. For `calculate-reference`
  use canonical Commons Engine bytes for a [finite request](finite-references.md)
  or [elapsed request](elapsed.md). Only elapsed requests take system bytes.
  Bind the exact canonical clock system by digest in the request.
* For `compare-reference-design` use canonical bytes for the
  [pair assessment](reference-design.md). Supply independently understood
  axis meanings as strings. A valid comparison establishes only the specified
  design agreement under the recorded findings. It establishes no ranking,
  independent replication or treatment effect.
* The host authenticates the product, selected body and full closure,
  assessment, intended use, evidence availability and actual reader installation.
  Supply trusted local support bytes by (ID, revision), returning None
  for missing records. Pair assessments and calculation inputs bind these
  records by digest. Claims come from the unique specification dependency.
  Never turn request assertions into reviewed findings without verification.
* On each call refresh() returns one foundation Input and a dictionary
  of keyword arguments to admit, including use, installed, semantics,
  computations and the applicable decision, trust and replay inputs.
  Keep the host environment stable under a read lock or equivalent control
  through delivery. Refresh authority independently at each call. Withdraw
  trust if a prerequisite changes, including support, actual code, understood
  meanings or rights. Historical mode is restricted to replay.
* Retain start and, when present, end reports privately. No result is
  available if either gate withholds. Exceptions abort use. A returned
  result retains its original conditional, invalid, insufficient or
  unsupported semantics. Missing definition claims prevent a positive
  comparison. Never extract a point estimate from a censoring bound.

## Verification boundary

The revision-three inspection archive declares neither operation. Its
records remain inspection-only. The workflow compares private method
dispatch against all 14 pinned example results, removes claim and support
access separately and removes understood axes. Unit tests stipulate gate
reports to isolate result withholding. These checks grant no authority.
The selected product must separately declare and bind the capabilities
throughout its dependency closures, pass real receipt and decision tests
and undergo independent review before deployment.
