# Independent consumer kit inspection

## Result

Both supplied kits passed this bounded inspection. I used only the supplied ZIPs and a local CPython 3.13 interpreter. Neither repository nor network was consulted. The two initial and successor scripts use standard library readers to establish expected structure before launching the trusted application. They import no application modules. Run them from the directory containing the named copies using Python with `-I -B -S` and optimization disabled.

| Input or result | SHA-256 |
| --- | --- |
| reader.zip | `b1c6b0afbbce3fdaf4c76d543a4e9832ff3b5fd85593f723bcb6634bf6fc87ac` |
| reader-c.zip | `a5ef96efb6f4ffa499ee966a9423f184d91cb971df079143ffc4b7db5997fbd2` |
| third.zip | `815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b` |
| Each output | `ff86732309cde3e26569947db264434b1d2139bf5cdd6d57acdc687f53b50fd2` |

I checked archive inventories and attachment hashes, document identities, record body hashes, dependency targets, and the full expected JSON output. Starting from the separate downstream owner's single entry, I walked the dependency links without consulting the example plan. The combined catalog had 117 entries and 511 links, with 19 addresses and 43 links in the selected closure. The resulting operation map matched the plan exactly. I counted seven references, 218 claim bindings and 2,359 uses directly from 116 foundation bodies. Subject 21 remained pending. In each paired run, fresh processes started from an empty temporary working directory. The outputs matched byte for byte. The common lookup stayed unqualified and use stayed withheld. The missing-feature outcomes remained distinct.

## Successor review

The original guides linked to absent local registry definitions, evidence, governance and probe material. The successor explains how to find the scoped definitions and embedded specification in the actual data archive. Its local Markdown paths resolved. I verified the listed original source digests against the first kit, with changed source payloads confined to companion Markdown. The reviewed-record schema is in the foundation specification body. Use the embedded edition rules for interpretation. The companion guides reference historical material outside the kit. No external references were fetched.

This exercise relies on supplied trust pins. It does not establish upstream source authenticity, licensing, scientific validity, authorization, independent clean construction, platform portability or a sealed downstream challenge. The example exercises capability and refusal semantics. It does not execute a measurement kernel.

## Reproduction note from the maintainer

The [retained checker](kit_replay.py) adapts the reviewer’s successor script to take explicit paths and compare original source bytes against the two source trees. This removes the dependency on the first prototype. See the [current reproduction instructions](consumer-kit.md).
