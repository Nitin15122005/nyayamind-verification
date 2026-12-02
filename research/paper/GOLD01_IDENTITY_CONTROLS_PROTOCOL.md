# GOLD-01 statutory-identity control experiment protocol

**Status:** Design v2. Inference is run by GitHub Actions. No outcomes are asserted in this protocol.

**Design status by condition:**

- Conditions 5 and 6 are prospectively frozen: their design was fixed before any inference with it. Two of the 88 condition 5 rows coincide with rows scored earlier.
- Conditions 1 to 4, 7 and 8 are re-runs of inputs scored in runs 46271598049 (`9de7b85`) and 46271621818 (`febe07f`) on 2026-11-29. Conditions 1, 3 and 8 use identical inputs. Condition 7 does too, under its earlier name `wrong_provision_type`. In conditions 2 and 4, 150 of 151 rows differ from the earlier input only in the case of the first letter of the hypothesis.
- The negation rule post-dates those runs. The audit script reads fixture text only.

The authors report that the predictions from runs 46271598049 and 46271621818 were not inspected before the v2 design decisions. Because this cannot be independently verified, conditions 1-4, 7 and 8 are conservatively described as re-runs, and only conditions 5 and 6 as prospectively frozen.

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

### Second-model replication

Second-model replication added 1 Dec 2026, after the DeBERTa v2 results were inspected; same frozen inputs and analysis; reported as a replication, not a pre-registered test.

- Verifier: `FacebookAI/roberta-large-mnli`, revision `2a8f12d27941090092df78e4ba6f0928eb5eac98`. The run fails if the model or tokenizer resolves to another revision.
- Label order is read from the model's config. RoBERTa's order (contradiction, neutral, entailment) is the reverse of DeBERTa's, and a test checks both.
- The same 968 rows, seed, confidence threshold (0.70), maximum length, report format and negation sensitivity analysis apply. The threshold is carried over unchanged and not retuned.

## Conditions

Every attributed source row is evaluated in four common conditions:

1. **Bare / original:** statutory text alone as premise; citation-bearing hypothesis unchanged.
2. **Bare / normalized:** statutory text alone; remove the exact citation prefix from the hypothesis and restore the sentence-initial capital that the fixture builder lowercased. The result must equal the paired bare GOLD-01 hypothesis byte for byte (E2 to E1, E4 to E3, C2 to C1); a test asserts this for all 151 attributed rows.
3. **Labelled / original:** prepend the source row's provision type, number and Act to the statutory text; citation-bearing hypothesis unchanged.
4. **Labelled / normalized:** labelled premise with the normalized hypothesis of condition 2.

For source rows whose expected label is ENTAILED, four additional controls are evaluated while keeping the statutory text unchanged:

5. **Different provision, same Act** (`wrong_same_act_number`): the label names a different real provision of the same Act.
6. **Provision of a different Act** (`wrong_act_provision`): the label names a real provision of another Act, with that provision's own type and number.
7. **Synthetic impossible type** (`synthetic_impossible_type`): the label changes only the provision type, to one the Act does not use (for example, an Article of the Indian Penal Code). **These identities are synthetic and do not exist.** Rows carry `synthetic_identity: true`, and the report lists the condition under `synthetic_conditions`. Report it separately from conditions 5 and 6.
8. **Identity only:** provide the provision identifier without the statutory text.

### Substitution rule for conditions 5 and 6

- Pool: the 59 audited records GOLD-01 was built from (`canonical_statutes.jsonl` joined to `evidence_audit.jsonl`, verdicts VERIFIED_EXACT or VERIFIED_CONTENT). "Real" means present in this pool; several of its provisions have since been repealed or omitted.
- Candidates: for condition 5, records of the same Act other than the source provision; for condition 6, records of any other Act.
- Choice: the candidate with the smallest SHA-256 of `seed|salt|source evidence key|candidate evidence key`, with seed 42. The salt is `wrong_same_act_number` for condition 5 and `wrong_same_number_act`, the former name of condition 6, for condition 6, so the rename does not change the draw. It does not depend on the Python version or on any model output. The verbatim and paraphrased rows of one source provision share a substitute.
- Unavailable: the pool holds one provision each for the Arms Act, 1959 (Section 27) and the Negotiable Instruments Act, 1881 (Section 138). Their four ENTAILED rows have no same-Act substitute and are omitted from condition 5 rather than given an invented identity. The report lists them under `unavailable_substitutions`.

