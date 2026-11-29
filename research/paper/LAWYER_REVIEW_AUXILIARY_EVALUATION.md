# Auxiliary analysis note: lawyer-reviewed annotation workbook

**Status:** exploratory auxiliary result; not included in the primary statutory-identity premise-framing claims  
**Evaluation run:** GitHub Actions `Lawyer-review benchmark checks` run 156, completed successfully on 2026-11-28  
**Workflow run:** https://github.com/Nitin15122005/nyayamind-verification/actions/runs/46160195312  
**Artifact:** `lawyer-review-alignment-and-baseline` (artifact ID 15268519619)

## Dataset and annotation limits

The workbook contains 251 claim–provision assessment rows from 45 distinct cases. It supplies two separate three-class targets:

| Target | Yes | No | Partially |
|---|---:|---:|---:|
| Statement correctness | 43 | 73 | 135 |
| Legal-reference correctness | 150 | 26 | 75 |

The unit is a claim–provision assessment, not an independent case. The normalized dataset contains 10 repeated case–statement–provision groups involving 20 rows; two groups are exact content duplicates. Case-grouped cross-validation prevents the same case from appearing in train and test folds, but it does not remove repeated-row weighting within a case.

The workbook's own instructions say that original judgments and judgment dates were not supplied. The available project documentation does not establish the number of reviewers, their professional qualifications, annotation date, adjudication procedure, or inter-annotator agreement. The labels are therefore described as *workbook-supplied lawyer-review annotations*, not as an independently adjudicated legal gold standard. They do not establish case-specific applicability, historical statutory force, factual accuracy of the underlying case summary, or correctness of a judgment outcome.

## Alignment and eligible subset

The completed alignment audit reports:

- 251/251 annotation rows have an exact legal-statement text match in the frozen model outputs.
- 30 rows have multiple compatible reference-aligned claims and are excluded as ambiguous.
- One additional row (LR-0232) is a typed Section-versus-Rule mismatch and is not treated as an exact reference match.
- 220/251 rows remain eligible across 44/45 cases under the predeclared exact-statement and unique typed provision/Act alignment rule.

Alignment is record linkage, not evidence that the generated statement or reference is correct.

## Evaluation protocol

Two separate three-class logistic-regression models predict `statement_correctness` and `reference_correctness`. Features are structured verifier/retrieval metadata only: provision type, Act match, evidence matching method, NLI verdict, verifier model, evidence presence, provision-identifier match, reference-text match, confidence, and distinct statement-match count. The models exclude raw statement text, case and annotation IDs, correction text, supporting authorities, and annotation-derived audit conclusions.

The evaluation uses five-fold `StratifiedGroupKFold` with `case_reference` as the grouping unit. Each target is compared against a training-fold majority baseline using the same eligible rows and folds. The paired case-cluster bootstrap resamples the same cases for both out-of-fold prediction sets (2,000 replicates; seed 20261109).

## Results

| Target | Structured model accuracy | Structured model macro-F1 | Same-fold majority accuracy | Same-fold majority macro-F1 | Paired accuracy difference (95% CI) | Paired macro-F1 difference (95% CI) |
|---|---:|---:|---:|---:|---:|---:|
| Statement correctness | 0.4227 | 0.4016 | 0.5818 | 0.2452 | -0.1591 [-0.2919, -0.0209] | +0.1564 [+0.0538, +0.2593] |
| Legal-reference correctness | 0.4500 | 0.4212 | 0.6000 | 0.2500 | -0.1500 [-0.3010, -0.0238] | +0.1712 [+0.0702, +0.2598] |

The structured models trade lower overall accuracy for higher macro-F1 relative to the majority baseline. The paired accuracy-difference intervals are below zero, while the paired macro-F1-difference intervals are above zero. This indicates improved balance across the three labels at the cost of more total misclassifications; it is not an overall performance win.

Per-class structured-model metrics:

