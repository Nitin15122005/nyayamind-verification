**SUPERSEDED (2 December 2026)** by `NYAYAMIND_DIAGNOSTIC_MANUSCRIPT_v1.md`. Kept for reference only; do not edit or submit.

# Where Should Statutory Identity Be Checked? A Critical Evaluation of NLI Premise Framing for Indian Legal Claims


## Abstract

Natural-language-inference (NLI) verification of statutory claims can be sensitive to whether the statutory identity named in a claim is also represented in the retrieved premise. We re-examine a premise-framing intervention in NyayaMind, a prototype for checking citation-bearing statements in AI-generated Indian legal summaries. On a controlled benchmark of 420 deterministically constructed examples across 59 source-provision clusters, adding the matched provision type, number, and Act name to the premise increased aggregate accuracy from 0.7333 to 0.9714. This aggregate contrast is strongly shaped by benchmark construction: 92 of the 100 labelled-only correct predictions occur in attribution-bearing entailment conditions for which the bare premise omits information explicitly included in the hypothesis. In contradicted examples, false ENTAILED predictions increased from 2 to 5 under labelled framing. The benchmark therefore demonstrates sensitivity to identity representation, not a general improvement in legal verification. In a separate 209-claim natural-data comparison, expanding the evidence pool increased record coverage from 132 to 147 claims; none of the 15 newly matched claims received an ENTAILED verdict, and 131 of 147 matched claims in the expanded-pool arm were classified as NOT_ENOUGH_INFORMATION. These observations do not establish correctness. We identify hypothesis normalisation, wrong-provision challenges, and paired evaluation against the project's separate lawyer-review annotations as necessary tests before any stronger claim is warranted.

**Keywords:** legal natural language inference; statutory identity; claim verification; Indian legal NLP; evidence retrieval; evaluation methodology

## 1. Introduction

Large language models can generate fluent summaries of judicial decisions while producing imprecise statutory references, associating a proposition with the wrong provision, or stating a proposition that is not supported by the cited text. These errors are consequential because the apparent plausibility of a legal summary can obscure a mismatch between the claim, the cited authority, and the retrieved statutory material.

This paper studies a narrow part of that problem: verifying whether a citation-bearing proposition in an AI-generated Indian legal summary is supported by the statutory provision identified by the citation. The task is narrower than evaluating the legal correctness of an entire summary, deciding whether a provision applies to a particular case, or determining the legal outcome of litigation. In particular, a text-pair verifier can assess a relationship between supplied text strings; it cannot independently establish that the cited statute was in force on the relevant date, that the provision applies to the case facts, or that the summary faithfully represents the judgment.

A practical difficulty arises when the claim contains statutory identity but the retrieved premise contains only provision text. For example, a generated claim may begin “According to Section 302 of the Indian Penal Code…”, while the premise supplied to an NLI model contains the text of Section 302 without an explicit Act or provision label. Even when the retrieved text is the intended provision, the two strings do not express the same identifying context. We investigate whether explicitly attaching the matched provision's identity to the premise improves NLI classification.

The proposed system implements this intervention within a staged pipeline: citation-bearing claim extraction, typed statutory-reference matching, retrieval of statutory text, NLI verification, and guarded selective correction. The principal controlled experiment compares bare and labelled premise framing using the same verifier, benchmark items, and underlying statutory text. Its interpretation is limited by the benchmark's attribution construction, and it does not test wrong-provision misattribution or compare against a normalized-hypothesis baseline. A second result measures the effect of expanding the statutory evidence pool on natural-data evidence coverage. Other components—including parser changes, fuzzy retrieval alternatives, and correction safeguards—are reported as supporting engineering evaluations with appropriately limited claims.

The paper's present contribution is a critical, bounded evaluation of a premise-construction choice and of the limitations of the benchmark used to study it. We report the per-condition behavior of a paired NLI comparison, including the distinction between neutral-to-entailment transitions and false-entailment errors; document the separate natural-data evidence-availability experiment and its high abstention rate; and identify the missing comparisons required to establish whether statutory identity is better handled in the premise, in a normalized hypothesis, or by a separate typed identity check. The current results do not establish that labelled premise framing improves real-world legal verification.

## 2. Related Work

### 2.1 Fact verification and natural-language inference

Fact-verification systems commonly separate evidence retrieval from the assessment of whether evidence supports, refutes, or is insufficient for a claim. FEVER formalized this structure at scale using evidence sentences and support/refutation/not-enough-information labels (Thorne et al., 2018). MultiNLI provided a broad-coverage resource for sentence-pair inference (Williams et al., 2018). DeBERTa-v3 is a representative pretrained architecture for discriminative language understanding (He et al., 2021).