### Frozen row counts

| Condition | Rows |
|---|---:|
| 1 to 4, each | 151 |
| 5 `wrong_same_act_number` | 88 |
| 6 `wrong_act_provision` | 92 |
| 7 `synthetic_impossible_type` | 92 |
| 8 `identity_only` | 92 |

Paired comparisons with condition 5 use the 88 source rows it covers.

Wrong-identity controls are restricted to ENTAILED source rows. On CONTRADICTED rows, changing the premise identity changes whether the text is evidence for the cited provision; assigning a fixed target label would conflate identity mismatch with textual contradiction. Contradicted rows remain in the four paired premise/hypothesis conditions and are separately visible in per-condition output.

## Expected-label policy

- The four paired conditions retain the original constructed GOLD-01 label.
- A wrong identity or identity-only premise is assigned NOT_ENOUGH_INFORMATION for an originally ENTAILED row.
- These are operational NLI benchmark targets, not independent legal rulings. They test whether identity metadata is treated as necessary context; they do not establish the actual legal effect or temporal applicability of a provision.

## Negation audit and pre-specified sensitivity analysis

`scripts/audit_negation.py` scans all C1 and C2 rows, using text only, and writes `research/paper/negation_audit.csv`. No label or fixture text is changed. It flags:

- a "No ..." or "Nothing ..." subject combined with an inserted "shall not" or "may not" (7 provisions; Article 22 also meets the next rule);
- an inserted "not" that scopes over a "without" phrase (Section 173 CrPC, plus Article 22);
- "It is not the case that" prefixed to text that is not a sentence (Article 31, Section 2 of the Industrial Disputes Act, Section 201 IPC).

This flags 11 of 59 provisions: 22 fixture rows (11 C1, 11 C2) and the 44 identity-control rows derived from the C2 rows (11 in each of conditions 1 to 4). Conditions 5 to 8 use ENTAILED rows only and are unaffected.

Grammatical rows with negatives in separate clauses are not flagged.

### Borderline rows, decided by the same three rules

None of these rows meets a rule, so none is flagged. Each is in the CSV with `decision` set to `not_flag`, its reason, and its derived control rows.

| Provisions | Issue | Why not flagged |
|---|---|---|
| Articles 19, 226 and 227; s. 34 IPC; s. 66 Income Tax Act | Scope-ambiguous universal, such as "Every High Court shall not" | One "not" in a complete sentence; both readings contradict the source |
| ss. 164 and 302 CrPC; s. 18 Land Acquisition Act | "Any ... may not" | One "not" in its clause, in a complete sentence; awkward, but contradicts the source |
| s. 10 Income Tax Act | Retained heading still says "not included" | Nothing was inserted, and the sentence is complete; the inconsistency is outside the rules |

"Every investigation ... shall not be completed without" (s. 173 CrPC) is also a universal, and stays flagged under the "without" rule.

The audit CSV has 120 rows: 66 `flag` and 54 `not_flag`. Only `flag` rows are excluded in the sensitivity analysis.

**The flagged set is final. It was fixed before the v2 results (run of record 46490182381, commit `402888d`) were inspected.** Runs 46481842469 (`8adbe74`) and 46485098216 (`8cec7a9`) are earlier executions of the same v2 design, superseded and not analysed.

**Pre-specified rule:** primary results are reported on all rows AND, as a sensitivity analysis, with flagged rows excluded. The report gives both, as `conditions` and `sensitivity_excluding_negation_flagged`.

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