| Target | Class | Precision | Recall | F1 | Support |
|---|---|---:|---:|---:|---:|
| Statement correctness | Yes | 0.2286 | 0.3902 | 0.2883 | 41 |
| Statement correctness | No | 0.3731 | 0.4902 | 0.4237 | 51 |
| Statement correctness | Partially | 0.6265 | 0.4063 | 0.4929 | 128 |
| Legal-reference correctness | Yes | 0.6346 | 0.5000 | 0.5593 | 132 |
| Legal-reference correctness | No | 0.3500 | 0.9130 | 0.5060 | 23 |
| Legal-reference correctness | Partially | 0.2143 | 0.1846 | 0.1983 | 65 |

## Why this is not part of the primary manuscript result

This analysis is not a direct test of the paper's main intervention (bare versus statutory-identity-labelled NLI premises). It trains a separate classifier on structured verifier/retrieval metadata to predict two workbook labels. It does not establish that the NLI verifier itself predicts lawyer labels, and it does not measure legal correctness or case-specific applicability. The modest 44-case subset, incomplete annotation provenance, repeated rows, and absence of judgment texts/dates further limit interpretation.

**Recommended treatment:** retain this as a transparent auxiliary experiment or develop it into a separate annotation-focused study after the workbook's reviewer provenance and annotation process are documented. Do not use it as validation of the GOLD-01 premise-framing effect, and do not describe the reported accuracy/macro-F1 as legal accuracy.


## Latest reproducibility and feature-ablation audit (29 November 2026)

The latest GitHub Actions run (run ID 46267402652) regenerated the normalized annotation dataset and alignment audit, reran the case-grouped out-of-fold majority baseline and structured-signal models, and passed the lawyer-review unit tests. The downloadable artifact is `lawyer-review-alignment-and-baseline` (artifact ID 15311824446). The artifact was downloaded and its JSON/CSV contents inspected.

The refreshed alignment summary confirms 251/251 exact statement-text matches, 220 uniquely reference-aligned rows across 44 cases, 30 ambiguous reference alignments, and one typed Section/Rule mismatch. It also records 221 rows with multiple statement matches. This reinforces that statement text alone is not a sufficient row-level join key; the 220-row eligibility filter is necessary but does not remove within-case repeated-row dependence. The source workbook contains 10 repeated case–statement–provision groups (20 rows), including two exact content-duplicate groups, and 316 cross-reference diagnostics such as “As row N”. These source-row references must be resolved before treating correction or supporting-authority fields as standalone observations.

### Feature ablations

The structured model's feature ablations show that feature groups behave differently across the two targets:

| Target | Full structured model macro-F1 | Without provision identity | Without retrieval evidence | Without NLI signal | Without model metadata |
|---|---:|---:|---:|---:|---:|
| Statement correctness | 0.4016 | 0.3757 | 0.4020 | 0.2954 | 0.3833 |
| Legal-reference correctness | 0.4212 | 0.4207 | 0.4238 | 0.4296 | 0.3992 |

For statement correctness, removing the NLI verdict/confidence features reduces macro-F1 from 0.4016 to 0.2954, while removing provision identity reduces it to 0.3757. For legal-reference correctness, removing provision identity changes macro-F1 only from 0.4212 to 0.4207; removing NLI features increases it slightly to 0.4296. These are exploratory ablations on a small, selected, repeated-row dataset, not causal feature-importance estimates. They do not show that statutory identity is the decisive signal for lawyer-assessed reference correctness.

### Interpretation tightened

The structured models achieve higher macro-F1 but lower accuracy than the same-fold majority baseline for both targets. The paired case-cluster bootstrap intervals support that trade-off in this dataset: accuracy differences are negative, while macro-F1 differences are positive. Neither metric should be presented alone as an overall model win. The model is a separate logistic-regression predictor trained on structured metadata; it is not the frozen DeBERTa NLI verifier, and this experiment does not compare bare versus labelled premises.

**Research decision:** retain this analysis as an auxiliary result or separate annotation-focused study. It does not repair the central GOLD-01 benchmark-construction issue and must not be used as validation of the premise-framing intervention.
