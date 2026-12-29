# Measurement research

Start with [MI-1](charter.md), the [scope boundary](boundary.md) and [independent discovery](reconciliation.md). The ledger defines the initial obligations. A vocabulary definition can inform multiple decisions. It cannot independently qualify one of them.

Run `python -B -m research.coverage` after the official registry validation to attach [claim links](claim-links.psv) to the ledger. Each link records a proposed use, the current claim byte digest and the recorded evidence and verification states. Retain adverse findings and older revisions. The report does not decide eligibility, validate source authority, or close an investigation. An unsupported reading remains visible as a lead for correction.

## Evidence workflow

1. Record searches and actual access separately. Distinguish editions and common origin. Preserve authorized bytes or record the precise inspection route and preservation limit.
2. Store immutable source, claim and dependency revisions per SCES. Use one independently reviewable statement per claim. Preserve the precise edition, modality, conditions and exclusions. The raw claim digest covers the exact UTF-8 file including its line ending.
3. Inspect the actual invocation history. Export only the receipt fields in the pinned protocol. For a web inspection identify the Codex turn, model, call and UTC output timestamp at whole-second precision. Check the claimed text and edition. Never infer a PDF digest from extracted text. Keep private histories out of Git.
4. Use `research.packet.assemble` for direct source assessments. Supply a unique packet id, phase, SCES run fields excluding trace, inspected receipts, and independently authored verification decisions including claim hashes. Each assessment identifies its capture. The assembler binds the trace and acquisitions. Inspect the returned bytes and use `write_new` to stage new files. It never decides an outcome or publishes a selection. Keep derived premise reviews separate.
5. Close and record the research execution before starting its independent review. Parallel review can proceed on previously closed batches. Assign a fresh reviewer only the claim, cited targets and relevant scope. Require a new inspection, challenge and assessment before disclosing the prior rationale. Record both phases, including disagreements. An overlapping inspection may inform discovery but cannot qualify that claim. Adjudicate separately and retain superseded revisions. A later change requires impact review.
6. Run the [repository checks](../docs/governance.md) and `python -I -B research/check_eligibility.py ../sces`. The latter applies the pinned SCES eligibility checks to all claims with a current supported and independently reviewed disposition. A count of zero gives no evidence of readiness. It does not assess research completeness, audit private provenance, test release authorization or replace the official validator.

## Search log

- [Vocabulary and target identity](discovery/vocabulary.md)
- [SI units and dimensions](discovery/unit.md)
- [Scale and invariance](discovery/scale.md)
- [Measurement models and covariance](discovery/model.md)
- [Finite sample summaries](discovery/summaries.md)
- [State, lineage and comparability](discovery/lineage.md)
- [Instruments and judgment](discovery/instruments.md)
- [Experimental design](discovery/design.md)
- [Missingness, censoring and detection](discovery/limits.md)
