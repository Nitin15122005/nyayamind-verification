# Independent review response and revision protocol

**Reviewer:** External independent review (Claude Pro)  
**Date received:** 2026-11-29  
**Manuscript:** Statutory-Identity-Aware Verification of AI-Generated Indian Legal Summaries  
**Decision:** Reject in current framing; resubmission may be viable after focused experiments and reframing.

## Executive decision

The review identifies a validity problem in the primary claim, not merely a presentation problem. GOLD-01 shows that a DeBERTa NLI model predicts ENTAILED when statutory identity included in the hypothesis is also present in the premise. It does not yet establish that premise-side identity framing is better than (a) normalizing the hypothesis and checking identity separately, or (b) an explicit structured identity-consistency check. Nor does the existing benchmark test citation misattribution, the motivating safety problem.

The aggregate 420-item accuracy and significance statistics remain valid descriptions of the saved paired benchmark outputs. They must not be presented as evidence of real-world improvement or as a general claim that statutory identity-aware premise framing improves legal verification.

Do not submit the current manuscript. Do not merge it as submission-ready. Preserve the existing branch and primary artifacts while conducting the targeted tests below.

## Independently checked against committed repository artifacts

### GOLD-01 construction and predictions

- The committed fixture contains 420 items and the saved bare/labelled prediction files contain corresponding predictions.
- The attributed conditions are E2 (59 verbatim), E4 (33 paraphrase), and C2 (59 negated): 151 items.
- E2 and E4 are 92 attributed ENTAILED items. Bare predictions are NEI on all 92; labelled predictions are ENTAILED on all 92. The un-attributed E1/E3 counterparts are already ENTAILED under bare framing (59/59 and 33/33).
- The benchmark metadata itself states that the bare arm is structurally unable to entail the attributed items by construction, not because of a model defect.
- This makes the hypothesis-normalization comparison decisive. Stripping the attribution prefix from E2/E4 hypotheses produces the same semantic hypotheses as E1/E3. Since the same evidence/hypothesis inputs already occur in E1/E3, their saved bare-arm predictions provide a deterministic matched-input reference, subject to confirming exact text/evidence identity and model/tokenization parity in a scripted audit.
- Condition-level error severity matters. In the committed condition table, false ENTAILED predictions on CONTRADICTED items are 2 in bare (C1) and 5 in labelled (1 in C1, 4 in C2). In particular, four C2 examples move from NEI to false ENTAILED. This contradicts any unqualified safety interpretation of "zero labelled-only regressions"; accuracy-level paired wins conceal severity changes.
- The total 100 gains comprise 92 E2/E4 items, 7 C2 items (NEI to CONTRADICTED, correctly), and 1 N1 item. The prior manuscript's mechanism accounting must include the N1 gain.
- The cluster sign-flip result with zero exceedances in 100,000 permutations should be reported as p <= 1e-5, not as a more precise estimate.

### Natural-data verifier distribution

The committed 41-record / 122-claim replay reports 71 evidence-matched claims. Bare: 71/71 NEI; labelled: 68 NEI, 3 ENTAILED. There are 51 NO_EVIDENCE claims in both arms. This is exploratory, and the replay used full-sentence hypotheses rather than the later narrow-primary-hypothesis production setting. Report its denominator and abstention rate if retained; do not conflate it with the separate 209-claim evidence-pool comparison.

### Lawyer-review workbook

A committed normalized workbook exists with 251 annotation rows and two distinct labels (statement correctness and reference correctness). It is not accurate to say that no human-labelled material exists anywhere in the project. However, the presence of workbook labels does not establish independent adjudication, reviewer count/qualifications, inter-annotator agreement, or case/date-grounded legal validity. The 220 uniquely aligned rows are a possible paired evaluation set only after matching model predictions to each annotation and defining the comparison. Do not call this a validated legal gold standard without provenance evidence.

## Review issues accepted as blockers

1. Hypothesis-normalization baseline missing.
2. No wrong-provision/misattribution benchmark condition.
3. Structured identity checking versus NLI premise framing has not been compared.
4. False-ENTAILED transitions and their relative severity were hidden by accuracy-only paired reporting.
5. Aggregate benchmark accuracy is highly dependent on templated condition mixture; per-condition results must lead.
6. Natural-data abstention rates must be reported, and claims must distinguish the 41-record framing replay from the 209-claim coverage experiment.
7. The evidence coverage pool is largely a superset of the old pool; report the 15 gains among 77 previously unmatched claims and verdict distribution of newly matched claims. Do not overinterpret the McNemar test as an independent efficacy result; add case-clustered uncertainty and disclose sample selection against the old pool.
8. Correction-safety denominator must distinguish attempts from shipped corrections. Report synthetic and natural shipping separately and avoid estimating an unsafe rate from all attempts.
9. Lawyer-review workbook must be transparently integrated or explicitly excluded with justification; report its provenance limits and avoid selective omission.
10. Legal source provenance, historical applicability, repealed/renamed statutes, anonymization, and reference accuracy need explicit treatment.

