# Independent adversarial review response and revision record

**Reviewer:** Claude Pro, independent adversarial review supplied by the project team  
**Reviewed draft:** Phase-3 primary manuscript  
**Disposition:** Do not submit in current form. Reframe and run discriminative experiments before deciding whether a journal article is supportable.

This document records both the reviewer's findings and the repository checks performed in response. It is not a claim that all requested experiments have been completed.

## 1. Core assessment

The current GOLD-01 aggregate comparison (bare premise accuracy 0.7333; labelled premise accuracy 0.9714) is numerically reproducible but does not establish a decision-relevant improvement in statutory verification. In the attribution-bearing entailment strata, the hypothesis contains a provision identity absent from the bare premise. The benchmark labels those cases ENTAILED. The bare premise therefore lacks part of the information required by the hypothesis. The repository's own stratification artifact explicitly describes the bare arm as structurally unable to entail these items by construction, not as a verifier defect.

The paper must not present the 23.81 percentage-point aggregate accuracy difference as evidence of better legal verification or as a general improvement in classifying naturally occurring citation-bearing claims. It may report the result as a controlled demonstration of sensitivity to where identity information is represented, with explicit construction dependence.

## 2. Repository checks completed in response

### 2.1 Condition-level predictions and severe errors

The committed GOLD-01 fixture and paired prediction files were inspected. Recomputed condition-level predictions:

| Condition | n | Bare predictions | Labelled predictions |
|---|---:|---|---|
| E1 verbatim, no attribution | 59 | 59 ENTAILED | 59 ENTAILED |
| E2 verbatim, attributed | 59 | 59 NEI | 59 ENTAILED |
| E3 paraphrase, no attribution | 33 | 33 ENTAILED | 33 ENTAILED |
| E4 paraphrase, attributed | 33 | 33 NEI | 33 ENTAILED |
| C1 negated, no attribution | 59 | 55 CONTRADICTED, 2 ENTAILED, 2 NEI | 55 CONTRADICTED, 1 ENTAILED, 3 NEI |
| C2 negated, attributed | 59 | 48 CONTRADICTED, 11 NEI | 55 CONTRADICTED, 4 ENTAILED |
| N1 other provision | 59 | 54 NEI, 5 CONTRADICTED | 55 NEI, 4 CONTRADICTED |
| N2 procedural addition | 59 | 59 NEI | 59 NEI |

Most importantly, false ENTAILED predictions on benchmark items whose expected label is CONTRADICTED increase from 2 under bare framing to 5 under labelled framing (1 in C1 and 4 in C2). Thus "zero paired accuracy regressions" is not equivalent to "no safety-relevant regressions." The manuscript must report this transition and avoid a blanket no-regressions claim.

The 100 labelled-only correctness gains decompose as 92 attributed entailment items (E2+E4), 7 C2 negated attributed items, and 1 N1 other-provision item. The previous manuscript omitted the N1 gain.

### 2.2 Natural-data evidence-pool experiment

The canonical 209-claim metrics file confirms:

- 132 claims matched in both evidence-pool arms;
- 62 claims had no evidence in either arm;
- 15 gained a match in the expanded-pool arm;
- no claims lost a match;
- among the 15 newly matched claims, 14 received NOT_ENOUGH_INFORMATION and 1 CONTRADICTED; none received ENTAILED.

The fresh labelled-framing distribution in the expanded-pool arm is 131 NOT_ENOUGH_INFORMATION, 13 ENTAILED, 3 CONTRADICTED among 147 evidence-matched claims, plus 62 NO_EVIDENCE claims. Thus 89.1% of matched claims were NEI. This is an operationally important abstention observation, not a measure of correctness.

The 209 rows are nested within 50 case summaries. The simple McNemar test on 15 gains and zero losses reproduces the historical analysis but does not account for case clustering. Also, the 136-record pool is a near-superset of the 59-record pool, so zero losses are structurally expected except for changed/replaced keys. The result should be reframed descriptively: 15 of 77 previously unmatched claims gained a record (19.5%) in a sample selected using the old pool's matchability. The selection rule and bounded NyayaRAG case corpus must be disclosed. A case-clustered interval should be computed before inferential claims are retained.

