# Number audit: NYAYAMIND_DIAGNOSTIC_MANUSCRIPT_v1.md

**Date:** 2 December 2026. **Scope:** every number in the Abstract, Sections 4–6 and Tables 1–3, plus the numbers in Sections 1 and 7 that repeat them. **Method:** recomputed from the prediction files by `audit_diagnostic_manuscript_numbers.py`. No manuscript number was edited.

## Inputs

| Source | Artifact | Zip SHA-256 | Predictions file SHA-256 |
|---|---|---|---|
| DeBERTa, run of record 46490182381 | 15411272387 | `c0cbb2ef397bd4e9991e7ac7fae5252c3796da921b5cff28bafac1ef4cb5f4e7` | `55d1cba2a17356124a3fd489f981fa1f359b2429e64b9db7107816a0a8255e9e` |
| RoBERTa, run 46567780113 | 15449545816 | `6bfbb52911a32aaec7ec0eff90ffaae34d4d80a972e0b9ed5338cec07dec5c1d` | `93f1b4c8e590f572c1a32bc4ad9fe93417a0dbafac10da6d130d540d9a2f4368` |
| DeBERTa repeat, run 46567780113 | 15448607575 | `d032c7f4803f4fc7201fcbd5a9e628ee3c05a23ae56b320eb500e006515ea406` | `c3eb1f1d6bf485e4d790c219efe6d87c3117f03f4c95247b0b723dee3297523a` |

Every row in each file names the expected model and revision.

The pinned GOLD-01 artifact (15411592265) was not available locally. Instead, the committed `gold01_bare_results.jsonl` and `gold01_labeled_results.jsonl` were checked against the label digests that run 46490182682 published. Both match, so their labels are the pinned run's labels. The 6.4 × 10⁻⁶ figure and the cluster statistics are taken from that run's published summary.

Confidence intervals use a provision-cluster percentile bootstrap: 10,000 resamples, seed 20261201, a fresh generator per interval. The manuscript does not specify its bootstrap beyond that. Differences of 0.001 in an interval bound, or one percentage point after rounding, are treated as method-dependent rather than as mismatches.

## Result

Every count, rate and label tally matches. Two sentences describe correct numbers wrongly (findings 1 and 2), and the other findings are method-dependent or wording points.

| # | Location | Manuscript | Recomputed | Type |
|---|---|---|---|---|
| 1 | Abstract; Sect. 7.1 | Citation removal "gave exactly the same predictions (0 discordant pairs)"; "they produce the same predictions" | Correctness agrees on all 151 items (0 discordant), but labels agree on 149 of 151. In two expected-CONTRADICTED items, DeBERTa gives NEI under citation removal and ENTAILED under the labelled premise. Both are wrong under either condition. | Wording |
| 2 | Sect. 6.3, DeBERTa | "converted 19 low-confidence entailments into NEI, which accounts for all 29 'correct' NEI outcomes … being below-threshold fallbacks" | All 29 NEI outcomes are below-threshold fallbacks, but only 19 had entailment as their top class; the other 10 had contradiction | Wording (19 ≠ 29) |
| 3 | Sect. 6.3, DeBERTa CI | 53–72% | 53.3–72.6% (53–73%) | Method-dependent |
| 4 | Table 2, DeBERTa conditions 2–4 | Upper bounds 0.993, 0.994, 0.993 | All three conditions have the same per-item correctness, so one seed gives one interval: [0.947, 0.9935] | Method-dependent |
| 5 | Sect. 6.2 | Median confidence 0.997 (cond. 5) and 0.988 (cond. 6) | Correct for CONTRADICTED predictions only. Over all rows: 0.997 and 0.984 | Clarify basis |
| 6 | Sect. 7.3, R4 | DeBERTa's partial robustness in condition 7 "came entirely from below-threshold fallbacks" | True of the 29 NEI outcomes. Five further pairs were confident CONTRADICTED predictions (34 not entailed in total). | Clarify scope |
| 7 | Table 1, row 5 | Example substitute "Article 31 of Constitution of India" | Matches the data. Article 31 was deleted in 1978, so "real provision" here means "in the audited pool". | Note |

## Figures that match

- **Section 1:** 308/420 (0.733) and 408/420 (0.971).
- **Section 4.1:**
  - Provisions: 59 provisions from ten instruments (20, 16, 6, 5, 3, 3, 2, 2, 1, 1), of which 43 are Sections and 16 Articles.
  - Attributed items: 59 E2, 33 E4 and 59 C2, 151 in total.
- **Table 1:** n = 151 (×4), 88, 92, 92, 92 and 968. The example identities (Article 31; "Section 12 of Constitution of India") match the data.
- **Section 4.4:** 22 items from 11 provisions, 66 rows, and 151 → 140.
- **Section 5:**
  - Repeat versus record: 968/968 identical labels, identical inputs, and a maximum difference of 4.9 × 10⁻⁶.
  - Pinned GOLD-01 rerun: 840/840 labels unchanged, 6.4 × 10⁻⁶, and 0.234 [0.218, 0.251].
- **Table 2:** all counts, accuracies and FE values. The intervals match within method noise (see findings 3 and 4).
- **Section 6.1:**
  - Condition 1: 92/92 expected-ENTAILED items labelled NEI by both models.
  - Fixed items: 99 and 90 under the labelled premise, 99 and 92 under citation removal, none broken. DeBERTa's two fixed sets are identical.
  - Condition 2 versus 3: 147/4/0 for DeBERTa and 140/9 for RoBERTa, with 2 items correct only under citation removal. Those two are Negotiable Instruments Act s. 138 (E2 and E4), ENTAILED → NEI. McNemar p = 0.50.
  - Condition 4 equals condition 2.
- **Table 3:** all sixteen E/C/N tallies.
- **Section 6.2:**
  - Not entailed: 176/180 and 178/180.
  - Labelled CONTRADICTED: 171/180 and 175/180.
  - ENTAILED-rate interval for condition 5: [0, 0.071] for both models.
  - Both condition-5 errors: IPC s. 304 labelled as s. 304B (E2 and E4), in both models.
- **Section 6.3:** 58/92 across 42 provisions, arg-max 77/92, 19 converted, 49/68 versus 9/24. RoBERTa: 90/92 across 58 provisions, interval 93–100%.
- **Section 6.4:** 0/92 and 1/92; 90/92 NEI for both models.
- **Section 6.5:** DeBERTa 140/140 in conditions 2–4, with all 4 labelled-premise FE from flagged items. RoBERTa FE 9 → 2; 138/140 (0.986) and 136/140 (0.971).
- **Section 7.4:** 900/968 agreement, and 63% versus 98%.

## Not reproducible from the repository

Section 5.2 and contribution C5 state that analysis scripts are available. However, no committed script produced the manuscript's intervals, transitions, McNemar test or medians. `audit_diagnostic_manuscript_numbers.py` recomputes them independently, but it is not the lead's analysis code.
