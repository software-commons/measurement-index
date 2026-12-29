# Rebuild the inspection reader

The [full control replay](reader-replay.md) checks the packaged modules
against the scoped evidence inventory and all seven reference methods.

Use this revision of the build and replay tools. Follow the
[projection build](scoped-package.md) for third.zip. Keep an unmodified
Commons Engine checkout at commit
`a86b40ced8a6c064b47033a14bcfcbd16f16a35f` in ../engine and install
that version for the builder. Supply a new output path.

```sh
python -B -m research.consumer_kit ../third.zip ../engine ../reader.zip
python -I -B -S research/kit_replay.py ../reader.zip ../third.zip ../engine
```

The builder uses the [source inventory](kit-sources.psv) for 161 inputs.
Measurement source bytes are from
`72e2eff4ba79b72d9a8470db53a3bb32eb440fbd`. The executable entry point,
guide and packaging tooling are separate from that source revision.
The reader ZIP carries plain Python source and uncompressed files in
sorted order with fixed attributes. The [consumer guide](../consumer/README.md)
explains use without source trees or installed dependencies. Trust the
application independently before execution. Distribution rights and
release authorization remain open.

| Subject | SHA-256 |
| --- | --- |
| Reader ZIP | `a5ef96efb6f4ffa499ee966a9423f184d91cb971df079143ffc4b7db5997fbd2` |
| Foundation ZIP | `815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b` |
| Inspection output | `ff86732309cde3e26569947db264434b1d2139bf5cdd6d57acdc687f53b50fd2` |

The [independent review](kit-review.md) reconstructed the operation map
without consulting the supplied plan. The replay checker verifies both
external ZIP pins before starting the application twice in an empty
working directory. It checks the output against the reconstructed
expectation and checks source identities and local links. CI separately
builds the application twice and compares its bytes and outputs.
These checks cover the synthetic inspection example. They leave
independent clean builds of a sealed edition, scientific admission and
the downstream challenges outstanding.