### 2.3 Correction and safety

The aggregate count 0 unsafe / 132 attempts is not an estimate of an unsafe-shipment rate. The relevant denominator for an observed unsafe-shipment proportion is the number of shipped corrections, with natural and synthetic populations separated and the safety adjudication rubric disclosed. The historical funnel reports 26 synthetic shipments in the labelled arm and one natural shipment in the targeted natural experiment; cumulative natural history reports one shipment in 56 attempts. Correction should be demoted to a short system-safeguard description or supplement. No broad correction-reliability claim is supported.

### 2.4 Lawyer-review workbook

The repository contains a distinct normalized lawyer-review workbook with 251 annotation rows from 45 cases, two independent targets (statement correctness and reference correctness), and 220 uniquely aligned rows across 44 cases used by the structured-feature experiment. This means the older statement "no lawyer ground truth exists anywhere in the project" is inaccurate. However, this workbook is not automatically a gold-standard validation set: the source materials lack sufficient documentation of reviewer count, qualifications, annotation instructions, adjudication, inter-annotator agreement, original judgment texts, and judgment dates.

For statement correctness, the supplied labels are Yes=43, No=73, Partially=135. Only 43/251 (17.1%) are labelled fully Yes; 208/251 (82.9%) are No or Partially. This must not be paraphrased as "83% are legally flawed" without inspecting the rubric and source provenance. The workbook should be included transparently as an auxiliary human-assessment dataset with its provenance limits. The crucial missing evaluation is a frozen paired comparison of bare and labelled NLI verdicts against both annotation targets on the 220 eligible aligned rows, with case-clustered uncertainty and a pre-specified mapping or direct prediction protocol. Do not map NLI classes to Yes/No/Partially without justification.

## 3. Main discriminative experiments required

1. **Hypothesis normalisation:** run bare statutory-text premises against hypotheses with attribution prefixes removed; include the existing unmodified bare and labelled arms. The un-attributed E1/E3 conditions are related controls, but their construction must be audited to ensure they are exact matched counterparts after normalisation. Also test labelled premise + normalised hypothesis.
2. **Misattribution challenge:** create matched cases where the claim names the wrong section of the same Act, the same number in a different Act, a Section/Rule type mismatch, and an incorrect identity label on the premise. Include correct identity and identity-only negative controls. These conditions must distinguish checking identity from merely copying the claim's own citation into the premise.
3. **Severity-aware transitions:** report false ENTAILED on contradicted/unsupported examples separately from neutral-to-entailment gains, per condition and for every arm.
4. **Human-workbook paired evaluation:** run the frozen NLI outputs through the audited 220-row alignment against both lawyer targets. First document annotation provenance. If it cannot be established, commission a new two-annotator sample (roughly 100–150 items) with an explicit protocol and agreement analysis.
5. **Pinned primary verifier rerun:** pin the exact DeBERTa checkpoint revision and record environment and artifact hashes. The original 420-item run is reported to be CPU-feasible. A second verifier is optional unless claims are broadened beyond the single checkpoint.

## 4. Required manuscript corrections

- Change the title and central claim from an asserted verification improvement to a study of representation/evaluation choices for statutory identity in NLI.
- Make per-condition results primary; aggregate accuracy and p-values must be explicitly construction-weighted summaries, not general performance gains.
- Report false ENTAILED errors: 2 → 5 on contradicted examples.
- Correct the gain decomposition: 92 + 7 + 1 = 100.
- Replace "no labelled-only regressions" with the precise paired accuracy statement plus severity-aware error transition.
- Report natural 209-claim verdict counts and abstention rate; disclose 14 NEI + 1 CONTRADICTED among the 15 newly matched claims.
- Reframe evidence coverage as an incremental corpus-availability description; disclose nested case structure, old-pool sample selection, and superset structure. Do not retain an unclustered p-value as confirmatory inference.
- Define GOLD-02 or remove it from the main text.
- Correct the cluster sign-flip result to p <= 1e-5 (zero exceedances in 100,000 permutations).
- Remove "independent calculation" wording for LLM-assisted analysis; cite the deterministic CI reproduction as the reproducibility check.
- Correct correction safety denominators and separate synthetic/natural outcomes.
- Cite the actual DeBERTa-v3 architecture/checkpoint source and its training datasets; verify every recent legal-AI citation against publisher records.
- Add prior work on FEVER evidence/title context, decontextualization, SARA statutory reasoning, AILA, LeSICiN, IL-TUR, and attribution/citation verification.
- Disclose IndianKanoon as the source of evidence text where applicable, the failed India Code retrieval, and temporal/legal status problems (including renamed/repealed Acts). No current-identity claim should be confused with historical applicability.
- Remove identifying repository paths, usernames, and run URLs from double-anonymous reviewer files and supplementary material.
- Revisit ethics/data-governance declarations for the lawyer-workbook annotations.