The proposed system uses an NLI model as one component in a constrained statutory-grounding pipeline. The paper does not propose a new NLI architecture or training objective. Its focus is the construction of the premise presented to an existing verifier when the hypothesis contains a typed statutory citation.

### 2.2 Legal NLP and legal-domain evaluation

Legal language understanding has been studied through multi-task benchmarks such as LexGLUE (Chalkidis et al., 2022) and task collections such as LegalBench (Guha et al., 2023). Legal-domain NLI has also been studied directly in the COLIEE statute-law tasks. Kim et al. (2019) combine statute retrieval with inter-paragraph entailment, while Aoki et al. (2022) use article-derived augmentation for BERT-based statutory entailment; Kim et al. (2022) further compare BM25, transformer, and semantic-thesaurus approaches for legal information retrieval and entailment. Choi et al. (2023) examine explainable legal NLI and identify challenges arising from long premises, multiple rules within a premise, and differences in abstraction between legal premises and concrete hypotheses. These studies establish that legal text understanding and legal entailment are active research areas. For the Indian context, Narzary et al. (2025) survey legal NLP tasks, datasets, language diversity, and reproducibility challenges; this broader landscape reinforces the need to position a statutory-verification study precisely rather than imply that Indian legal NLP itself is unexplored. Accordingly, the proposed system's contribution should not be characterized as the first legal NLI system or as a general solution to legal reasoning.

### 2.3 Indian legal question answering and retrieval

Recent Indian legal NLP work includes AILQA, an evaluation of AI-driven legal question-answering systems for the Indian legal system using legal-document resources and expert feedback (Nigam et al., 2026), and LegalAssist, a retrieval-augmented system for searching Indian court judgments that integrates temporal-validity checking, NLI-based citation verification, and abstention (Kanumuri et al., 2026). These systems address legal question answering or judgment retrieval, rather than the specific controlled comparison studied here: whether statutory identity should be made explicit in the NLI premise when verifying citation-bearing claims against retrieved provision text.

COLIEE also evaluates statute-law retrieval and entailment. Recent COLIEE 2025 systems combine lexical and dense retrieval with fine-tuned or prompted language models across case-law and statute-law tasks (Baek et al., 2026). Those experiments use Canadian case law and Japanese statutes, whereas the present study examines statutory-identity representation in Indian legal-summary verification. Other retrieval-augmented legal systems, including work evaluated on European human-rights judgments, investigate chunking and retrieval strategies for legal corpora (Gurusamy et al., 2026). More broadly, the risks of confident but inaccurate legal outputs from general-purpose language models have been documented empirically (Dahl et al., 2024; Magesh et al., 2025). The proposed system is complementary to these lines of work: its primary experiment concerns the representation of statutory identity at the verification stage, not a new general-purpose retrieval algorithm.

### 2.4 Positioning and novelty boundary

The novelty claim is deliberately narrow. Statutory retrieval and legal entailment are established research tasks, including within COLIEE; our study does not introduce statutory NLI itself. We evaluate a task-specific premise-construction intervention for explicit statutory-identity alignment in NLI-based verification of AI-generated Indian legal summaries. We do not claim a new NLI model, a new general legal reasoning method, comprehensive Indian statutory coverage, or the first legal citation-verification architecture. Legal-domain NLI, legal retrieval, and Indian legal QA already exist; the distinction lies in the controlled analysis of statutory identity as part of the verifier premise and in the explicit separation of this result from natural-data coverage and correction outcomes.

## 3 System Architecture


### 3.1 Pipeline overview

The proposed system is organized as a sequence of stages. The end-to-end architecture is shown in Fig. 1.

![Complete end-to-end pipeline](../prototype/results_phase3/diagrams/02_end_to_end_pipeline/D04_complete_pipeline.png)

**Fig. 1** End-to-end pipeline. The primary experimental intervention is the labelled premise at the NLI verification stage; correction is a separate guarded stage



1. **Claim extraction:** identify citation-bearing statements in generated legal-summary text.
2. **Typed reference parsing:** extract Act identity, provision type (for example, Section or Rule), and provision identifier.
3. **Evidence matching and retrieval:** match the typed reference against a curated statutory evidence pool and retrieve the corresponding provision text.
4. **NLI verification:** compare the claim hypothesis with the retrieved premise and classify the relationship.
5. **Verdict application:** expose the verification result and confidence under configured thresholds and safety rules.
6. **Selective correction:** for eligible flagged claims, request a narrowly scoped rewrite.
7. **Re-verification and safety checks:** verify the proposed edit and reject it if it fails scope, citation, ordinal, or sibling-claim checks.
8. **Final assembly:** retain accepted changes and preserve the original text when correction is rejected or cannot be validated.

The baseline and modified systems use the same pipeline implementation and the same generation, verification, and correction model families. The primary baseline-to-modified comparison is therefore a configuration comparison within the proposed system, not a comparison against an external legal-AI product.

