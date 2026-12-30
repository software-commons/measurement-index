# Measurement Index offline rehearsal review

Independent local file comparison found no discrepancies in the inventories, bytes or bindings checked below. This covers one retained selection and two saved output sets. It gives no release authorization.

## SHA-256 anchors

Both supplied digests matched fresh calculations.

- mi-detached-154a/retained.json `6fd8fdf22416f08442b56761507526ff5995fb821119b5b3c1513140224b0684`
- mi-rebuilt-154a/reproduction.json `768204e73421a94150cd5ffdf395ed653d2033077172e5708093ab2be888f204`

The reproduction record embeds the same retained identity and points to the retained digest. I recomputed the complete inventories of 10 inputs and six selection files. The local offline_candidate.py digest matches the driver field and offline_worker.py matches the retained worker byte for byte.

The source is `023d239b172d4e75501a1078b4f13e6278dc2f76` and the detached candidate is `bc2ff1953ca9009f0e4de8c8f156329b9780303c`. The qualification report digest is `27e5e582682a34e29966a822303397fb2ea2d19f3346761665472302f7f95444`. Its selection digest matches publication.json. Publication and claims files each have 219 entries. The report records structure-and-recorded-review-qualified for measurement-index-v1. Its scope covers measurement principles, specification, bounded reference methods and recorded structure.

## Saved outputs

I used isolated Python with the standard library only. Both first and second under mi-rebuilt-154a contain exactly nine regular files totaling 8,936,954 bytes each. Each pair has distinct file identities and identical bytes. Both sets match the reproduction inventory.

| File | SHA-256 in both sets |
| --- | --- |
| build.log | `5af6d8deb36af2f05a546fe66a12c33f441621fcee1c2420c0fdae031ebc71e7` |
| candidate.json | `2f829104be81b09395637186c013399f30f765e9c9fab6d989373365974861de` |
| cases.json | `123c3321aa07046a7e93518eeed816aa036de9141264217609e7b5cbba6cc186` |
| check.log | `d302cec22716aa80f93660451ec8dcf78fc0dfa93100d812354586503b9d2af7` |
| consumer.zip | `f19df5862cd237e07da6ecc04fe5e4dac2852aaa0a447ce9e7cb00aa6cff2bb1` |
| environment.json | `98f4fa51cab1a1573652913b4ced9b96b60f73d2a313f5b49026cdeb7bd97db4` |
| foundation.zip | `08da8dfe8e36d76b2a893ae991687335847528e2582ae01dd806a8f774e9aac4` |
| library.zip | `2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772` |
| routing.json | `c6ae7130e991aa9ff94cecec1d94607ceecdc9bbe7650f1cfad9ccb00372b892` |

All three ZIP files per set passed CRC checks and contained unique names. Each consumer archive has 251 members. Its inventory accounts for the other 250 by name and digest. Embedded candidate manifest and four products match the physical files. The three embedded selection files match the retained bytes and manifest digests. The foundation knowledge.json digest matches the inventory, manifest and routing document identity. Routing binds the foundation, library and retained report. Both environment records agree on candidate, report, kit and manifest. The reproduction checks text matches both check logs. The consumer stage is candidate and the checked approval fields are null.

## Limits

Static review of disconnected.py, offline_candidate.py, offline_worker.py and first_edition.py shows a single preparation followed by two intended Docker invocations with network disabled and image pulls disabled. The rebuild uses a retained candidate pack and replaces the preparation configuration with one containing the candidate and report. These files do not establish independent reselection or prove that separate isolated workers actually ran.

I did not run supplied code, Docker, validators, examples or downstream operations. I did not reconstruct Git trees from packs, authenticate the image or runtime, assess scientific claims or independently establish the reported qualification. The saved logs are evidence of recorded results only. No operational use or redistribution permission follows from this review.