## Minimum experiment sequence

### Experiment A — hypothesis normalization (first priority; CPU)

For each of 420 items, evaluate at least:
- A: bare premise + original attributed hypothesis (existing baseline).
- B: bare premise + normalized hypothesis with citation/attribution prefix removed.
- C: labelled premise + original attributed hypothesis (existing intervention).
- D: labelled premise + normalized hypothesis (factorial interaction check).

Preserve all text except the defined attribution normalization. Report per-condition and overall results, confusion matrices, paired transitions, and especially false ENTAILED outcomes on expected CONTRADICTED/NEI items. Freeze a normalization function and unit tests before inference. Confirm whether E2/E4 normalized inputs exactly duplicate E1/E3 inputs and use an explicit duplicate-input audit. Do not call B an NLI-only identity check: identity still requires a separate structured validation step.

### Experiment B — identity/misattribution controls (second priority; CPU)

Add matched negative controls from the same source-provision clusters:
- Correct text with wrong section of same Act.
- Same provision number under a different Act.
- Section/Rule type mismatch.
- Correct statutory text paired with a deliberately wrong citation identity.
- Identity-only premise with no statutory text.

Compare three strategies:
1. Identity embedded in premise.
2. Citation removed from hypothesis plus explicit structured identity match.
3. Original hypothesis with separate identity validation and NLI on content.

The expected outcome for wrong identity must be determined by the structured matcher, not by copying the claim's own citation into the retrieved premise. Include cost-sensitive false-ENTAILED counts.

### Experiment C — lawyer workbook paired evaluation (third priority)

On the 220 uniquely aligned rows, join saved bare and labelled NLI predictions by annotation ID and case. Cross-tabulate each arm against both separate targets (statement correctness and reference correctness); do not map NLI labels to Yes/No/Partially. Report coverage/missingness, per-class metrics, paired transition tables, case-clustered intervals, and all exclusions. First establish annotation provenance: number and qualifications of reviewers, instructions, adjudication, whether labels were independently entered, and ethics/consent/data permissions. If provenance cannot be established, describe the workbook as supplied human-labelled assessments with unknown review protocol, not as independently lawyer-validated gold data.

### Experiment D — pinned model rerun (fourth priority)

Pin the exact DeBERTa checkpoint revision, tokenizer, package versions, configuration, and fixture hash. Rerun the paired primary experiment. Add a second verifier only if it materially changes the scope of the paper; do not expand merely for appearance.

## Manuscript changes required after results

- Replace the current headline framing with a study of **where statutory identity should be checked**: premise, normalized hypothesis plus structured identity check, or separate identity validation with NLI over content.
- Lead with condition-level outcomes and error severity; aggregate accuracy is secondary and benchmark-mixture dependent.
- Report false ENTAILED changes explicitly: 2 bare versus 5 labelled on expected contradictions; four NEI-to-false-ENTAILED transitions in C2.
- State that E2/E4 make up 92/420 (21.9%) and account for 92 of 100 paired gains.
- Include natural-data NEI/ENTAILED/CONTRADICTED/NO_EVIDENCE counts and separate 209-claim evidence coverage results.
- Reframe coverage as 15/77 previously unmatched claims gaining a match; disclose 50-case selection against the old evidence pool and report the verdicts of the 15 newly matched claims.
- Correct correction safety denominators and shorten correction material if it does not support the central contribution.
- Add the workbook study with transparent provenance, or explicitly report why it cannot support validation.
- Add statutory source provenance and temporal applicability discussion.
- Audit citations, DeBERTaV3 publication metadata, checkpoint-specific citation/training data, NyayaRAG source/licence, and the named Indian legal NLP/FEVER/SARA/decontextualization literature.
- Remove any statement calling an LLM-assisted recomputation "independent verification"; distinguish deterministic CI reproduction from independent scientific review.
- Remove repository/user-identifying paths and URLs from blinded files and supplementary materials.

## Scope control

Do not spend further time expanding parser, retrieval, or correction experiments unless the above tests reveal a direct dependency. Do not run a large new data collection before testing A–C. Do not alter production defaults or merge this manuscript branch while the paper's primary claim is under revision.

## Decision rule

- If hypothesis normalization performs equivalently to labelled-premise framing and a structured identity check handles misattribution, the paper's contribution becomes a comparative evaluation of identity placement, not a claim for premise framing superiority.
- If the labelled premise creates materially more false ENTAILED outputs or fails wrong-identity controls, do not recommend it as a safer verification strategy.
- If the paired lawyer-workbook evaluation cannot be conducted or provenance cannot be established, keep it explicitly exploratory and do not claim lawyer validation.
- Only reconsider submission after the central comparative experiment, error-severity analysis, and blinded reproducibility package are complete.
