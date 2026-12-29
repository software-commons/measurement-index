# Independent observation of the integrated preselection pair

**Passed for this observation only.** I ran the [standalone standard-library checker](equivalence-observation.py) against `paired-3efb23b` with no project imports, first on cold evidence alone and then against the completed pair. Repeat from this directory with `python -B equivalence-observation.py`. The operator separately reported exit 0 at 16:53:37 UTC on 2026-12-29. The checker also exited 0. No build ran during this review.

The recorded head is `3efb23b72535e749b7c943a9307903136ab147fe`, base `c167f41ed328cf33d6c3343db29cd1a3e18cf30b`, policy bundle `14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce` and validator `d9cc54c045722a9449f9dcdecfa0c1a73f15e7cf14a27e8b79b56cce6157822f`. Separately I matched the logged hashes of shadow, shadow_graph, integrated_shadow, scoped_review, history_batch and scoped_package to the six Git blobs at that head.

## Evidence chain

The completion record hashes the two canonical phase summaries and carries null authorization. Its raw SHA-256 is `2791bf29c560e5335da6c4a53ce2b322be41e3704e4e6fdfcaf27e8d69c90c27`. Both summaries matched the raw registry logs, canonical result digests, context, input inventory, lane summaries, timings and output digests.

| SHA-256 | Cold | Warm |
| --- | --- | --- |
| Summary | `ce4350c3a2d210b10c7ad4fc8a7e7a31833bc52ce69df75c8f645d4523453f5b` | `6ef07d385ab103786a0ae09e4dcb755918fa2ce37543123bd366569605d97440` |
| Registry log | `bb334ec03a4470b34c407f97a50cecfc0f8da7a9d2a45bf11081f13e480554c5` | `dbbd3391e96ba2d9cfeb5437b170bd31ed649883bda5b7cd000bd633f9eede26` |
| Registry result | `4c8aa182de79291821b90052986352aad236d963092a243bf44040d34fccc711` | `8e9a10488e7e998c79a7648d0bef465566066d0bd224488e4fc67bc241fc3fec` |

Both paths agreed exactly within each phase. The only change to the registry result between phases was the assessment instant, from 16:47:11.869355 to 16:50:32.973560 UTC. The semantic digest was `03a2257cd0cb9bc2919921858f1bac57e28573b7c0633cc2de671fabe1c281da`. Both had 584 coverage entries and 230 eligible claims. Manifest `d97fb6db30c5276427581d8b72fa69fa4901bde9f42ee908d084913bb37797a8`, graph, runtime and context remained identical.

## Controls and products

- Each lane recorded exactly 1,336 calls at registry construction and another 1,336 at eligibility. I reconstructed expected stage, ordinal, kind, path, digest and action from inventory. Both full paths and the cold trial checked everything. The warm trial recorded all 2,672 reuses with the exact 1,336-path witness map.
- Both history batches covered 1,440 distinct logged paths matching inventory. No fallback or build error was recorded. Both full paths and the cold trial rebuilt 37 subjects in order. The warm prior graph matched the cold graph. All 37 warm certificates matched recursive recomputation, with no invalidations or rebuilds. The checker validated graph projections, assignment membership, snapshot bodies, decision basis digests, file, record and artifact references.
- All 44 product files matched the 11 independently transcribed output pins and were byte-identical by product across all lanes. All three ZIP types matched their declared attachment inventories and hashes. The candidate archive digest was `815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b`. The output map digest was `11ec5c4c41d0bb920cb64c8f176151e72df2b7b45aca2474f469c6c5e9f86ee2` using compact sorted UTF-8 JSON with a final LF.

This verifies retained evidence for one unchanged successful pair. It cannot authenticate the producer, independently establish historical base authority, detect shared omissions in the reference and trial dependencies, demonstrate rejection or recovery, or qualify publication behavior. It establishes no net time savings. Keep the authoritative full checks and separate release gates. No decision reuse or release approval follows.
