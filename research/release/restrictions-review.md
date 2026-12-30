# Follow-up on evidence restrictions

Principal's record of /root/scope_consequence on 2026-12-30 UTC after
the [independent assessment](scope-consequence-review.md). Static
acceptance for the pinned examples covers these exact SHA-256 inputs.

| File | SHA-256 |
| --- | --- |
| operational_checks.py | 3ebf8483d4eec053f4df998bf8950dafe068706246e87e8ab0279b68c45eb1c6 |
| tests/test_scoped_reuse.py | 9c0b4af1cd300733d83106fe3a9ac6cda2abe0451bb68b8a3572e826e8c64c4b |

The [disposition](restrictions.md) draft at
`456bded8f50a4a3118b1beda89192c23af8a448a823ecc0c3e908e1ffa56cfc2`
required one correction. I replaced “absent or invalid weights” with
“zero total mass or invalid weights”. In w03 a reading is missing
and the weight is known to be zero. The absent weight in w04 falls
outside the 41 local controls. The reviewer agreed with the remaining
scope and 74 expected claim gaps. The additional 57 support gaps
were outside the prior count. No independent run attestation follows.
