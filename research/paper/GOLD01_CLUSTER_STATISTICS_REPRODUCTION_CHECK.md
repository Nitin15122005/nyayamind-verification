# GOLD-01 cluster-statistics reproduction check

**Date:** 2026-11-28  
**Execution:** GitHub Actions, Python 3.11.18, Ubuntu 26.04  
**Workflow:** GOLD-01 cluster statistics reproduction, run 1  
**Run URL:** https://github.com/Nitin15122005/nyayamind-verification/actions/runs/46160500393  
**Inputs:** `research/prototype/outputs/gold01_bare_results.jsonl` and `gold01_labeled_results.jsonl`  
**Saved result record:** `research/prototype/outputs/gold01_clustered_analysis.json`  
**Reproduction script:** `research/prototype/evaluation/scripts/reproduce_gold01_cluster_statistics.py`

## Paired data integrity

- 420 unique benchmark IDs in each arm
- Same benchmark ID set, expected labels, and source-provision cluster keys
- 59 distinct `evidence_key` clusters
- No duplicate IDs or unmatched pairs

## Recomputed point estimates

| Quantity | Reproduced | Saved record |
|---|---:|---:|
| Bare item accuracy | 0.7333333333 | 0.7333333333 |
| Labelled item accuracy | 0.9714285714 | 0.9714285714 |
| Bare equal-cluster accuracy | 0.7394067797 | 0.7394067797 |
| Labelled equal-cluster accuracy | 0.9731638418 | 0.9731638418 |
| Equal-cluster accuracy difference | 0.2337570621 | 0.2337570621 |
| Bare pooled macro-F1 | 0.7486646587 | 0.7486646587 |
| Labelled pooled macro-F1 | 0.9683612674 | 0.9683612674 |

All point estimates matched the saved record within the script's (10^{-9}) tolerance.

## Resampling and randomization

The committed Python script completed successfully using 20,000 resamples of 59 provision clusters and 100,000 independent cluster sign flips, with seed 20261104.

- Equal-cluster accuracy-difference 95% percentile interval: **[0.2175141243, 0.2507062147]** — exact match to the saved record.
- Macro-F1-difference 95% percentile interval: **[0.2065331212, 0.2353842738]** — exact match to the saved record within floating-point precision.
- Cluster sign-flip test: **0 extreme permutations**, plus-one two-sided p = **0.0000099999** — exact match to the saved record.

The workflow's point-estimate check returned **PASS**, and the reproduction JSON was uploaded as artifact `gold01-cluster-statistics` (artifact ID 15269645622).

## Interpretation

The complete cluster-aware analysis is now executable and reproduced from the committed paired predictions. The data dimensions, all point estimates, both cluster-bootstrap confidence intervals, and the cluster sign-flip p-value match the saved result record. This closes the previously identified statistical-procedure traceability gap for GOLD-01.

This is a reproduction of the constructed GOLD-01 benchmark statistics. It does not turn the benchmark into lawyer-annotated or natural-case ground truth.
