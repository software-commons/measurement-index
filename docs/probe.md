# Offline comparison probe

Use Python 3.12 or 3.13 and [the pinned Commons Engine source](https://github.com/software-commons/commons-engine/tree/a86b40ced8a6c064b47033a14bcfcbd16f16a35f) on PYTHONPATH. Run `python -B -m unittest discover -s tests -v` at the repository root. All packages are built in temporary directories. The tests require no connection.

The [fixture builder](../tests/test_fixture.py) writes two independent knowledge packages. A duration reference supplies an integral tick rate. Another owner specifies a statistic, estimator, population, load, boundary and protocol as local labels. It imports the unit by exact identity, edition and digest. Repeat with a different owner without editing the base package or adapter.

The [probe](../measurement/fixture.py) uses the common reader to verify the files, fetch the exact records and traverse the import. The host separately pins a [rule](context.md) requiring six fields even when both sides omit one. An explicit unknown remains a gap. An independently decisive mismatch can exclude the comparison while retaining other gaps. Only a complete match permits conversion. For the fixture, 125 ticks at 1000 ticks per second yield 1/8 second. Inspect the returned traces to distinguish the two owners. The input is already summarized. The probe never estimates a percentile or tests a hypothesis.

These packages use provisional evidence and test identities. The rule assumes a common vocabulary and trusted fixture inputs. It does not establish scientific equivalence across owners. All outcomes are synthetic-only. Never use this path for admission, scientific qualification or release. The final independent exercises require fresh downstream packages against a frozen release.