### 3.2 Typed statutory identity

A statutory reference is represented using at least three fields: the Act name, provision type, and provision identifier. Provision type is material: a Section and a Rule are not interchangeable merely because they share a number or similar text. Candidate matching therefore treats typed identity as a constraint rather than allowing text similarity alone to override a type mismatch.

The production evidence pool contains 136 usable statutory records after merging the original 59-record usable set with the v1 supplement. Reconciliation of the canonical files shows 78 usable records in the v1 file, of which one replaces an already-usable key; the merged set therefore adds 77 keys net. Those 77 net additions comprise 75 genuinely new citation keys and two corrected keys that were not usable in v0. A third corrected key replaces an already-usable v0 record. The merged unique usable count is therefore 59 + 77 = 136. An older artifact reports 137; the count used here is independently reconstructed from the canonical record and audit files using the loader's key-replacement rule.

### 3.3 Bare and labelled verifier premises

In the bare condition, the NLI premise consists of the matched statutory text. In the labelled condition, the premise is prefixed with the matched statutory identity (provision type, identifier, and Act name), while retaining the same underlying statutory text. The claim hypothesis, verifier model, classification labels, and benchmark examples remain unchanged.

The intervention supplies identity metadata already associated with the retrieved record. It does not add new statutory propositions or independently validate the legal correctness of the record. The experiment tests whether making the identity explicit improves the model's classification of citation-bearing hypotheses.

### 3.4 Selective correction and fail-closed behavior

Correction is separate from verification. A flagged claim is not automatically rewritten merely because the verifier returns a contradiction or low-confidence result. The correction stage targets a limited claim span and is followed by re-verification and safety checks. The pipeline excludes NO_EVIDENCE cases from correction and uses scope and sibling-regression checks to prevent a local rewrite from silently altering unrelated content.

The correction experiments show that these safeguards frequently reject proposed edits. This is intentional fail-closed behavior, but it also means the current evidence does not support a claim that the proposed system reliably repairs legal errors. The correction component is described as a guarded prototype mechanism, not an autonomous legal editor.

## 4. Experimental Methodology

### 4.1 Research questions

- **RQ1:** How does NLI behavior differ across benchmark conditions when statutory identity is present in the hypothesis but omitted from, or added to, the premise, and what can that comparison legitimately establish?
- **RQ2:** Does expanding the statutory evidence pool increase the proportion of natural-data claims for which a matching provision record is available?
- **RQ3:** What do the parser, retrieval, and correction experiments establish about the operational limits of the prototype?

### 4.2 Models and configuration

The Phase-3 baseline and modified systems use Qwen2.5-7B-Instruct for generation and correction (Qwen Team, 2024), and MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli for NLI verification (He et al., 2021). Both systems use the same model families; the main verifier experiment changes premise framing rather than model architecture. The production configuration also uses the expanded evidence pool, assertion-span atomic scope checking, narrow re-verification, and narrow primary hypotheses. The assertion-span primary hypothesis and assertion-aware correction were evaluated but were not promoted to production.

A reproducibility limitation is that the original production loading code did not pin exact model-weight revisions for the Qwen2.5 and DeBERTa models. The separate research_v2 comparison does pin revisions for its Qwen3 and ModernBERT models, but that is a secondary model-selection study and is not the primary experiment reported here. Model revision and environment metadata should be frozen and disclosed for any new submission-time rerun.

### 4.3 GOLD-01 controlled benchmark

GOLD-01 contains 420 mechanically constructed examples organized around 59 source-provision clusters and eight experimental conditions. The conditions vary whether the hypothesis includes a statutory attribution prefix, whether the claim is verbatim or paraphrased, whether it is negated, whether it refers to another provision, and whether it contains an extraneous procedural addition. Expected labels are constructed from the benchmark rules; they are not supplied by independent lawyers.

