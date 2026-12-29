# Elapsed duration from two clock readings

[Conditional reader](../measurement/elapsed.py) · [Independent examples](../research/elapsed-oracle.md)

This adapter implements the elapsed duration question in revision 3 of
the [scoped collection](../research/scoped-package.md). It uses exact
[typed quantity methods](quantity-methods.md). The reference remains
inspection-only. Running the adapter on a synthetic record does not
activate any product, change a grant or validate an instrument.

## Example

A synthetic opening reading of 13 on X and closing reading of 32 on Y
use two independently established bridges into T. X maps by (x − 3)/2
and Y by y/4 + 2. The levels in T are 5 and 10. Their difference is 5
in T difference units. Subtracting raw readings would give 19. Even
ordering the endpoints before conversion can fail. The pair 213 X and
106 T becomes 105 T and 106 T, a forward interval.

Use the [reading rule](reviewed-foundation.md) to verify the package
and extract the definition bytes from ref/duration. Check the definition
digest against the intended operation. This adapter accepts canonical
definition identity
`8420454265867be01210dc3a8bbb6fc43e9c0428cce1aea7970348d3cfd0f554`.
The host supplies the expected request digest independently of the
request and resolves the evidence offline.

```python
from measurement.elapsed import elapsed

report = elapsed(definition_bytes, request_bytes, trusted_request_sha256,
                 unit_system_bytes, resolve_claim=claims, resolve_support=records)
```

Each resolver takes an ID and integer revision and returns exact bytes
or None when unavailable. Claims refer to the definition's own evidence
namespace. Support IDs must be qualified in the host's identity system.
Reject ambiguous imports before calling. All digests are SHA-256.
The request, definition and [unit graph](units.md) use canonical Commons
Engine JSON identity. Support records and SCES claims use raw bytes.

## Request

The [synthetic requests](../research/elapsed_challenges.py) show all
required fields. No additional keys are accepted.

| Field | Contract |
|---|---|
| profile | `measurement/elapsed-reference/1` |
| definition, system | Definition and unit graph digests |
| time | Exactly axis, kind and basis for the independently resolved time coordinate |
| target | Unit key for both converted levels and their difference |
| start, stop | Each has unit and value. Use a reduced rational or an explicit [gap](expressions.md). |
| endpoint | end for a closing event, right-censor for the last established observation through which the event remained pending |
| support | Exactly observation, protocol, clock and assessment. Each carries id, revision and sha256. |
| checks | Exactly pairing, alignment and clock-policy. For right-censor also require continued-risk. |

Each check is verified, violation, unresolved or unsupported. The host
must establish the following before binding the request.

- **Pairing** identifies a single subject, the event boundary rules,
  the actual pair and the treatment of overhead. A wrong event pair
  can give the correct number by coincidence.
- **Alignment** establishes a common timeline, relative origins and
  applicable scale for both readings, including any bridge or reset.
  A shared unit name does not establish a shared origin.
- **Clock policy** covers monotonicity, effective resolution, applicable
  calibration and suspension behavior. Verify that the resolved time
  dimension, quantity kind, basis and transformations have their stated
  physical meaning. The adapter checks the supplied coordinate has
  exactly one declared time axis to power one and that both source
  units are compatible with the target.
- **Continued risk** establishes observation and absence of completion
  through the stated cutoff. A missing closing event, stopped recorder
  or infrastructure failure alone supplies no lower bound.

The assessment must apply to the exact pair, protocol, observation,
clock records, conversion graph and stated findings. The host checks
that correspondence, as well as rights, eligibility, applicability,
approval and withdrawal. The adapter checks byte identity. Opaque
records with matching digests cannot establish scientific truth.

## Interpretation

The returned plan is a declarative subtraction of two instants. Its
method digest binds the typed program and graph digest. Each level
converts to the chosen coordinate before subtraction. The resulting
span is a difference. No translation applies to that difference.
The timing-origin binding concerns the same events with established
coordinate changes. Shared offsets cancel. Different clocks require
separately established bridges. Do not transfer arithmetic examples
about aligned differences to unaligned level readings.

Malformed requests, inconsistent units and changed digests are rejected.
Unsupported profiles and reader limits raise UnsupportedOperation.
After validation the reader applies these rules in order.

1. Unsupported required judgments produce unsupported-interpretation.
2. Missing records produce insufficient, even with a submitted violation.
3. A supported finding of violation gives invalid. Unsettled checks
   without a known violation give insufficient.
4. Unavailable endpoints or conversion paths give insufficient. Inspect
   the calculation's gaps and conversion details.
5. A negative signed difference gives invalid, including for censoring.
6. A verified censor gives insufficient with lower_bound only.
7. Otherwise conditional with value gives the recorded span.

Read only the top-level value or lower_bound as the method output.
A nested signed calculation can explain reversed chronology or supply
a bound without establishing an exact span. Recorded zero permits
positive physical duration. See [grid support](../measurement/grid.py)
for a distinct question under an explicit rounding model. A span
does not determine work effort, nonoverlap, uncertainty separation,
or scientific comparability.

## Verification

See the [investigation decision](../research/elapsed-decision.md) for
the exact operation and reference scopes, review and restrictions.

Use the [third inspection ZIP and rows](../research/obligation-review.md)
with Commons Engine 1.1.1 installed. The source adapter postdates the
historical reader kit. From the repository root run

```sh
python -B -m research.elapsed_checks ../third.zip ../rows.json > ../elapsed.json
python -I -B research/elapsed-verify.py ../third.zip ../rows.json
```

Use byte-preserving redirection. The result digest for six prior inputs
and 16 independent cases is
`3d8b7750c72dfcccae6c1791bcb95c378ec5f7ba4cf6fd4ce709c9884213b876`.
Case d6 retains its historical prediction of insufficient. Confirmed
misalignment violates the method, so the observed invalid outcome stands.
An unresolved alignment yields insufficient, as in N.

The [second review](../research/elapsed-verify.py) reconstructed levels
from the independent table with rational arithmetic. Its 19 additional
probes gave
`d9060d84e1ec16ec6ffaefe1fa1fa245611b1c5275cd74b4d2f23abbc9ffb823`.
The checks address the implementation under supplied assumptions. The
support records are synthetic. No protected execution, instrument
qualification, physical experiment or publication approval follows.
