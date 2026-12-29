# Mapping controls development review

2026-12-29T10:31:18Z. Compared c0ef28b704838dea6b9194b6dca9b163a3482370 and successor 5721461a0f3f724265675d17d25fe19db5064bfb against 3bb4341d845bff8eab2208cfc9037c02ce90d4e9. The successor relocates only the identity regression. Its test passed in isolation and tests/test_scales.py matches the base.

I inspected AGENTS, governance, the local pinned SCES and interpretation review requirements, scales, judgment, operation admission and both mapping oracle files before examining code. The local policy checkouts matched ab26f278422772f2d9e5d4dd016407d14372a710 and efaa64cf272f219f03ea78433f0db3d05182d8a3. The answer sheet SHA-256 matched 555585cb5256a874ebb22d3de7ee70463bf00b75259f8d6c2fb94db719181cfc. External oracle copies differ only in line endings.

## Independent calculation

L1 and L2 select distinct exact keys Red and red, returning low and high. L3 lacks RED. L4 has the L1 digest but no record, so only the host reports absence. A spy confirmed zero lookup calls. L5 repeats Red. L6 uses an unknown edition. L7 retains L1's historical decision while substituting L2's key. The changed request invalidates scope. L8 loses high even though Red still maps to low. L3, L5 and L8 raise DataError, L6 UnsupportedOperation.

O1 and O2 yield target indices 0,1,2, and O3 yields 2,1,0 despite complete coverage. O5 omits 1 and raises DataError. O6 raises UnsupportedOperation. O7 changes the entire map from B to C and loses admission. In L7 and O7 spies observed exactly one evaluation, on original bytes. Original start and end admit historical use, and changed start and finish withhold for different scope at the same instant.

O4 and O8 both pass B, with right category a. O4 retains the second rater's unobserved gap and O8 retains both votes and conflict. Neither resolves the left category or yields a relation. Making the left unanimous at 9 gives lower, then changing the warrant with support held fixed gives unverified link. Independently computing the directional binding gave 7364736f6598d8a5875d0446451d40ebf533bb4eda8ccc9b21b6694fb4e28afa in both.

I reconstructed all 16 requests from literals, including synthetic reference hashes, and checked canonical byte equality against each generated input. The resulting mapping-requests.psv hashes digest(encode(request)) per ID. File SHA-256 c2dee949981936b0921fc7411f0aeb83d378b0a26369da485b8d326f97258847. Seventh cases repeat the original pins and use second-case replacements.

All 16 generated cases agreed. Static report inspection shows two groups of eight including one conflict each, 12 newly sampled branches, host-only L4 and mapped-judgment O4/O8. The source list includes the controls, oracle pair, reader files and local schema dependencies.

## Matcher limits

All 16 rejected an extra result field. O1 accepted O2's request and result and vice versa. L5 accepted a changed label. Bind requests independently. Both seventh cases accepted a synthetic decision changed to denied when all four stage decision digests were updated consistently. Check the expected approved grant independently of the trace. No such errors appeared in the actual generated cases. Recheck changes after these commits separately.

Only small offline development probes and static review. No full campaign, holdout, publication, certification or authority assessment.

## Retest at 2026-12-29T10:33:27Z

Commit 9ebc00f445f125f82dcfb766cb0330f345bc4ac5 resolves both reproduced matcher defects. The checked-in request sheet equals my independently derived file byte for byte. All 16 canonical request digests and both replacement digests match. All 16 mapping controls passed. The matcher rejected both directions of O1/O2 substitution, the changed L5 label, and L3/O3 as seventh-case replacements.

For union, intersection, difference, partition, sequence, interval, delta, in-range, guard, pareto, lookup and ordinal-map, I executed the original seventh case and checked its native matcher. All 12 passed. I changed each approved decision to denied and recomputed its digest in start, end, after and crossed. All 12 modified results were rejected. This targeted retest used the same offline development constraints and does not extend to a full campaign or qualification.
