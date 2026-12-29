# Offline reference examples

This application extends the [inspection reader](inspection.md) with
[design agreement](docs/reference-design.md), [duration](docs/elapsed.md)
and [six finite methods](docs/finite-references.md). It targets the same
third inspection archive. Obtain and verify the two ZIP digests through
an independent trusted channel before executing the reader. Only the
reader contains executable code. Use CPython 3.12 or 3.13.

```sh
python -I -B -S extended.zip third.zip
```

Read inspection for the original admission refusal. The examples field
contains a separate synthetic calculation and a strict design check for
each reference. All seven pairs have invented affirmative findings.
A conditional agreement between designs cannot authorize a calculation.
The synthetic results have no publication or experimental authority.

The [example program](__main__.py) takes its fixtures from
[the application](example/references.json). It fabricates test records
for finite input labels and derives test pins locally. Never use those
resolvers, positive findings, labels or locally computed digests as
authority for real requests. A consuming host needs independent evidence
and trusted pins under each linked method contract. It retains its own
definitions and observations. This example accepts no external formulas
or executable extensions.

In the original guide, the older program is now [inspection.py](inspection.py).
The original sources.psv covers the base library. The extension inventory
lists the extra source inputs. See kit.json for the packaged byte digests.
