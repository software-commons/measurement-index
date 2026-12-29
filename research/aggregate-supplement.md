# Independent review of the regenerated join

All five assessment hashes match the source pins and aggregate. The series review file hashes and canonical packet link also match. The regenerated series assessment SHA-256 is `cef096057825a965737a0754c16d9191407d5560945db30766522079b5cbf8ca`. The aggregate SHA-256 is `f0ecfafd2418688ea11c913e16c542121feb5e641f5e5f5b5e2b105c2518ab25`. Removing only omitted_roles and restoring the prior series pin in memory reproduces the original aggregate digest. All assessment row hashes still match.

I compared each proposed role list with its reviewed list, preserving group and order. The independently reconstructed omissions match every original group and limit in omitted_roles. There are 32 omissions across 25 controls, including 12 sample, 9 coordinate, 7 series and 4 common omissions. The 23 narrowed controls plus the accepted supported filter and rule counterexample account for all 25. The four common omissions carry synthetic-only. No omitted label collides within a control.

The revised share checks link both operand partitions to the closed four-identity roster and verify the operation. Both completions independently produce the empty intersection for I2 and {a,b,c} for U2, with shares 0 and 3/4. R1 now checks the two addition expressions and amount output. The canonical input 3 yields 6 then 12. This establishes the local arithmetic only.

No critical issue found in these changes. Selection and approval remain outside this review.