## 5. Decision

**Do not submit the current manuscript.** The current GOLD-01 aggregate result is a valid result on its constructed benchmark, but the manuscript's central interpretation is not established. The article should be rebuilt around the discriminative question of where statutory identity is checked (premise, normalized hypothesis, or separate typed identity check), with wrong-identity conditions and the lawyer-workbook analysis. If those experiments do not show a meaningful distinction, the project should not force a premise-framing novelty claim; it may instead become a transparent negative/methodological study or a system paper with appropriately modest claims.


## 6. Follow-up: latest lawyer-workbook workflow (29 November 2026)

A subsequent GitHub Actions run completed successfully (run 46267402652; artifact 15311824446). The workflow regenerated the normalized workbook/alignment audit and reran the grouped majority baseline and structured-signal evaluation. The downloaded artifact was inspected.

- Alignment: 251/251 exact statement matches; 220 uniquely reference-aligned rows across 44 cases; 30 ambiguous reference alignments; one Section/Rule type mismatch.
- Source workbook diagnostics: 45 cases, 10 repeated case–statement–provision groups (20 rows), two exact content-duplicate groups, and 316 source-row cross-reference diagnostics (for example, “As row N”).
- Structured logistic regression on 220 rows: statement correctness accuracy 0.4227, macro-F1 0.4016; legal-reference correctness accuracy 0.4500, macro-F1 0.4212.
- Same-fold grouped majority baseline: statement accuracy 0.5818, macro-F1 0.2452; reference accuracy 0.6000, macro-F1 0.2500.
- Paired case-cluster bootstrap: model-minus-majority accuracy intervals are below zero for both targets; macro-F1 intervals are above zero. The result is a trade-off, not an overall win.
- Ablation: removing NLI verdict/confidence lowers statement macro-F1 from 0.4016 to 0.2954; removing provision-identity features changes legal-reference macro-F1 only from 0.4212 to 0.4207. These exploratory results do not show that statutory identity is the decisive signal for reference correctness.

This follow-up does **not** complete the missing direct evaluation of the frozen bare and labelled NLI predictions against both workbook targets. It is a different model and task. It therefore does not resolve the core premise-framing criticism. The auxiliary report records the full metrics and limitations.


### 6.1 Matched-condition construction check

I also rechecked the fixture builder rather than relying on a loose string-prefix heuristic. The builder constructs each attributed hypothesis from the same canonical provision text as its un-attributed counterpart, using a deterministic lowercasing of the first character after the attribution prefix. Reconstructing the exact prefix from each row's provision type, number, subsection, and Act name yields complete normalized matched pairs:

- 59/59 E1 verbatim ↔ E2 attributed pairs;
- 33/33 E3 paraphrase ↔ E4 attributed pairs;
- 59/59 C1 negated ↔ C2 attributed pairs.

This confirms that the attribution-factor conditions are paired at the underlying canonical-provision/hypothesis level. It strengthens the internal construction validity of the benchmark's attribution contrast. It does **not** resolve the central concern: in the attributed arms, the hypothesis contains an identity statement that the bare premise omits by construction. The missing counterfactual is still a separately scored hypothesis-normalisation arm (bare premise with the attribution prefix removed), alongside explicit wrong-identity controls.
