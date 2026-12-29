# Offline reference reader rehearsal

Build the [historical reader](consumer-kit.md), third inspection ZIP
and [ledger rows](obligation-review.md) as before. In a trusted checkout
use a new output path and a byte-preserving shell.

```sh
python -B -m research.extended_kit ../reader.zip ../third.zip ../extended.zip
```

The [builder](extended_kit.py) requires the original application pin
and exact third archive bytes. Its [additional inputs](extended-sources.psv)
cover the three adapters, their guides and the example application.
The adapters and method guides come from
`9bb3ebe4c6a50abe8b3d4cf704ee6e7e0f4434f3`. The wrapper, inventory and
[application guide](../consumer/extended.md) accompany this build.
The former entry point is now inspection.py and its guide points to that
name. The base library and historical fixtures remain byte-identical.

| File | Required SHA-256 |
|---|---|
| extended.zip | `4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec` |
| third.zip | `815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b` |
| examples.json | `439c362db1f823bbb1282e1edd4e37c86d68eb6d5fb59da9139a15fbf660303f` |
| extended-report.json | `f27f756155bbb14b70a368e787ba6a50910f8d3e9100d103005e96c530aa87c7` |

Verify both application and data digests against trusted pins before
execution. Only the first command below is needed by an offline consumer.
The second uses the trusted source checkout for laboratory checks.

```sh
python -I -B -S ../extended.zip ../third.zip > ../examples.json
python -I -B -S research/extended_replay.py ../extended.zip ../reader.zip ../third.zip ../rows.json > ../extended-report.json
```

The [replay](extended_replay.py) compares original members, verifies
the historical inspection result, rejects substituted data and checks
the origin of loaded Measurement and Engine modules. It compares the
seven worked calculations and strict agreement results against existing
case reports. Across all design cases require seven valid comparisons,
72 invalid, 123 insufficient, 65 unsupported and seven rejected requests.
Also require exact duration and finite reports including their
limitations and prior disagreements. CI compares independent build
passes within one job. The [separate review](extended-review.md)
covers the application and its example outputs.

Synthetic answers demonstrate conditional behavior only. They supply
no operational grants, distribution rights, external evidence renewal,
independent release builds, qualification of a sealed edition or
post-freeze challenges.
