# GOLD-01 statutory-identity control experiment protocol

**Status:** Design frozen before inference on the redesigned conditions. Inference is run by GitHub Actions. No outcomes are asserted in this protocol.

## Research question

Does the observed GOLD-01 premise-framing effect depend on putting statutory identity in the premise, or can the effect be explained by an attribution phrase in the hypothesis? Separately, does the NLI model treat a mismatched statutory identity as insufficient support when the statutory text itself is held constant?

## Frozen inputs and execution

- Input: the committed attribution-bearing rows from `research/prototype/outputs/controlled_verifier_benchmark.jsonl`.
- Verifier: `MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli`.
- Model revision: `6f5cf0a2b59cabb106aca4c287eed12e357e90eb`.
- Confidence threshold and maximum sequence length: read from the committed prototype configuration (0.70 and 512 tokens).
- Inference: deterministic evaluation mode, no sampling, same checkpoint and threshold across conditions.
- Outputs: per-item JSONL predictions plus a machine-readable aggregate report, uploaded as a GitHub Actions artifact.

This is a pinned rerun, not a claim to reproduce the original unpinned September 2026 model weights.

## Conditions

Every attributed source row is evaluated in four common conditions:

1. **Bare / original:** statutory text alone as premise; citation-bearing hypothesis unchanged.
2. **Bare / normalized:** statutory text alone; remove the exact citation prefix from the hypothesis and restore the sentence-initial capital that the fixture builder lowercased. The result must equal the paired bare GOLD-01 hypothesis byte for byte (E2 to E1, E4 to E3, C2 to C1); a test asserts this for all 151 attributed rows.
3. **Labelled / original:** prepend the source row's provision type, number and Act to the statutory text; citation-bearing hypothesis unchanged.
4. **Labelled / normalized:** labelled premise with the normalized hypothesis of condition 2.

For source rows whose expected label is ENTAILED, four additional controls are evaluated while keeping the statutory text unchanged:

5. **Different provision, same Act** (`wrong_same_act_number`): the label names a different real provision of the same Act.
6. **Provision of a different Act** (`wrong_same_number_act`): the label names a real provision of another Act, with that provision's own type and number. The identifier is retained from the earlier design; the number is generally not the same.
7. **Synthetic impossible type** (`synthetic_impossible_type`): the label changes only the provision type, to one the Act does not use (for example, an Article of the Indian Penal Code). **These identities are synthetic and do not exist.** Rows carry `synthetic_identity: true`, and the report lists the condition under `synthetic_conditions`. Report it separately from conditions 5 and 6.
8. **Identity only:** provide the provision identifier without the statutory text.

### Substitution rule for conditions 5 and 6

- Pool: the 59 audited records GOLD-01 was built from (`canonical_statutes.jsonl` joined to `evidence_audit.jsonl`, verdicts VERIFIED_EXACT or VERIFIED_CONTENT). "Real" means present in this pool; several of its provisions have since been repealed or omitted.
- Candidates: for condition 5, records of the same Act other than the source provision; for condition 6, records of any other Act.
- Choice: the candidate with the smallest SHA-256 of `seed|condition|source evidence key|candidate evidence key`, with seed 42. It does not depend on the Python version or on any model output. The verbatim and paraphrased rows of one source provision share a substitute.
- Unavailable: the pool holds one provision each for the Arms Act, 1959 (Section 27) and the Negotiable Instruments Act, 1881 (Section 138). Their four ENTAILED rows have no same-Act substitute and are omitted from condition 5 rather than given an invented identity. The report lists them under `unavailable_substitutions`.

### Frozen row counts

| Condition | Rows |
|---|---:|
| 1 to 4, each | 151 |
| 5 `wrong_same_act_number` | 88 |
| 6 `wrong_same_number_act` | 92 |
| 7 `synthetic_impossible_type` | 92 |
| 8 `identity_only` | 92 |

Paired comparisons with condition 5 use the 88 source rows it covers.

Wrong-identity controls are restricted to ENTAILED source rows. On CONTRADICTED rows, changing the premise identity changes whether the text is evidence for the cited provision; assigning a fixed target label would conflate identity mismatch with textual contradiction. Contradicted rows remain in the four paired premise/hypothesis conditions and are separately visible in per-condition output.

## Expected-label policy

- The four paired conditions retain the original constructed GOLD-01 label.
- A wrong identity or identity-only premise is assigned NOT_ENOUGH_INFORMATION for an originally ENTAILED row.
- These are operational NLI benchmark targets, not independent legal rulings. They test whether identity metadata is treated as necessary context; they do not establish the actual legal effect or temporal applicability of a provision.

## Analysis plan

Report, for every condition:
- sample size and expected-label counts;
- predicted-label counts;
- accuracy and macro-F1;
- per-item confidence and raw class probabilities;
- false ENTAILED predictions on expected NOT_ENOUGH_INFORMATION rows;
- correct-to-incorrect and incorrect-to-correct paired transitions.

Interpretation:
- If bare/normalized approaches labelled/original, the original aggregate effect is largely attributable to the hypothesis citation phrase.
- If labelled/original and bare/normalized differ, identity placement may matter, but inspect wrong-identity controls before claiming identity-sensitive verification.
- If wrong-identity premises still yield ENTAILED, the model is not reliably checking the provision identity under this setup.
- If identity-only yields ENTAILED, the model may be relying on identifier overlap rather than statutory content.
- Any results remain limited to this constructed benchmark and one pinned checkpoint.

## Known limits

- GOLD-01 labels are construction labels, not lawyer-annotated legal correctness.
- Conditions 5 and 6 use one seeded substitute per source provision, not a comprehensive set of plausible confusable provisions or enactments.
- Condition 7 identities are synthetic; results on it do not describe behaviour on citations that could occur in practice.
- The source fixture does not expose subsection as a separate metadata field. The normalizer permits an optional parenthesized subsection in the citation prefix but cannot independently validate its legal correctness.
- The NLI model receives a short synthetic premise label, not a structured statutory identity field or an authoritative law database lookup.
- No natural-data or lawyer-workbook validation is implied by this experiment.

## Reproduction

Run from `research/prototype`:

```bash
python scripts/run_identity_controls.py --device cpu --batch-size 8
```

The workflow `.github/workflows/gold01-identity-controls.yml` installs pinned Python dependencies, runs the construction tests, executes the experiment, and uploads the per-item predictions and report.
