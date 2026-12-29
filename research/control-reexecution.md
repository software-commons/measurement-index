# Measurement Index control replay

I ran one serial execution from clean Measurement Index aedd48afebb54520401f9c501927f84f1857f50f with `../mi-env/Scripts/python.exe -B ../control-reexecution.py`. A preflight stopped before loading the controls when HEAD moved from 6d786505 to the merge commit. Both commits had identical trees. The script checked the following clean dependencies and compared all seven installed Commons Engine 1.1.1 Python modules against the checkout byte for byte.

- Engine a86b40ced8a6c064b47033a14bcfcbd16f16a35f
- SCES ab26f278422772f2d9e5d4dd016407d14372a710
- Organization policy efaa64cf272f219f03ea78433f0db3d05182d8a3

I regenerated the briefs and eligibility assessment, assembled all five packets, reconciled them and ran the separate conflict supplement. I independently encoded sorted compact UTF-8 JSON with a final LF. The briefs, all five packets and the register matched their saved files byte for byte. The register and supplement matched the digests in research/operation-reconciliation.md. I compared the supplement by fingerprint and length only.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Briefs | 4421350 | 44705542323e2ec10f920c038943bb1d23b7b3affe7c0f54829b1f6ed6fa487c |
| Common | 528614 | db56fa4f5bff1fbc64a7d12c96b33a65a7f70bcc9a0309664e0de1e0dec47059 |
| Sample | 632330 | 125c3546f6b947f4aa3f1eae08ece053a6b3ba9fd251286a7e8d35f3bc5f9184 |
| Scalar | 749800 | 95fa0ca0390a5ed76c8d18037965bfab85d89af6d68983f3bebe95951bfdc187 |
| Series | 2062390 | 92b4a78e5a08e381bb3c96c1fe6980c69f6aec61333944debd1e1dd1e6ddb52b |
| Coordinate | 1506447 | 9bef31bdb19a2be42464a24c9ba013d56f61c1e05a2bbd9630f64b8d6de3ed5f |
| Register | 350749 | 9b48bd04cc811d3571a98379acf17ba4447aad8a6e25e164b99e53be31107139 |
| Supplement | 28001 | b2042e85e67a25cdc3b8fead23c50ae42eaf0b79ebd028bd10b5f47c6d4b3a23 |

I independently grouped control IDs by family and operation, checked every receipt hash and match flag, and compared operation and branch pairs with the Cartesian product of subjects and six regular branches.

| Family | Operations | Regular pairs | Controls |
| --- | ---: | ---: | ---: |
| Common | 7 | 42 | 49 |
| Sample | 8 | 48 | 80 |
| Scalar | 15 | 90 | 136 |
| Series | 28 | 168 | 224 |
| Coordinate | 12 | 72 | 84 |
| Total | 70 | 420 | 573 |

The run returned empty failed and ungraded lists. It covered 147 supported, 80 missing, 76 malformed, 73 counterexample, 70 unsupported, 70 unauthorized and 57 direct conflict cases. Direct conflicts covered 56 operations, with two for op/if. The supplement covered precisely the remaining 14. All returned insufficient, including seven reused sample probes, six reason-only coordinate cases and one count case. Deliberately dropping pending membership and asserting closure yielded a conditional three. These probes do not expand the 573-case denominator.

Of 573 controls, 543 carried independent answers. All 30 developer cases agreed only on error class. Fifteen returned /result instead of the predicted /result/args and fifteen returned /result/args/0/literal instead of /result/args/0/type. Exact diagnostic agreement remains unresolved. The 217 null boundaries require profile interpretation. Another 51 specify historical scope and 44 specify inspection only. Coverage alone cannot demonstrate active authorization. The proposal register reports zero selections and zero approvals. This replay used the existing implementations and expectations and made no scientific or release decision.
