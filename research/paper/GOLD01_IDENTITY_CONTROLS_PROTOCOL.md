# GOLD-01 statutory-identity control experiment protocol

**Status:** Implemented; inference is run by GitHub Actions. No outcomes are asserted in this protocol.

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
2. **Bare / normalized:** statutory text alone; remove only the exact citation prefix from the hypothesis.
3. **Labelled / original:** prepend the source row's provision type, number and Act to the statutory text; citation-bearing hypothesis unchanged.
4. **Labelled / normalized:** labelled premise with the citation prefix removed from the hypothesis.

For source rows whose expected label is ENTAILED, four additional controls are evaluated while keeping the statutory text unchanged:

5. **Wrong number, same Act.**
6. **Same number, wrong Act.**
7. **Wrong provision type.**
8. **Identity only:** provide the provision identifier without the statutory text.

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
- The wrong-Act control uses a deliberately different Act label, not a comprehensive set of plausible confusable enactments.
- The source fixture does not expose subsection as a separate metadata field. The normalizer permits an optional parenthesized subsection in the citation prefix but cannot independently validate its legal correctness.
- The NLI model receives a short synthetic premise label, not a structured statutory identity field or an authoritative law database lookup.
- No natural-data or lawyer-workbook validation is implied by this experiment.

## Reproduction

Run from `research/prototype`:

```bash
python scripts/run_identity_controls.py --device cpu --batch-size 8
```

The workflow `.github/workflows/gold01-identity-controls.yml` installs pinned Python dependencies, runs the construction tests, executes the experiment, and uploads the per-item predictions and report.
