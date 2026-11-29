# Publication readiness — consolidated Phase-3 manuscript

**Current manuscript:** [NYAYAMIND_PHASE3_PRIMARY_MANUSCRIPT.md](./NYAYAMIND_PHASE3_PRIMARY_MANUSCRIPT.md)  
**Title page:** [NYAYAMIND_PHASE3_TITLE_PAGE.md](./NYAYAMIND_PHASE3_TITLE_PAGE.md)  
**Submission build report:** [WORD_SUBMISSION_BUILD_REPORT.md](./WORD_SUBMISSION_BUILD_REPORT.md)  
**Target venue:** *Artificial Intelligence and Law*  
**Status:** Complete research draft and reproducibility package; not yet author-approved or ready for formal submission.

## Supersession notice

This file previously described the separate lawyer-review annotation study and PR #9. That status is not the status of the consolidated Phase-3 manuscript. The 251-row lawyer-review workbook is now documented separately in [LAWYER_REVIEW_AUXILIARY_EVALUATION.md](./LAWYER_REVIEW_AUXILIARY_EVALUATION.md) and is not used as validation of the primary premise-framing result.

## Completed for the Phase-3 submission draft

- Consolidated manuscript with architecture, related work, methods, results, discussion, limitations, declarations, and references.
- Four anonymized figures and one editable table embedded in the anonymous Word manuscript.
- Separate title-page source with author fields deliberately left as placeholders where factual confirmation is required.
- 228-word abstract, six keywords, author–year citations, alphabetized references, and sequential figure/table citations.
- GOLD-01 paired prediction audit: 420 items, 59 source-provision clusters, identical paired IDs and labels.
- Reproducible cluster-aware GOLD-01 analysis: 20,000 cluster-bootstrap replicates and 100,000 cluster sign flips, seed 20261104; point estimates, both confidence intervals, and sign-flip p-value reproduced in recorded GitHub Actions run.
- Paired natural-data evidence coverage reproduced from 209 records: 132/209 to 147/209 matches, 15 gains, zero losses, continuity-corrected McNemar p = 0.0003005976.
- Anonymized supplementary archive with frozen predictions, benchmark fixture, paired natural-data records, and two standard-library reproduction scripts; archive scripts executed successfully against saved records.
- Explicit separation of constructed benchmark labels, unlabeled natural-data coverage, exploratory lawyer-workbook analysis, and correction-safety counts.

## Remaining submission gates

1. **Author metadata:** confirm each author's institutional affiliation, corresponding author and email, ORCIDs if available, CRediT contributions, acknowledgements, funding, and competing interests. These facts must not be invented.
2. **Author approval:** all listed authors must review and approve the final manuscript, author order, contribution statement, and submission declarations.
3. **Model reproducibility:** original production Qwen2.5 and DeBERTa weight revisions were not pinned in the original loading code. The manuscript discloses this. A clean pinned rerun would strengthen reproducibility but is not represented as completed.
4. **Independent scientific review:** obtain an adversarial review of the manuscript and claims. The separate lawyer-review workbook cannot be described as independently adjudicated or as a legal-correctness gold standard because reviewer provenance, judgment texts/dates, adjudication, and inter-annotator agreement are not established.
5. **Final publisher check:** recheck current journal instructions, references/DOIs, declarations, file requirements, and double-anonymous compliance immediately before submission.

## Claims supported by the current primary evidence

- On the constructed GOLD-01 benchmark, labelled statutory-identity premises improve NLI classification compared with bare statutory-text premises under the tested configuration.
- On the separate paired 209-claim natural-data set, the expanded evidence pool increases evidence-match coverage from 63.16% to 70.33%.
- The parser, retrieval, and correction evaluations provide bounded component-level observations as described in the manuscript.

## Claims not supported

- Lawyer-validated legal correctness or independent legal adjudication of the primary benchmark.
- General legal reasoning capability, comprehensive Indian statutory coverage, or broad cross-jurisdiction generalization.
- Reliable autonomous correction or a formal guarantee of zero unsafe corrections.
- General superiority of Jaccard retrieval outside the small tested near-match set.

## Release decision

**Keep the manuscript as a draft pending the author and independent-review gates above.** The Phase-3 statistical reproduction and Word-package build are recorded as successful, but they do not constitute author approval, legal validation, or acceptance by the target journal.


## Latest auxiliary lawyer-workbook run — 29 November 2026

GitHub Actions run 46267402652 completed successfully. The normalized workbook and alignment audit were regenerated; the case-grouped out-of-fold majority baseline and structured-signal logistic-regression evaluation were rerun. The artifact (ID 15311824446) was downloaded and inspected.

- 251 annotation rows, 45 cases; 220 uniquely reference-aligned rows across 44 cases.
- 30 ambiguous reference alignments and one typed Section/Rule mismatch excluded.
- Statement correctness: structured model accuracy 0.4227 / macro-F1 0.4016; same-fold majority baseline 0.5818 / 0.2452.
- Legal-reference correctness: structured model accuracy 0.4500 / macro-F1 0.4212; same-fold majority baseline 0.6000 / 0.2500.
- Case-cluster paired bootstrap (2,000 replicates): structured model has lower accuracy but higher macro-F1 than the majority baseline for both targets.
- This is a separate structured-feature logistic-regression task. It is not the DeBERTa premise-framing experiment, does not map NLI labels directly to Yes/No/Partially, and does not establish legal correctness or validate GOLD-01.
- Annotation provenance remains incomplete; original judgments and dates are absent; repeated rows and source-row cross-references remain a limitation.

Detailed numbers and feature ablations are in [LAWYER_REVIEW_AUXILIARY_EVALUATION.md](./LAWYER_REVIEW_AUXILIARY_EVALUATION.md).