The same 420 items are evaluated in both premise-framing conditions. A construction audit reconstructed each attribution prefix from the provision metadata and confirmed exact normalized hypothesis matches for all 59 E1/E2 verbatim pairs, all 33 E3/E4 paraphrase pairs, and all 59 C1/C2 negation pairs. Thus, within each of these condition pairs, the underlying statutory text and claim wording (apart from the attribution prefix and deterministic initial-capitalization change) are held constant. This confirms the internal pairing of the benchmark conditions, but it does not provide the missing model arm in which the attribution prefix is removed from the hypothesis while the premise remains bare. The underlying statutory text, verifier model, and evaluation labels are held constant. The three NLI classes are ENTAILED, CONTRADICTED, and NOT_ENOUGH_INFORMATION (the model's neutral class). This neutral NLI label describes the relation between a premise and hypothesis; it should not be conflated with a dataset-level finding that evidence is absent from a retrieval corpus. We report accuracy, macro-F1, and class-specific metrics. Paired correctness outcomes are compared using McNemar's test; cluster-aware bootstrap intervals and a cluster sign-flip test are also reported to account for shared source-provision structure.

Because the benchmark is deterministic and constructed to test attribution alignment, it is best interpreted as a controlled mechanism test. In particular, attribution-bearing examples deliberately expose the information absent from a bare premise. The results do not constitute external validation on naturally occurring lawyer-labelled claims.

### 4.4 Natural-data evidence-coverage experiment

A separate paired natural-data experiment evaluates 209 extracted claims from 50 generated case summaries against two evidence-pool configurations: the original 59-record pool and the expanded 136-record pool. The outcome is whether a claim obtains a matching evidence record. The experiment reports coverage counts and a paired test of changes in the binary coverage outcome.

The natural-data claims do not have independent legal correctness labels. Consequently, evidence coverage is not verifier accuracy, legal correctness, precision, or recall. The evidence-pool comparison also does not isolate every production change: its reported coverage contrast is specifically the 59-record versus 136-record evidence-pool comparison, while other production configuration changes are documented separately. The merged count is based on unique usable citation keys after applying v1 corrections and audit-verdict filtering, not on simply adding the raw record counts of the two files.

### 4.5 Supporting component evaluations

The parser reparse experiment evaluates 30 documents and records whether claims with usable evidence increase. Retrieval-method comparison uses 21 expected matches and nine adversarial near-matches. Correction outcomes are reported as exact counts, with natural and synthetic populations kept separate. Component tests and reproducibility records are drawn from the canonical Phase-3 package.

### 4.6 Generative AI assistance in the research workflow

Generative AI was used during manuscript preparation and supporting analysis. ChatGPT (OpenAI; GPT-6, accessed 28 November 2026) assisted with organizing and drafting manuscript text, synthesizing repository documentation, identifying literature for subsequent verification, and drafting a Python utility for reproducing cluster-level benchmark statistics. A deterministic Python analysis script was executed in GitHub Actions against the saved paired benchmark predictions; this reproducibility check is documented in the associated report. LLM-assisted analysis and drafting are not described as independent verification. These tools did not generate the underlying benchmark examples, model predictions, natural-data records, or canonical project figures. The computational outputs and literature metadata must be checked against the repository and publisher sources; all scientific interpretation, final claims, and approval remain the responsibility of the human authors. The AI assistance is disclosed in the declaration at the end of this manuscript.

## 5. Results

### 5.1 RQ1: Controlled verifier benchmark

Table 1 reports aggregate and class-specific performance for the two premise-framing conditions.

**Table 1** GOLD-01 verifier performance under bare and labelled premise framing (n = 420)

| Metric | Bare premise | Labelled premise |
|---|---:|---:|
| Accuracy | 0.7333 (308/420) | 0.9714 (408/420) |
| Macro-F1 | 0.7487 | 0.9684 |
| ENTAILED recall | 0.5000 | 1.0000 |
| CONTRADICTED recall | 0.8729 | 0.9322 |
| NOT_ENOUGH_INFORMATION recall | 0.9576 | 0.9661 |

The paired item outcomes comprise 100 examples correctly classified only under labelled framing, zero correctly classified only under bare framing, 308 correct under both, and 12 incorrect under both. The continuity-corrected McNemar statistic is 98.01 (p = 4.16 × 10⁻²³); the exact sign test gives p = 1.58 × 10⁻³⁰. The recorded cluster-aware analysis uses the 59 source-provision clusters as the resampling and sign-flip unit. Equal-cluster accuracy rises from 0.7394 to 0.9732 (difference 0.2338; 95% bootstrap interval [0.2175, 0.2507]); the cluster sign-flip test gives p = 0.00001 over 100,000 permutations (20,000 bootstrap replicates; seed 20261104). The recorded macro-F1 difference is 0.2197, with a cluster-bootstrap 95% interval [0.2065, 0.2354]. The committed Python companion script was executed in GitHub Actions (Python 3.11.18) and reproduced all point estimates, both cluster-bootstrap confidence intervals, and the cluster sign-flip p-value from the saved paired predictions. The run completed successfully, its point-estimate check returned PASS, and its reproduction JSON was uploaded as a workflow artifact. Full execution details are recorded in `research/paper/GOLD01_CLUSTER_STATISTICS_REPRODUCTION_CHECK.md`. 

Aggregate benchmark performance is summarized in Fig. 2, and the class-level error patterns are shown in Fig. 3. The condition-level breakdown clarifies the mechanism. In the two attribution-bearing entailment conditions, the bare premise classifies 0/59 and 0/33 examples as ENTAILED, while the labelled premise classifies 59/59 and 33/33 as ENTAILED. These 92 examples account for 92 of the 100 labelled-only correct predictions. In the attribution-bearing negated condition, seven additional examples become correctly classified (48/59 to 55/59); one further gain occurs in the other-provision condition (54/59 to 55/59). Thus the complete gain decomposition is 92 + 7 + 1 = 100. This accuracy accounting does not imply an absence of severity-relevant regressions: among examples whose expected label is CONTRADICTED, false ENTAILED predictions increase from 2 under bare framing to 5 under labelled framing (2 to 1 in the un-attributed negated condition, and 0 to 4 in the attributed negated condition).

This pattern is consistent with the narrow mechanism that adding identity text to the premise resolves a mismatch deliberately introduced between the hypothesis and premise. It does not show that this is preferable to removing the attribution from the hypothesis and checking identity separately. The E1/E3 un-attributed conditions are related controls, but the required matched hypothesis-normalisation experiment has not yet been reported as a distinct arm. The increase in false ENTAILED predictions on contradicted examples is a material safety trade-off. The aggregate accuracy and p-values are weighted by the benchmark's chosen condition mix and should not be interpreted as expected performance gains on naturally occurring legal summaries.


### 5.1.1 Visual summary of the primary comparison

![GOLD-01 accuracy and macro-F1 under bare and labelled premise framing](../prototype/results_phase3/figures/02_verifier/F02_gold01_accuracy_macro_f1.png)

**Fig. 2** Controlled GOLD-01 performance (n = 420). Benchmark labels are mechanically constructed and do not represent lawyer-validated accuracy

![GOLD-01 confusion matrices for bare and labelled premises](../prototype/results_phase3/figures/02_verifier/F04_gold01_confusion_matrices.png)

**Fig. 3** Confusion matrices for the three benchmark classes under bare-premise (left) and statutory-identity-labelled (right) conditions

### 5.2 RQ2: Natural-data evidence coverage

On the 209-claim paired natural-data set, the 59-record evidence pool matches 132 claims (63.16%), while the 136-record pool matches 147 claims (70.33%). The expanded pool therefore adds 15 matched claims, with zero previously matched claims lost. The saved paired table records 132 matches in both arms, 62 claims with no evidence in either arm, and 15 additional matches under the expanded pool, with no losses. The 15 newly matched claims received 14 NOT_ENOUGH_INFORMATION and one CONTRADICTED verdict; none was classified ENTAILED. The 209 claims are nested within 50 case summaries, and the expanded pool is a near-superset of the original pool. Accordingly, the previously reported unclustered McNemar p-value (0.00030) is retained only as a reproduction of the historical binary set-inclusion analysis, not as confirmatory evidence of downstream verification benefit. The 15 gains represent 19.5% of the 77 claims that were unmatched under the original pool. The 50-case sample was selected using matchability against the old pool, limiting generalisation. Fig. 4 visualizes the paired coverage counts.

![Paired natural-data evidence coverage with 59-record and 136-record pools](../prototype/results_phase3/figures/03_evidence_retrieval/F06_evidence_coverage_209_paired.png)

**Fig. 4** Evidence coverage on the paired 209-claim set: (a) match rate for the 59- and 136-record pools; (b) paired per-claim outcomes. Coverage is evidence availability, not correctness or verifier accuracy

This is an increase in evidence availability within the evaluated case set. It does not show that the matched text is legally applicable, that the generated claim is true, or that the verifier's decisions are accurate. In the expanded-pool arm, 131 of 147 evidence-matched claims (89.1%) were classified as NOT_ENOUGH_INFORMATION, 13 as ENTAILED, and 3 as CONTRADICTED. The 62 unmatched claims were NO_EVIDENCE. This high abstention rate is operationally important, but without labels it cannot be judged as appropriate or erroneous. The natural-data result is therefore reported as evidence availability and unlabelled verdict distribution only.

### 5.3 RQ3: Supporting component results

**Parser.** In a 30-document reparse comparison, six documents gained claims with usable evidence, 24 were unchanged, and none worsened. The exact two-sided sign test gives p = 0.03125. This result is bounded by the historical nature of the pre-fix parser comparison: the old parser source was not independently re-executed during the final reproducibility pass.

**Retrieval.** On 21 expected matches and nine adversarial near-matches, Jaccard matching accepted 19/21 expected matches and correctly rejected 9/9 near-matches. BM25 accepted 21/21 expected matches but rejected only 3/9 near-matches; sentence embeddings accepted 21/21 but rejected only 2/9. Jaccard was retained for production because of its better observed rejection behavior on this small, specific adversarial set. These results do not establish that Jaccard is generally superior to BM25 or embedding retrieval.

**Correction and safety.** Across 132 recorded correction attempts, no unsafe correction was shipped within the tested categories. The cumulative natural-data history records one shipped correction in 56 attempts; the project-wide 132-attempt denominator combines historical and fresh natural/synthetic attempts and is a safety roll-up, not a natural-data success rate. In a targeted natural-data replay, one correction was accepted; other attempts were rejected by scope or re-verification gates. In a paired replay of ten triggered cases, both legacy and assertion-aware correction shipped zero corrections. Thus, assertion-aware correction did not demonstrate a higher shipping rate in that evaluation. The zero-unsafe observation is bounded to the tested attempts and safety categories; it is not a formal guarantee.

**Reproducibility.** The final reproducibility matrix records 205 component/regression tests reproduced on CPU and GPU, and the 209-claim paired evidence experiment reproduced through both CPU and GPU stages. GOLD-01 and GOLD-02 were reproduced on CPU. Some historical results remain unrecoverable or historical-only, including the cumulative 1/56 correction roll-up and a narrow re-verification result with insufficient raw per-case data. These exceptions are retained rather than reconstructed speculatively. The reported 205 tests are the reproduced suite count; a separate component matrix contains 289 checks whose groups overlap and must not be described as 289 independent tests.

## 6. Discussion

### 6.1 Why statutory identity matters to the verifier premise

The controlled result suggests that premise construction is not a neutral preprocessing choice when a hypothesis contains a statutory citation. If the hypothesis identifies a provision by Act and number, but the premise omits those identifiers, the NLI model is asked to infer a relationship across differently contextualized strings. Prefixing the premise with the matched typed identity reduces that representational mismatch.

The result is strongest as a demonstration of a specific failure mode and intervention. It does not show that all legal NLI errors arise from missing statutory identity, nor that identity labels can compensate for incorrect retrieval. If the underlying Act or provision match is wrong, adding its identity may reinforce an incorrect premise. Typed matching and evidence provenance therefore remain essential parts of the pipeline.

### 6.2 Evidence coverage is a distinct system property

The natural-data experiment indicates that expanding the evidence pool can make more claims matchable. This is operationally useful, but evidence availability and evidence correctness are different properties. A retrieved record may be outdated, inapplicable, or otherwise unsuitable for the claim. The absence of independent labels prevents an accuracy interpretation. Future work should evaluate evidence relevance and historical applicability against judgment texts and dates, with independent legal review.

### 6.3 Correction is guarded, but not yet effective at scale

The correction pipeline is deliberately conservative. Its safety gates reject edits that exceed scope or fail re-verification. The observed zero unsafe shipments is encouraging within the tested set, but the low number of accepted natural-data corrections and the null paired result for assertion-aware correction show that the system has not demonstrated reliable correction at scale. The correct interpretation is that the prototype contains fail-closed safeguards, not that it autonomously fixes legal errors.

### 6.4 Generalization and alternative explanations

GOLD-01 is a controlled, mechanically constructed benchmark with 59 source-provision clusters. The paired design controls the verifier, statutory text, and examples, but the benchmark's attribution-bearing conditions are intentionally constructed to expose the tested mismatch. A further negative-control experiment would strengthen causal interpretation by comparing correct identity, incorrect identity, and identity-only premises. Such an experiment is not reported as completed in this paper.

The natural-data evidence-coverage experiment is based on 50 generated case summaries and one bounded evidence corpus. The natural-data premise-framing replay is not treated as confirmatory evidence here: it used full-sentence hypotheses rather than the later production narrow-primary-hypothesis configuration, includes repeated case IDs across batches, and has bundled-sentence dependencies. Its observed verdict shifts are therefore qualitative and exploratory, not a confirmatory natural-data validation of the GOLD-01 effect.

### 6.5 Practical implications

For systems that verify citation-bearing claims against retrieved statutes, the identity of the provision should be represented explicitly and checked independently of semantic similarity. Provision type, Act identity, and provision number should be treated as structured constraints. An NLI score should remain one signal in a pipeline that preserves evidence provenance, abstains when evidence is unavailable, and rejects unverified corrections.

## 7. Limitations and Threats to Validity

1. **Constructed benchmark labels.** GOLD-01 labels are deterministically generated from construction rules, not independently annotated by lawyers. The benchmark supports a controlled mechanism test, not a legal-correctness claim.
2. **Limited source clusters.** The 420 examples derive from 59 source-provision clusters. Cluster-aware inference is reported, but the number and diversity of source provisions remain limited.
3. **No lawyer-validated gold standard for the primary experiments.** Natural-data claims have no independent correctness labels. The evidence-coverage result cannot be interpreted as accuracy or legal validity.
4. **Bounded evidence corpus.** The production evidence pool contains 136 usable statutory records. Results do not establish comprehensive coverage of Indian legislation, amendments, repeals, or historical versions.
5. **Retrieval identity errors remain possible.** Premise labelling depends on the correctness of the upstream Act/provision match. A wrong match can produce a confidently miscontextualized premise.
6. **Model revision pinning.** Exact weight revisions for the original production Qwen2.5 and DeBERTa models were not pinned in the original production loading code. This weakens exact environment reconstruction and should be addressed through a documented rerun or retained as an explicit limitation. The Python cluster-statistics companion script was executed in GitHub Actions and reproduced the reported point estimates, both cluster-bootstrap confidence intervals, and the cluster sign-flip p-value from the saved paired predictions; execution details are recorded in the reproduction-check report.
7. **Correction sample size and effectiveness.** Natural correction acceptance is rare; the paired assertion-aware replay shipped no corrections in either arm. Zero unsafe shipments applies only to tested attempts and categories.
8. **Parser limitations.** Some bundled statutory references cannot be narrowed reliably to individual assertions. The natural-data premise-framing replay also repeats full sentences across provision-specific claim records for some bundled sentences.
9. **No comprehensive external validation.** No independent cross-corpus, cross-jurisdiction, or prospective evaluation has been performed.
10. **No formal safety guarantee.** The system has not undergone a comprehensive independently designed red-team evaluation covering all possible legal hallucination and semantic-preservation failures.

## 8. Conclusion

This study evaluates statutory-identity-aware premise framing in an NLI-based pipeline for checking citation-bearing claims in AI-generated Indian legal summaries. On a controlled 420-example benchmark, adding provision type, number, and Act identity to the verifier premise substantially improved classification relative to a bare statutory-text premise. In a separate paired natural-data experiment, expanding the evidence pool from 59 to 136 records increased evidence coverage from 63.16% to 70.33%. These findings support explicit statutory identity as a useful premise-construction intervention and evidence-pool expansion as a means of increasing match availability in the evaluated corpus.

The findings do not establish legal correctness, lawyer validation, broad generalization, or reliable autonomous correction. The proposed system should therefore be understood as a research prototype for statutory-grounding verification with bounded empirical support and explicit fail-closed safeguards. Future work should add negative-control identity experiments, pin all model revisions, evaluate against independently reviewed claims linked to judgment texts and dates, and test on external statutory and case corpora.

## Data, Code, and Reproducibility Statement

The implementation and experiment artifacts are maintained in a public code repository. To preserve double-anonymous review, the repository URL and author-identifying metadata are withheld from this manuscript. An author-anonymized supplementary archive is supplied as Online Resource 1; it contains the controlled benchmark fixture, frozen bare and labelled predictions, per-condition metrics, scripts to reproduce the GOLD-01 cluster statistics and paired 209-claim evidence-coverage result, and the paired natural-data records and coverage metrics. The archive reproduces the reported GOLD-01 point estimates, cluster-bootstrap intervals, and sign-flip p-value, but does not contain model weights or a complete environment for rerunning the original generation and verifier inference. The canonical Phase-3 results package is located in the source repository; it includes the result narrative, research-claim ledger, limitations, figures, tables, and source maps. The submission architecture figure is rendered with Python/Pillow; the empirical figures are generated by the project's Python-based plotting pipeline. Any public release should preserve the distinction between constructed benchmark labels, natural-data coverage metrics, and provisional annotations.

**Online Resource 1** Author-anonymized supplementary reproducibility archive containing the controlled benchmark fixture, paired predictions, statistical reproduction scripts, and paired natural-data evidence-coverage records

## Statements and Declarations

**Competing interests:** To be completed by the authors and entered in the journal submission system before submission.

**Ethics approval:** Not applicable to the primary experiments reported here, which use a constructed benchmark and generated case-summary outputs rather than recruited human participants. The separate human-review annotation workbook is not part of the primary analyses in this manuscript.

**Consent to participate:** Not applicable to the primary experiments reported here.

**Consent for publication:** Not applicable.

## Ethics and Responsible Use

The proposed system is a research prototype and must not be presented as a substitute for qualified legal advice, legal research, or professional review. No claim of lawyer-validated legal correctness is made. The natural-data experiments use generated summaries and a bounded statutory evidence pool; they do not independently validate case-specific applicability or historical statutory force. Any future human evaluation should document reviewer qualifications, annotation instructions, adjudication, consent or authorization, and data-handling safeguards.

## AI Use Declaration

During preparation of this manuscript, the authors used ChatGPT (OpenAI; GPT-6; accessed 28 November 2026) to assist with manuscript structure and drafting, repository-artifact synthesis, literature discovery and summarization, and preparation of a reproducibility-analysis script. The tool was also used to independently reanalyse saved paired benchmark predictions. It was not used to generate the underlying experimental dataset, model predictions, or canonical empirical figures. AI-generated text, code, and summaries require human verification against primary artifacts and publisher records. The human authors are responsible for checking the accuracy and originality of the manuscript, validating the reported results and references, determining the interpretation and conclusions, and taking full responsibility for the submitted work. The AI system is not an author and bears no authorship responsibility.


## References

- Aoki, Y., Yoshioka, M., & Suzuki, Y. (2022). Data-augmentation method for BERT-based legal textual entailment systems in COLIEE statute law task. *The Review of Socionetwork Strategies, 16*, 175–196. https://doi.org/10.1007/s12626-022-00104-0
- Baek, E., Dai, J., Hasan, H. M. Q., Kim, Y., Gupta, A., Babiker, H. K., Kim, M.-Y., & Goebel, R. (2026). Hybrid legal reasoning approaches for COLIEE 2025. *The Review of Socionetwork Strategies, 20*, 281–311. https://doi.org/10.1007/s12626-026-00208-x
- Chalkidis, I., Jana, A., Hartung, D., Bommarito, M., Androutsopoulos, I., Katz, D., & Aletras, N. (2022). LexGLUE: A benchmark dataset for legal language understanding in English. *Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics*, 4310–4330. https://doi.org/10.18653/v1/2022.acl-long.297
- Choi, J., Honda, U., Watanabe, T., & Inui, K. (2023). Explainable natural language inference in the legal domain via text generation. *Transactions of the Japanese Society for Artificial Intelligence, 38*(3), C-MB6_1–11. https://doi.org/10.1527/tjsai.38-3_C-MB6
- Dahl, M., Magesh, V., Suzgun, M., & Ho, D. E. (2024). Large legal fictions: Profiling legal hallucinations in large language models. *Journal of Legal Analysis, 16*(1), 64–93. https://doi.org/10.1093/jla/laae003
- Guha, N., Nyarko, J., Ho, D. E., Ré, C., Chilton, A., et al. (2023). LegalBench: A collaboratively built benchmark for measuring legal reasoning in large language models. *Advances in Neural Information Processing Systems, 36*. https://doi.org/10.52202/075280-1915
- Gurusamy, B. M., Sathwik, N., Balaji, T., et al. (2026). RAG-LegalAssist: A retrieval-augmented framework with adaptive hybrid legal chunking for high-precision legal retrieval. *Scientific Reports* (article in press). https://doi.org/10.1038/s41598-026-78710-z
- He, P., Gao, J., & Chen, W. (2021). DeBERTaV3: Improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing. *International Conference on Learning Representations*. https://arxiv.org/abs/2111.09543
- Kanumuri, H. V., Pradyun, J., Moganty, S., Bhardwaj, R. R., & Goyal, N. (2026). LegalAssist: A temporally aware retrieval-augmented generation system for searching Indian court judgments. *Engineering Proceedings, 143*(1), 86. https://doi.org/10.3390/engproc2026143086
- Kim, M.-Y., Rabelo, J., & Goebel, R. (2019). Statute law information retrieval and entailment. In *Proceedings of the Seventeenth International Conference on Artificial Intelligence and Law* (pp. 283–289). ACM. https://doi.org/10.1145/3322640.3326742
- Kim, M.-Y., Rabelo, J., Okeke, K., & Goebel, R. (2022). Legal information retrieval and entailment based on BM25, transformer and semantic thesaurus methods. *The Review of Socionetwork Strategies, 16*, 157–174. https://doi.org/10.1007/s12626-022-00103-1
- Magesh, V., Surani, F., Dahl, M., Suzgun, M., Manning, C. D., & Ho, D. E. (2025). Hallucination-free? Assessing the reliability of leading AI legal research tools. *Journal of Empirical Legal Studies, 22*(2), 216–242. https://doi.org/10.1111/jels.12413
- Narzary, Mwnthai, Singh, P. K., & Brahma, M. (2025). Legal NLP in India: A comprehensive survey of tasks, challenges, and future directions. *AI & Society, 40*(8), 6697–6726. https://doi.org/10.1007/s00146-025-02373-z
- Nigam, S. K., Mishra, S. K., Shallum, N., Ghosh, K., & Bhattacharya, A. (2026). AILQA: Evaluating AI-driven legal question answering systems for the Indian legal system. *Artificial Intelligence and Law*. https://doi.org/10.1007/s10506-026-09537-2
- Qwen Team. (2024). Qwen2.5 technical report. arXiv:2412.15115. https://arxiv.org/abs/2412.15115
- Thorne, J., Vlachos, A., Christodoulopoulos, C., & Mittal, A. (2018). FEVER: A large-scale dataset for fact extraction and verification. *Proceedings of NAACL-HLT 2018*, 809–819. https://doi.org/10.18653/v1/N18-1074
- Williams, A., Nangia, N., & Bowman, S. R. (2018). A broad-coverage challenge corpus for sentence understanding through inference. *Proceedings of NAACL-HLT 2018*, 1112–1122. https://doi.org/10.18653/v1/N18-1101

