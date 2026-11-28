# GOLD-01 cluster-statistics reproduction check

**Date:** 2026-11-28  
**Inputs:** `research/prototype/outputs/gold01_bare_results.jsonl` and `gold01_labeled_results.jsonl`  
**Saved result record:** `research/prototype/outputs/gold01_clustered_analysis.json`  
**Independent implementation:** deterministic JavaScript/V8 reimplementation of the documented cluster bootstrap and cluster sign-flip procedure. The PRNG differs from Python's `random.Random`, so percentile endpoints need not be bit-identical.

## Paired data integrity

- 420 unique benchmark IDs in each arm
- Same benchmark ID set, expected labels, and source-provision cluster keys
- 59 distinct `evidence_key` clusters
- No duplicate IDs or unmatched pairs

## Recomputed point estimates

| Quantity | Recomputed | Saved record |
|---|---:|---:|
| Bare item accuracy | 0.7333333333 | 0.7333333333 |
| Labelled item accuracy | 0.9714285714 | 0.9714285714 |
| Bare equal-cluster accuracy | 0.7394067797 | 0.7394067797 |
| Labelled equal-cluster accuracy | 0.9731638418 | 0.9731638418 |
| Equal-cluster accuracy difference | 0.2337570621 | 0.2337570621 |
| Bare pooled macro-F1 | 0.7486646587 | 0.7486646587 |
| Labelled pooled macro-F1 | 0.9683612674 | 0.9683612674 |

All point estimates match the saved record to floating-point precision.

## Resampling and randomization

Using 20,000 resamples of 59 provision clusters and 100,000 independent cluster sign flips:

- Equal-cluster accuracy-difference 95% percentile interval: **[0.2175141243, 0.2507062147]**, matching the saved interval.
- Macro-F1-difference 95% percentile interval: **[0.2066697342, 0.2351227722]**, close to the saved interval **[0.2065331212, 0.2353842738]**. The small endpoint difference is expected from the different seeded pseudorandom generator.
- Sign-flip test: **0 extreme permutations**, plus-one two-sided p = **0.0000099999**, matching the saved p-value.

## Interpretation

The independent calculation confirms the benchmark dimensions, all point estimates, the equal-cluster accuracy interval, and the cluster sign-flip p-value. The macro-F1 interval is numerically consistent but not bit-identical because the independent implementation uses a different pseudorandom generator. The committed Python companion script is provided for an in-repository execution path; this report records the independent calculation actually executed for this check.

This is a reproduction of the constructed GOLD-01 benchmark statistics. It does not turn the benchmark into lawyer-annotated or natural-case ground truth.
