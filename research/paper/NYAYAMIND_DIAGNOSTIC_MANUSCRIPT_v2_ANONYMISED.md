# Where Does Statutory Identity Enter NLI-Based Verification of Legal Claims? A Controlled Diagnostic with Two NLI Models

*Anonymised manuscript for double-blind review. Author details, funding and declarations are in the separate title page.*

---

## Abstract

Natural language inference (NLI) models are increasingly used to check whether claims in AI-generated legal text are supported by the provisions they cite. We ask where a provision's identity enters this check. We built 151 citation-bearing claims from 59 provisions of Indian statutes and paired them across eight conditions, giving 968 premise–hypothesis pairs. These were evaluated with two off-the-shelf NLI cross-encoders, DeBERTa-v3-base and RoBERTa-large, each pinned to a fixed checkpoint revision. Prefixing the evidence with its provision identity raised DeBERTa's accuracy from 48/151 to 147/151. Removing the citation from the claim instead gave the same outcome on every item. For RoBERTa, the labelled premise was slightly worse than citation removal (140/151 vs 142/151). When the evidence was labelled with a different provision, the models blocked entailment in 176/180 and 178/180 pairs. However, they labelled 171/180 and 175/180 of these pairs as contradictions rather than as insufficient evidence. Changing only the provision type (Section versus Article) was largely ignored: 58/92 and 90/92 such pairs were labelled as entailed. Identity metadata alone rarely produced entailment (0/92 and 1/92). These patterns held at every decision threshold we tested. Statutory identity therefore acted through surface alignment between claim and evidence rather than as a checked attribute. We recommend checking provision identity deterministically before NLI and keeping identity mismatches out of contradiction-triggered correction. Labels are constructed, not expert-annotated.

**Keywords:** legal NLP · natural language inference · claim verification · citation verification · statutory provisions · hallucination

---

## 1 Introduction

Large language models (LLMs) produce fluent legal text that is not always faithful to its sources. Studies of general-purpose and commercial legal tools in the United States report frequent hallucinated or misgrounded legal content (Dahl et al. 2024; Magesh et al. 2025). Magesh et al. distinguish answers that are wrong from answers that cite an authority which does not support the stated proposition. In the Indian setting, Deroy et al. (2023) examined abstractive and LLM-generated summaries of Indian court judgments and found hallucinated statutes and courts among the errors.

A common response is to verify each generated claim against an authoritative source. NLI models are a natural tool for this. Given a premise (the evidence) and a hypothesis (the claim), a three-way NLI classifier returns *entailment*, *contradiction* or *neutral* (here, *not enough information*, NEI). Systems built on this idea now exist for Indian legal text (Kanumuri et al. 2026). In fact verification more broadly, prefixing an evidence sentence with the title of its source page is an established technique (Malon 2018).

Legal claims add a complication. A statement such as "According to Section 302 of the Indian Penal Code, whoever commits murder shall be punished with death or imprisonment for life" asserts two things: a proposition, and the identity of the provision that supports it. A verifier can fail on either. It may accept a correct proposition attached to the wrong provision, or reject a correct claim because its citation does not appear in the evidence text. Where the identity enters the check therefore matters: in the claim, in the evidence, in both, or not at all.

This study began as an evaluation of a research prototype that generates summaries of Indian judgments, verifies their statutory claims with an NLI model and selectively corrects flagged claims. On a controlled benchmark of 420 items, prefixing the evidence with its provision identity (a *labelled premise*) raised the verifier's accuracy from 308/420 (0.733) to 408/420 (0.971). We initially read this as evidence that labelled premises improve legal claim verification. An internal adversarial review pointed out a confound. Most of the gain came from items whose hypothesis contained a citation that the unlabelled evidence never mentioned. The present study was designed to resolve that confound.

We ask four questions:

1. Is the gain from labelling the evidence different from the gain obtained by removing the citation from the claim?
2. When the evidence is labelled with the *wrong* provision, does the verifier still entail the claim, and if not, how does it label it?
3. Is the verifier sensitive to the *type* of provision (Section versus Article)?
4. Can identity metadata alone, without statutory text, produce entailment?

Our contributions are:

- **(C1)** A paired decomposition, on two NLI models, showing that the labelled-premise gain is reproduced in full by removing the citation from the hypothesis. The original 0.733 → 0.971 result is therefore an identity-alignment effect, not added verification ability.
- **(C2)** Wrong-provision controls showing that both models detect a mismatched provision number or Act but label it as a contradiction rather than as insufficient evidence. This is consistent with known reference-determinacy failures of NLI models (Chen et al. 2025), and it has a specific consequence for pipelines that route contradictions to automatic correction.
- **(C3)** A synthetic stress test showing that a change of provision type alone is largely ignored.
- **(C4)** An identity-only control showing that identity metadata alone does not act as a shortcut to entailment. All four results hold across decision thresholds from arg-max to 0.90.
- **(C5)** Design recommendations for statutory claim verification, and a reproducibility package containing pinned model revisions, per-example predictions, the analysis script and artifact hashes.

The labels in our benchmark are constructed deterministically from statute text. They are not lawyer-annotated, and none of our results speak to the legal correctness of any generated summary.

---

## 2 Related Work

### 2.1 NLI for evidence-based verification and its shortcuts

The FEVER shared task framed fact verification as retrieving evidence from Wikipedia and classifying claims as supported, refuted or not-enough-info (Thorne et al. 2018). NLI models trained on MultiNLI (Williams et al. 2018), and later on adversarial data such as ANLI (Nie et al. 2020), became standard components of such systems. Malon (2018) prefixed each evidence sentence with the title of its Wikipedia page so that the model could resolve references such as pronouns, and reported accuracy gains from doing so. Our labelled premise is the statutory analogue of that technique. We do not claim it as a new intervention. Our contribution is to explain why it helps in this setting.

NLI datasets are usually built so that the premise and hypothesis refer to the same situation. Chen et al. (2025) call this *reference determinacy*. They show that when it does not hold, as is common with retrieved evidence, both fine-tuned NLI models and prompted LLMs fail to detect the context mismatch, producing more than 80% false contradictions and more than 50% false entailments. Our wrong-provision controls (Section 4.2) are a statutory instance of reference mismatch.

NLI models are also known to rely on shallow cues. Hypothesis-only models perform well above chance on standard benchmarks (Gururangan et al. 2018; Poliak et al. 2018), and claim-only models do the same in fact verification (Schuster et al. 2019). Models exploit lexical overlap (McCoy et al. 2019) and are fragile under negation (Naik et al. 2018; Hossain et al. 2020). Our identity-only control is a premise-side counterpart of the hypothesis-only baselines. Our provision-type control probes the overlap heuristic: changing a single type word in an otherwise identical pair.

### 2.2 Legal entailment over statutes

The COLIEE competition has included statute-law retrieval and entailment tasks for many years (Kim et al. 2019, 2022, 2024; Aoki et al. 2022; Goebel et al. 2026; Baek et al. 2026). In the statute entailment task, the relevant Civil Code articles are supplied, and the answer is binary (yes/no). Provision identity is therefore settled before entailment, and there is no not-enough-information class. Choi et al. (2023) show that legal NLI is difficult for general NLI models because of long premises, several rules within one premise and abstraction gaps. Work in this tradition does not test what a verifier does when it is given the wrong provision, which is the subject of this paper.

### 2.3 Citation hallucination and citation verification in legal AI

Benchmarks for legal citation hallucination have mostly targeted case-law citations and LLM-based judges. Demir and Canbaz (2026) build a claim-level benchmark from court parentheticals with Supported, Refuted and Not Found labels. Liu et al. (2026) propose a taxonomy of citation hallucination types, and Chen et al. (2026) evaluate citation reliability across many case-citation tasks. For statutes, Alrajeh (2026) probes LLMs with false premises that pair a real article number with the wrong subject. Recent workshop papers examine the robustness of LLM citation verifiers (Shah et al. 2026), whether models actually use the authority they cite (Sadhu et al. 2026), and verify-then-correct pipelines for legal question answering (Chi et al. 2026). Several of these works are 2026 preprints and have not yet been peer reviewed.

### 2.4 Indian legal NLP

Indian legal NLP now has shared benchmarks, including statute identification as a task (Joshi et al. 2024), as well as studies of LLMs for statute prediction (Vats et al. 2023) and surveys of the field (Narzary et al. 2025). These tasks ask *which* provision applies. We ask instead whether a verifier notices when a claim's provision and the evidence's provision differ. The closest deployed system we found is LegalAssist (Kanumuri et al. 2026), a retrieval-augmented system for Indian court judgments. It checks whether claims are supported by cited judgments using a DeBERTa-v3 model trained on MNLI, FEVER and ANLI (the paper does not give a checkpoint identifier). It also uses a rule-based layer that maps a curated subset of older criminal-law provisions to their successors. Our results concern the same verifier family.

### 2.5 Positioning

Prior systems have added source titles to NLI premises (Malon 2018), and NLI models are known to treat mismatched referents as contradictions (Chen et al. 2025). COLIEE separates retrieval from entailment, so its entailment task does not test wrong-provision premises. We are not aware of a controlled study of where statutory identity enters an NLI-based verifier for citation-bearing claims. Our literature search was targeted rather than systematic, and we word this claim accordingly.

---

## 3 Setting: The Verification Step of the Prototype

The prototype generates summaries of Indian judgments with Qwen2.5-7B-Instruct (Qwen Team 2024), extracts claims that cite a statutory provision, and verifies each claim against stored statute text. Evidence lookup is deterministic and keyed on the citation. It first tries an exact match on the normalised Act, provision type and provision number, and then a fuzzy fallback on Act-name tokens. If nothing matches, the claim receives a separate NO_EVIDENCE outcome. The verifier is an NLI cross-encoder whose top label is accepted only if its probability is at least 0.70. Otherwise the outcome is NEI with a low-confidence flag.

Three pipeline rules matter for this paper:

1. A claim becomes eligible for automatic correction if it is labelled CONTRADICTED, or NEI because of low confidence. High-confidence NEI and NO_EVIDENCE never trigger correction.
2. CONTRADICTED claims that contain a negation marker are excluded, a safeguard against known NLI negation errors. Only the first eligible claim in a summary is corrected.
3. The corrector is instructed to rewrite only the flagged sentence so that it agrees with the statute text, and to preserve the sentence's citation identity while changing "only the unsupported or contradicted legal fact".

This paper evaluates only the verification step (Figure 1). We make no claims about the effectiveness or safety of the correction step.

![Figure 1](figures/Fig1_architecture.png)

**Figure 1.** The verify-and-correct prototype and the step studied in this paper. Evidence is looked up by the claim's citation; the NLI verifier's verdict decides whether a claim is left unchanged or sent to the corrector, which keeps the citation and rewrites the claim's content. The dashed path shows the alternative, content-based retrieval, used by other systems: there, evidence is labelled with its own identity, which can differ from the claim's citation (conditions 5–6).

Because evidence lookup is keyed on the citation, the identity in a labelled premise always agrees with the claim's citation in the prototype's exact-match path. The wrong-label situation studied in Section 4.2 arises instead in pipelines that retrieve evidence by content (for example, dense or lexical retrieval over statute text) and then label the evidence with its own identity. In the prototype it can arise only through the fuzzy Act-name fallback. We return to this in Section 7.

Much of the stored text for the Indian Penal Code, the Code of Criminal Procedure and the Indian Evidence Act predates their replacement by the Bharatiya Nyaya Sanhita, the Bharatiya Nagarik Suraksha Sanhita and the Bharatiya Sakshya Adhiniyam, which came into force on 1 July 2024. This affects the legal validity of any downstream use, but not the NLI diagnostic itself, which concerns only the relation between a given text and a given claim.

---

## 4 Benchmark and Controls

### 4.1 Source benchmark (GOLD-01)

GOLD-01 contains 420 premise–hypothesis items constructed from 59 statutory provisions drawn from ten instruments (Table 1).

**Table 1.** Statutory provisions in GOLD-01, by instrument.

| Instrument | Provisions |
|---|---|
| Indian Penal Code | 20 |
| Constitution of India | 16 |
| Code of Criminal Procedure | 6 |
| Land Acquisition Act | 5 |
| Income Tax Act | 3 |
| Industrial Disputes Act | 3 |
| Indian Evidence Act | 2 |
| Code of Civil Procedure | 2 |
| Negotiable Instruments Act | 1 |
| Arms Act | 1 |

Of the 59 provisions, 43 are Sections and 16 are Articles.

All 59 provision texts were obtained from IndianKanoon.org; the official India Code portal was not reachable programmatically. Each text was re-fetched and checked manually against the source. Four were captured verbatim from the full provision page, and 55 from search-result snippets. Of the 59 stored texts, 25 match the source wording exactly and 34 match in meaning but not in exact wording. In this paper, "verbatim" items are therefore verbatim with respect to the *stored* text, not the official text. This does not affect the diagnostic, which concerns the relation between a given premise and a given hypothesis, but it means the premises should not be read as authoritative statute text.

Labels are assigned deterministically by the construction rule of each condition. **They are not expert annotations.** GOLD-01 has eight item types. The three that carry a citation in the hypothesis are the subject of this study:

- **E2 – verbatim, attributed** (59 items, expected ENTAILED). The hypothesis restates the provision after an attribution phrase, "According to ⟨Type⟩ ⟨Number⟩ of ⟨Act⟩, …".
- **E4 – paraphrase, attributed** (33 items, expected ENTAILED). As E2, but the text is a paraphrase.
- **C2 – negated, attributed** (59 items, expected CONTRADICTED). As E2, but the proposition is negated.

Together these give 151 attributed source items. Each has an unattributed twin in GOLD-01 (E1, E3 and C1 respectively).

### 4.2 Eight paired conditions

Table 2 lists the conditions, and Figure 2 shows their structure. Conditions 1–4 apply to all 151 items and keep the original label. Conditions 5–8 apply only to the 92 items expected to be ENTAILED. Their expected label is NEI, because the evidence, as labelled, concerns a different provision (or is not evidence at all) and so cannot establish the claim. We do not label these items CONTRADICTED, because the statutory text does not contradict the claim.

**Table 2.** Experimental conditions. The example uses Article 12 of the Constitution of India; text is truncated.

| # | Condition | Premise | Hypothesis | n | Expected |
|---|---|---|---|---|---|
| 1 | bare / original | statute text | "According to Article 12 of Constitution of India, in this part, …" | 151 | original |
| 2 | bare / citation removed | statute text | "In this part, …" | 151 | original |
| 3 | labelled / original | "Article 12 of Constitution of India: In this part, …" | as 1 | 151 | original |
| 4 | labelled / citation removed | as 3 | as 2 | 151 | original |
| 5 | wrong number, same Act | "Article 31 of Constitution of India: ⟨text of Art. 12⟩" | as 1 | 88 | NEI |
| 6 | wrong Act | real provision of a different Act, with its own type | as 1 | 92 | NEI |
| 7 | impossible type (synthetic) | "Section 12 of Constitution of India: ⟨text⟩" | as 1 | 92 | NEI |
| 8 | identity only | "Article 12 of Constitution of India" | as 1 | 92 | NEI |
| | **Total** | | | **968** | |

The substitute identities in conditions 5 and 6 are real provisions from the 59-provision pool. They are chosen by a seeded SHA-256 draw (seed 42), so they are stable across Python versions. Four condition-5 items were omitted because their Act (the Arms Act and the Negotiable Instruments Act) has only one provision in the pool, giving 88 rather than 92. Condition 7 keeps the Act and number and swaps the type word, producing identities that do not exist, such as a "Section" of the Constitution. We therefore treat it as a synthetic stress test.

![Figure 2](figures/Fig2_design.png)

**Figure 2.** Design of the eight conditions. (a) Conditions 1–4 cross premise framing (bare or labelled with the provision identity) with hypothesis form (citation kept or removed), so the identity appears in the hypothesis only, in neither, in both, or in the premise only. (b) Conditions 5–8 keep the citation-bearing hypothesis and corrupt or isolate the identity in the premise. Example text from Article 12 of the Constitution of India, truncated.

### 4.3 Construction checks

Citation removal deletes exactly the attribution prefix and restores sentence-initial capitalisation. For all 151 items, the hypothesis in condition 2 is byte-identical to the hypothesis of its unattributed GOLD-01 twin. This confirms that removal changes nothing but the citation. The construction code has unit tests for the normaliser, the substitution rules and the expected labels, and a test that the constructed rows equal a committed 968-row file.

### 4.4 Data-quality audit and sensitivity analysis

While building the controls, we found that the negation template sometimes produced malformed hypotheses. Examples are double negation ("No person who is arrested shall not be detained …") and fragments after "It is not the case that". An audit flagged 22 GOLD-01 items from 11 provisions, which yield 66 rows across the derived conditions. The audit was completed and committed before the results analysed here were inspected. No labels or texts were changed. We report all results on the full set and, as a pre-specified sensitivity analysis, with flagged rows excluded. The exclusion reduces conditions 1–4 from 151 to 140 items and does not affect conditions 5–8.

### 4.5 Design timeline

For transparency we record the order of events:

- Conditions 1–4, 7 and 8 had been scored once before, in earlier runs of the same inputs. The authors report that those predictions were not inspected before the design decisions described here. Because that cannot be independently verified, we treat those conditions as re-runs.
- Conditions 5 and 6 were redesigned and frozen before any of their results existed.
- The negation-audit rule was written after the earlier runs existed.
- The RoBERTa replication (Section 5.1) was added after the DeBERTa results had been inspected. It used the same frozen inputs and analysis, and we report it as a replication rather than as a pre-registered test.

---

## 5 Models and Analysis

### 5.1 Models

We evaluate two off-the-shelf NLI cross-encoders, without fine-tuning:

- **DeBERTa-v3-base**, fine-tuned on MNLI, FEVER-NLI and ANLI (`MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli`, revision `6f5cf0a2b59cabb106aca4c287eed12e357e90eb`; He et al. 2023; Laurer et al. 2024). This is the verifier used in the prototype.
- **RoBERTa-large**, fine-tuned on MNLI (`FacebookAI/roberta-large-mnli`, revision `2a8f12d27941090092df78e4ba6f0928eb5eac98`; Liu et al. 2019; Williams et al. 2018).

Inference ran on CPU with Python 3.11, PyTorch 2.2.2 and Transformers 4.40.2, with a maximum sequence length of 512 tokens. The label order was read from each model's configuration, because the two models order their labels differently. We apply the prototype's decision rule: the top label is accepted if its probability is at least 0.70, and otherwise the output is NEI. Where it differs materially, we also report the arg-max label.

The RoBERTa run verified after loading that the model and tokenizer resolved to the pinned revision. A repeat DeBERTa run with the same check matched the DeBERTa run of record on all 968 rows, with identical labels and a maximum probability difference of 4.9 × 10⁻⁶.

### 5.2 Metrics and uncertainty

For each condition we report:

- accuracy against the construction label;
- the full confusion counts;
- the number of false ENTAILED predictions, the most safety-relevant error because it accepts an unsupported claim.

For conditions 1–4 we also report paired transitions between conditions on the same item, both in correctness and in predicted label.

Items derived from the same provision are not independent. We therefore compute 95% confidence intervals by cluster bootstrap over provisions: 59 clusters, 10,000 resamples, seed 20261201, percentile intervals. The same resampled cluster sets are used for every condition, so conditions with identical per-item outcomes receive identical intervals. For paired correctness differences we report the exact McNemar test. To check that the findings do not depend on the 0.70 decision threshold, we re-apply the decision rule to the saved class probabilities at the arg-max rule and at thresholds of 0.50, 0.70 and 0.90. No new inference is needed for this. Where a comparison is fixed by the construction, we report counts rather than significance tests. One analysis script, included in Online Resource 1, reproduces every interval and paired statistic in Section 6 from the per-example prediction files. The interval in Section 5.3 comes from the original GOLD-01 cluster-statistics script, which uses its own seed and number of resamples.

### 5.3 Reproducing the original result

Before running the controls, we re-ran the full GOLD-01 bare-versus-labelled evaluation with the pinned DeBERTa revision: 420 items under two framings, 840 predictions. All 840 previously saved predictions were reproduced with no label changes, and the largest probability difference was 6.4 × 10⁻⁶. A provision-level cluster analysis of these predictions gave an accuracy difference of 0.234 between framings, with 95% CI [0.218, 0.251].

Figure 3 shows where that difference came from. Of the 100 items fixed by the labelled premise, 59 + 33 = 92 are the verbatim and paraphrased entailment items whose hypotheses carry a citation (E2, E4). These went from 0 correct to all correct. Seven more are attributed contradiction items (C2: 48 → 55 of 59), and one is an other-provision item (N1: 54 → 55 of 59). On the unattributed twins of the attributed items (E1, E3, C1), both framings get exactly the same items right. Only one predicted label differs: a negation-flagged C1 item (Article 21), which is ENTAILED under the bare premise and NEI under the labelled one, and is wrong either way. The gain is therefore confined to items in which the hypothesis names a provision that the bare premise does not. Section 6 tests what that implies.

![Figure 3](figures/Fig3_gold01_by_item_type.png)

**Figure 3.** The original GOLD-01 result by item type (DeBERTa, pinned revision; 420 items). Each pair of bars gives accuracy with the bare and the labelled premise; labels give correct/n. Shaded rows are the attributed types, whose hypotheses carry a citation. The overall gain, from 308 to 408 correct, comes almost entirely from E2 and E4.

### 5.4 Use of generative AI

An AI assistant (Claude, Anthropic) was used throughout this study:

- reviewing and debugging the experiment code;
- auditing the construction of the controls;
- independently recomputing the reported statistics from the prediction files;
- searching for and checking references;
- drafting manuscript text.

All experiments were run with the code and configurations described above, and every reported number was checked against the saved prediction files. The authors take full responsibility for the content.

---

## 6 Results

Figure 4 summarises the predicted labels for every condition and both models. Tables 3 and 4 give the exact counts.

![Figure 4](figures/Fig4_predicted_labels.png)

**Figure 4.** Predicted labels by condition for DeBERTa-v3-base (left) and RoBERTa-large (right), at the 0.70 decision threshold. Each bar shows the share of pairs given each label; numbers inside segments are counts (segments under 8% are unlabelled). The dashed line separates conditions 1–4, whose items are expected ENTAILED (92) or CONTRADICTED (59), from conditions 5–8, where every item is expected NEI.

### 6.1 The labelled-premise gain equals citation removal

**Table 3.** Conditions 1–4 (n = 151; 92 expected ENTAILED, 59 expected CONTRADICTED). Accuracy = correct/151, with the provision-cluster bootstrap 95% CI. FE = false ENTAILED on expected-CONTRADICTED items.

| Condition | DeBERTa correct | DeBERTa acc. [95% CI] | DeBERTa FE | RoBERTa correct | RoBERTa acc. [95% CI] | RoBERTa FE |
|---|---|---|---|---|---|---|
| 1 bare / original | 48 | 0.318 [0.275, 0.359] | 0 | 50 | 0.331 [0.290, 0.372] | 0 |
| 2 bare / citation removed | 147 | 0.974 [0.947, 0.994] | 2 | 142 | 0.940 [0.902, 0.974] | 9 |
| 3 labelled / original | 147 | 0.974 [0.947, 0.994] | 4 | 140 | 0.927 [0.882, 0.967] | 9 |
| 4 labelled / citation removed | 147 | 0.974 [0.947, 0.994] | 1 | 142 | 0.940 [0.902, 0.974] | 9 |

Figure 5 shows the same comparison with its uncertainty.

![Figure 5](figures/Fig5_accuracy_conditions1to4.png)

**Figure 5.** Accuracy in conditions 1–4 for both models, with provision-cluster bootstrap 95% confidence intervals (vertical bars; some are hidden behind the marker). Labels give correct/151. Labelling the premise (3) and removing the citation from the hypothesis (2) give the same accuracy for DeBERTa; for RoBERTa, labelling is two items worse.

With a bare premise and the original citation-bearing hypothesis (condition 1), neither model labelled any of the 92 expected-ENTAILED items as entailed; all 92 were labelled NEI. Labelling the premise (condition 3) fixed:

- **DeBERTa:** 147 − 48 = 99 items.
- **RoBERTa:** 140 − 50 = 90 items.

Removing the citation from the hypothesis while leaving the premise bare (condition 2) fixed:

- **DeBERTa:** the same 99 items.
- **RoBERTa:** 142 − 50 = 92 items.

The key comparison is condition 2 against condition 3 on the same items:

- **DeBERTa:** 147 items were correct under both and 4 were wrong under both. No item was correct under only one condition. Predicted labels were identical on 149 of the 151 items. The two differences were both expected-CONTRADICTED items: NEI under citation removal and ENTAILED under the labelled premise. Both are errors either way, so the change does not affect accuracy, but it does add two false entailments.
- **RoBERTa:** 140 items were correct under both and 9 were wrong under both. Two items were correct only under citation removal; under the labelled premise their label changed from ENTAILED to NEI. No item was correct only under the labelled premise (exact McNemar p = 0.50).

Labelling the premise therefore added nothing that removing the citation did not already provide. Combining labelling with citation removal (condition 4) gave the same accuracy as condition 2 for both models. We conclude that the original GOLD-01 improvement (0.733 → 0.971) is explained by aligning the identity token between premise and hypothesis. It does not show that the verifier uses statutory identity as evidence.

### 6.2 Wrong provisions are detected, but called contradictions

**Table 4.** Conditions 5–8: predicted labels (E = ENTAILED, C = CONTRADICTED, N = NEI). The expected label is NEI throughout.

| Condition | n | DeBERTa E / C / N | RoBERTa E / C / N |
|---|---|---|---|
| 5 wrong number, same Act | 88 | 2 / 86 / 0 | 2 / 86 / 0 |
| 6 wrong Act | 92 | 2 / 85 / 5 | 0 / 89 / 3 |
| 7 impossible type (synthetic) | 92 | 58 / 5 / 29 | 90 / 0 / 2 |
| 8 identity only | 92 | 0 / 2 / 90 | 1 / 1 / 90 |

Conditions 5 and 6 together contain 180 pairs, each with the correct statute text under a wrong provision label. Entailment was blocked in almost every case:

- **DeBERTa:** 180 − (2 + 2) = 176 of 180 pairs were not entailed.
- **RoBERTa:** 180 − (2 + 0) = 178 of 180 pairs were not entailed.

However, the models almost never gave the principled label, NEI:

- **DeBERTa:** 86 + 85 = 171 of 180 pairs were labelled CONTRADICTED. Among these contradiction predictions, the median confidence was 0.997 in condition 5 and 0.988 in condition 6.
- **RoBERTa:** 86 + 89 = 175 of 180 pairs were labelled CONTRADICTED.

For condition 5, the provision-cluster 95% interval for the ENTAILED rate is [0, 0.071] for both models.

These false contradictions are as confident as genuine ones (Figure 6). For DeBERTa, 162 of the 180 wrong-provision pairs (90%) received a contradiction probability of at least 0.90, against 50 of the 59 genuine contradictions in condition 3 (85%). For RoBERTa the figures are 150/180 (83%) and 49/59 (83%). A confidence threshold therefore cannot separate an identity mismatch from a real contradiction.

![Figure 6](figures/Fig6_contradiction_confidence.png)

**Figure 6.** Probability of contradiction for wrong-provision pairs (conditions 5 and 6, n = 180) and for genuine contradictions (expected-CONTRADICTED items in condition 3, n = 59). Each point is one pair; vertical jitter only. Dashed lines mark the 0.70 and 0.90 thresholds.

Both models made the same two condition-5 errors. Section 304 of the Indian Penal Code, labelled as Section 304B, was entailed for both its verbatim and its paraphrased item. The two numbers differ only by a letter suffix, and the two provisions are closely related in subject.

### 6.3 Provision type is largely ignored

Condition 7 kept the Act and number and changed only the type word, for example "Section 12 of Constitution of India" for Article 12. Both models frequently entailed these pairs:

- **DeBERTa:** 58/92 (63%; cluster 95% CI 53–73%) were labelled ENTAILED, across 42 of the 59 provisions. All 29 NEI outcomes in this condition were below-threshold fallbacks rather than confident NEI predictions. Their top class was entailment in 19 cases and contradiction in 10. Under the arg-max rule, 58 + 19 = 77 of 92 pairs (84%) would have been labelled ENTAILED.
- **RoBERTa:** 90/92 (98%; 95% CI 93–100%) were labelled ENTAILED, across 58 of the 59 provisions.

For DeBERTa, the direction of the swap mattered. Section-to-Article swaps were entailed in 49 of 68 cases (72%), against 9 of 24 (38%) for Article-to-Section swaps.

These identities do not exist. A real system would meet this situation only through mis-typed citations, for example an "Article" of the Indian Penal Code in a generated summary. We therefore read the result as evidence that the type word carries little weight, not as an estimate of a real-world error rate.

### 6.4 Identity metadata alone does not produce entailment

When the premise was only the provision identifier, with no statutory text (condition 8), DeBERTa entailed 0/92 pairs and RoBERTa 1/92. Both labelled 90/92 as NEI. We therefore found no evidence that identity metadata on its own acts as a shortcut to entailment.

### 6.5 Sensitivity to malformed negations

Excluding the 11 negation-flagged items per condition (Section 4.4) changed conditions 1–4 as follows:

- **DeBERTa:** conditions 2, 3 and 4 each became 140/140. All four false ENTAILED predictions under the labelled premise came from flagged items.
- **RoBERTa:** false ENTAILED on expected-CONTRADICTED items fell from 9 to 2 in each of conditions 2–4. Accuracy became 138/140 (0.986) under citation removal and 136/140 (0.971) under the labelled premise.

Part of the safety-relevant error in the original benchmark was therefore caused by malformed test items. The remaining RoBERTa errors are consistent with known weaknesses of NLI models under negation (Hossain et al. 2020). Conditions 5–8 contain no negated items and are unaffected.

### 6.6 Sensitivity to the decision threshold

Table 5 and Figure 7 repeat the key comparisons at four decision rules. Every finding holds at every threshold:

- **Labelling never beats citation removal.** Condition 3 is equal to or below condition 2 at all thresholds. At 0.90, DeBERTa gives 142 vs 144 and RoBERTa 138 vs 140.
- **Wrong provisions stay contradictions.** In conditions 5–6 (180 pairs), CONTRADICTED remains the majority label even at 0.90: DeBERTa 162/180 and RoBERTa 150/180. ENTAILED never exceeds 4/180.
- **Provision type is ignored at every threshold.** In condition 7, RoBERTa entails at least 89/92 pairs at every threshold. DeBERTa's rate falls as the threshold rises (77 → 74 → 58 → 39 of 92), but even at 0.90, 39/92 (42%) of these impossible identities are entailed.
- **The identity-only result depends slightly on the threshold.** Under the arg-max rule, identity-only premises produce 2/92 (DeBERTa) and 3/92 (RoBERTa) entailments. The 0.70 threshold removes two of RoBERTa's three and both of DeBERTa's.

**Table 5.** Key results under four decision rules (computed from the saved class probabilities). C2 and C3 are the correct counts out of 151 in conditions 2 and 3. "Wrong id." gives the counts over conditions 5 + 6 (88 + 92 = 180 pairs).

| Model | Rule | C2 correct | C3 correct | Wrong id. CONTRADICTED / 180 | Wrong id. ENTAILED / 180 | C7 ENTAILED / 92 | C8 ENTAILED / 92 |
|---|---|---|---|---|---|---|---|
| DeBERTa | arg-max | 147 | 147 | 86 + 87 = 173 | 2 + 2 = 4 | 77 | 2 |
| DeBERTa | 0.50 | 147 | 147 | 86 + 87 = 173 | 2 + 2 = 4 | 74 | 2 |
| DeBERTa | 0.70 | 147 | 147 | 86 + 85 = 171 | 2 + 2 = 4 | 58 | 0 |
| DeBERTa | 0.90 | 144 | 142 | 86 + 76 = 162 | 2 + 0 = 2 | 39 | 0 |
| RoBERTa | arg-max | 142 | 140 | 86 + 91 = 177 | 2 + 1 = 3 | 92 | 3 |
| RoBERTa | 0.50 | 142 | 140 | 86 + 91 = 177 | 2 + 1 = 3 | 92 | 3 |
| RoBERTa | 0.70 | 142 | 140 | 86 + 89 = 175 | 2 + 0 = 2 | 90 | 1 |
| RoBERTa | 0.90 | 140 | 138 | 83 + 67 = 150 | 2 + 0 = 2 | 89 | 0 |

![Figure 7](figures/Fig7_threshold_sensitivity.png)

**Figure 7.** Threshold sensitivity of the main findings. (a) Condition 7 pairs labelled ENTAILED. (b) Wrong-provision pairs (conditions 5–6) labelled CONTRADICTED. (c) Correct items in condition 3 minus condition 2. A value at or below zero means labelling the premise never beats citation removal. Values at 0.90 are printed at the line ends.

---

## 7 Discussion

### 7.1 Why the labelled premise helped

In condition 1, the hypothesis names a provision that the premise never mentions, and both models labelled every such entailment item as NEI. This is the behaviour Chen et al. (2025) describe: when the model cannot establish that premise and hypothesis refer to the same thing, it withholds entailment. Labelling the premise and removing the citation from the hypothesis both remove that mismatch, and they lead to the same outcome on every item. The gain therefore comes from reference alignment, not from additional legal evidence.

This is a more modest result than "labelled premises improve verification", but a more useful one. It explains why the technique works, and it shows that citation removal achieves the same gain without putting identity tokens into the premise.

### 7.2 What the wrong-provision results imply

Conditions 5 and 6 carry good news and bad news. The good news is that neither model readily entails a claim from evidence labelled as a different provision. The bad news is that both express the mismatch as a confident contradiction.

That label matters downstream. In the prototype, and in any pipeline that treats contradictions as factual errors to be repaired, a CONTRADICTED verdict makes a claim eligible for automatic correction. The prototype's corrector is instructed to preserve the citation and change the legal content. Suppose a correct proposition is attached to the wrong provision, and a content-based retriever has found the right statute text under its own label, as in conditions 5 and 6. The routing policy then implies that the wrong citation would be kept and the correct proposition rewritten. We did not run the corrector on these items, so this is an implication of the routing policy, not a measured outcome.

As noted in Section 3, the prototype's citation-keyed lookup largely prevents this situation in its own exact-match path. A wrong citation there retrieves the wrong provision's text, or no evidence at all. Conditions 5 and 6 are most relevant to verifiers that retrieve by content, the common design in retrieval-augmented legal assistants.

### 7.3 Recommendations

Within the limits of this benchmark, our results support four design recommendations:

- **R1. Check provision identity deterministically, before and separately from NLI.** Neither model reliably distinguishes provision types (Section 6.3) or near-identical numbers (304 vs 304B, Section 6.2), so identity should not be left to the NLI model. Nor can a confidence threshold catch identity mismatches, because they are as confident as real contradictions (Figure 6). This is also how COLIEE's statute tasks are structured.
- **R2. Remove the citation from the hypothesis before NLI.** This yields the full reference-alignment gain without relying on identity tokens in the premise (Section 6.1).
- **R3. Give identity mismatch its own outcome.** It should be neither CONTRADICTED nor a trigger for text correction. A mismatch calls for correcting or flagging the citation, not rewriting the proposition. This matches the use of a Not Found label for unsupported citations in recent legal benchmarks (Demir and Canbaz 2026).
- **R4. Report threshold effects separately.** In condition 7, every DeBERTa NEI outcome was a below-threshold fallback rather than a confident NEI prediction. The 0.70 threshold lowered DeBERTa's false-entailment rate from 84% (arg-max) to 63%. It does not explain the remaining gap to RoBERTa, whose arg-max label was ENTAILED for all 92 condition-7 pairs; the threshold changed only 2 of them.

### 7.4 Two models, one pattern

The two models agree on 900 of the 968 pairs. They differ in magnitude, most clearly in condition 7 (63% vs 98% false entailment) and in negation handling. They agree in direction on every finding. This makes it less likely that the findings are specific to one checkpoint. Two models are still a small sample, and both are encoder cross-encoders trained on MNLI-style data.

---

## 8 Limitations and Threats to Validity

- **Constructed labels.** All expected labels come from construction rules, not from legal experts. The NEI label for conditions 5–8 is an operational choice. It is principled, but a reader could argue for other labels for some items.
- **Stored statute text.** 34 of the 59 stored provision texts match their source in meaning but not in exact wording, and all came from a secondary source (Section 4.1). The diagnostic is unaffected, but the premises are not authoritative statute text.
- **One hypothesis template.** Every attributed hypothesis uses "According to ⟨Type⟩ ⟨Number⟩ of ⟨Act⟩, …". Other citation placements (parenthetical, sentence-final, abbreviated) may behave differently.
- **Scale and scope.** There are 59 provisions from ten instruments, dominated by the Indian Penal Code and the Constitution, all in English. Confidence intervals account for clustering by provision, but not for any wider population of provisions.
- **Synthetic condition.** Condition 7 uses identities that do not exist and is a stress test only.
- **Post-hoc elements.** The RoBERTa replication and the negation-exclusion rule were added after earlier results existed (Section 4.5).
- **No natural-data validation.** We have not measured how often the situations in conditions 5–7 occur in real generated summaries, or what the corrector does with them.
- **Models.** We test two off-the-shelf NLI cross-encoders without fine-tuning. Fine-tuned legal models and LLM-based verifiers may behave differently.
- **Legal validity.** Statute text for some instruments predates the replacement criminal codes in force since 1 July 2024. The NLI results say nothing about the legal correctness of any claim.

---

## 9 Ethics and Data Governance

The benchmark is built only from publicly available statute text and contains no personal data. No human participants were involved. The prototype is a research system; its verdicts are statistical model outputs, not legal judgments or advice, and it should not be used to make legal decisions. The use of generative AI in this study is described in Section 5.4.

---

## 10 Conclusion

We asked where statutory identity enters an NLI-based verifier of legal claims. On a controlled benchmark with two NLI models, the identity did not act as a checked attribute. Its effect came from whether the claim and the evidence mention the same identifier: labelling the evidence helped exactly as much as removing the citation from the claim. Evidence labelled with the wrong provision was usually rejected, but as a contradiction, which in a verify-and-correct pipeline routes the claim towards rewriting its content. Provision type was largely ignored, and identity metadata alone almost never produced entailment.

Verification systems for statutory claims should therefore check provision identity deterministically, remove citations before NLI, and handle identity mismatches separately from contradictions. Future work should validate these findings on naturally occurring citation errors, with expert-annotated labels and a wider range of citation formats and verifier models.

---

## Data and Code Availability

Online Resource 1 (ESM_1.zip) contains everything needed to check the results in Sections 5.3 and 6 without running any model:

- the 968 constructed premise–hypothesis rows;
- the negation audit;
- the per-example predictions of both models;
- the analysis script and its output;
- a README describing each file.

It also contains the pinned GOLD-01 re-run predictions behind Section 5.3 and Figure 3.

The prediction archives of the runs of record are identified by SHA-256 hashes: DeBERTa `c0cbb2ef397bd4e9991e7ac7fae5252c3796da921b5cff28bafac1ef4cb5f4e7`, RoBERTa `6bfbb52911a32aaec7ec0eff90ffaae34d4d80a972e0b9ed5338cec07dec5c1d`. The full code repository, including the experiment and workflow definitions, will be made public with a permanent archive on acceptance. It is withheld during review to preserve anonymity.

---

## References

Alrajeh NS (2026) Do LLMs fabricate legal citations? A bilingual benchmark on Saudi data protection law and the GDPR. arXiv:2607.11127

Aoki Y, Yoshioka M, Suzuki Y (2022) Data-augmentation method for BERT-based legal textual entailment systems in COLIEE statute law task. Rev Socionetwork Strateg 16(1):175–196. https://doi.org/10.1007/s12626-022-00104-0

Baek E, Dai J, Hasan HMQ, Kim Y, Gupta A, Babiker HKB, Kim M-Y, Goebel R (2026) Hybrid legal reasoning approaches for COLIEE 2025. Rev Socionetwork Strateg 20(1):281–311. https://doi.org/10.1007/s12626-026-00208-x

Chen S, Malaviya C, Fabrikant A, Taitelbaum H, Schuster T, Buthpitiya S, Roth D (2025) On reference (in-)determinacy in natural language inference. In: Findings of the Association for Computational Linguistics: NAACL 2025, pp 8081–8093. https://doi.org/10.18653/v1/2025.findings-naacl.450

Chen S, Yin H, Zhou S (2026) LegalCiteBench: evaluating citation reliability in legal language models. arXiv:2605.10186

Chi NM, El-Haj M, Thanh NH, Knight D, Rayson P (2026) Cross-lingual legal QA for Vietnamese labour law: retrieval, translation, and verifier-guided correction. In: Proceedings of the Natural Legal Language Processing Workshop 2026, p 257. https://doi.org/10.18653/2026.nllp-1.21

Choi J, Honda U, Watanabe T, Inui K (2023) Explainable natural language inference in the legal domain via text generation. Trans Jpn Soc Artif Intell 38(3):C-MB6_1–11. https://doi.org/10.1527/tjsai.38-3_C-MB6

Dahl M, Magesh V, Suzgun M, Ho DE (2024) Large legal fictions: profiling legal hallucinations in large language models. J Legal Anal 16(1):64–93. https://doi.org/10.1093/jla/laae003

Demir MM, Canbaz MA (2026) When citations mislead? A claim-level benchmark for legal hallucination detection. arXiv:2610.10971

Deroy A, Ghosh K, Ghosh S (2023) How ready are pre-trained abstractive models and LLMs for legal case judgement summarization? In: Proceedings of the Third International Workshop on Artificial Intelligence and Intelligent Assistance for Legal Professionals in the Digital Workplace (LegalAIIA 2023). CEUR Workshop Proceedings 3423

Goebel R, Kano Y, Kim M-Y, Kwan C, Rabelo J, Satoh K, Yamada H, Yoshioka M (2026) The COLIEE 2025 competition on legal information extraction and entailment: overview, discussion, and dataset expansion. Rev Socionetwork Strateg 20(1):183–213. https://doi.org/10.1007/s12626-026-00199-9

Gururangan S, Swayamdipta S, Levy O, Schwartz R, Bowman SR, Smith NA (2018) Annotation artifacts in natural language inference data. In: Proceedings of NAACL-HLT 2018 (Short Papers), pp 107–112. https://doi.org/10.18653/v1/N18-2017

He P, Gao J, Chen W (2023) DeBERTaV3: improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing. In: International Conference on Learning Representations (ICLR 2023). arXiv:2111.09543

Hossain MM, Kovatchev V, Dutta P, Kao T, Wei E, Blanco E (2020) An analysis of natural language inference benchmarks through the lens of negation. In: Proceedings of EMNLP 2020, pp 9106–9118. https://doi.org/10.18653/v1/2020.emnlp-main.732

Joshi A, Paul S, Sharma A, Goyal P, Ghosh S, Modi A (2024) IL-TUR: benchmark for Indian legal text understanding and reasoning. In: Proceedings of the 62nd Annual Meeting of the ACL (Long Papers), pp 11460–11499. https://doi.org/10.18653/v1/2024.acl-long.618

Kanumuri HV, Pradyun J, Moganty S, Bhardwaj RR, Goyal N (2026) LegalAssist: a temporally aware retrieval-augmented generation system for searching Indian court judgments. Eng Proc 143(1):86. https://doi.org/10.3390/engproc2026143086

Kim M-Y, Rabelo J, Goebel R (2019) Statute law information retrieval and entailment. In: Proceedings of the Seventeenth International Conference on Artificial Intelligence and Law (ICAIL 2019), pp 283–289. https://doi.org/10.1145/3322640.3326742

Kim M-Y, Rabelo J, Okeke K, Goebel R (2022) Legal information retrieval and entailment based on BM25, transformer and semantic thesaurus methods. Rev Socionetwork Strateg 16(1):157–174. https://doi.org/10.1007/s12626-022-00103-1

Kim M-Y, Rabelo J, Babiker HKB, Rahman MA, Goebel R (2024) Legal information retrieval and entailment using transformer-based approaches. Rev Socionetwork Strateg 18(1):101–121. https://doi.org/10.1007/s12626-023-00153-z

Laurer M, van Atteveldt W, Casas A, Welbers K (2024) Less annotating, more classifying: addressing the data scarcity issue of supervised machine learning with deep transfer learning and BERT-NLI. Polit Anal 32(1):84–100. https://doi.org/10.1017/pan.2023.20

Liu P, Stammbach D, Henderson P (2026) Who checks the citations? Benchmarking legal hallucination detection. arXiv:2606.21155

Liu Y, Ott M, Goyal N, Du J, Joshi M, Chen D, Levy O, Lewis M, Zettlemoyer L, Stoyanov V (2019) RoBERTa: a robustly optimized BERT pretraining approach. arXiv:1907.11692

Magesh V, Surani F, Dahl M, Suzgun M, Manning CD, Ho DE (2025) Hallucination-free? Assessing the reliability of leading AI legal research tools. J Empir Leg Stud 22(2):216–242. https://doi.org/10.1111/jels.12413

Malon C (2018) Team Papelo: transformer networks at FEVER. In: Proceedings of the First Workshop on Fact Extraction and VERification (FEVER), pp 109–113. https://doi.org/10.18653/v1/W18-5517

McCoy RT, Pavlick E, Linzen T (2019) Right for the wrong reasons: diagnosing syntactic heuristics in natural language inference. In: Proceedings of the 57th Annual Meeting of the ACL, pp 3428–3448. https://doi.org/10.18653/v1/P19-1334

Naik A, Ravichander A, Sadeh N, Rose C, Neubig G (2018) Stress test evaluation for natural language inference. In: Proceedings of the 27th International Conference on Computational Linguistics (COLING 2018), pp 2340–2353

Narzary M, Singh PK, Brahma M (2025) Legal NLP in India: a comprehensive survey of tasks, challenges, and future directions. AI Soc 40(8):6697–6726. https://doi.org/10.1007/s00146-025-02373-z

Nie Y, Williams A, Dinan E, Bansal M, Weston J, Kiela D (2020) Adversarial NLI: a new benchmark for natural language understanding. In: Proceedings of the 58th Annual Meeting of the ACL, pp 4885–4901. https://doi.org/10.18653/v1/2020.acl-main.441

Poliak A, Naradowsky J, Haldar A, Rudinger R, Van Durme B (2018) Hypothesis only baselines in natural language inference. In: Proceedings of the Seventh Joint Conference on Lexical and Computational Semantics (*SEM 2018), pp 180–191. https://doi.org/10.18653/v1/S18-2023

Qwen Team (2024) Qwen2.5 technical report. arXiv:2412.15115

Sadhu S, Arora S, Seth P (2026) Cited but not consulted: a counterfactual audit of legal chain-of-thought faithfulness. In: Proceedings of the Natural Legal Language Processing Workshop 2026, pp 508–523. https://doi.org/10.18653/2026.nllp-1.42

Schuster T, Shah D, Yeo YJS, Ortiz DRF, Santus E, Barzilay R (2019) Towards debiasing fact verification models. In: Proceedings of EMNLP-IJCNLP 2019, pp 3419–3425. https://doi.org/10.18653/v1/D19-1341

Shah RR, Jawagal RK, Srinivasa G (2026) Persuading the judge: adversarial robustness and RAG mitigation in LLM-based legal citation verification. In: Proceedings of the Natural Legal Language Processing Workshop 2026, pp 42–54. https://doi.org/10.18653/2026.nllp-1.6

Thorne J, Vlachos A, Christodoulopoulos C, Mittal A (2018) FEVER: a large-scale dataset for fact extraction and VERification. In: Proceedings of NAACL-HLT 2018 (Long Papers), pp 809–819. https://doi.org/10.18653/v1/N18-1074

Vats S, Zope A, De S, Sharma A, Bhattacharya U, Nigam SK, Guha S, Rudra K, Ghosh K (2023) LLMs – the good, the bad or the indispensable?: a use case on legal statute prediction and legal judgment prediction on Indian court cases. In: Findings of the ACL: EMNLP 2023, pp 12451–12474. https://doi.org/10.18653/v1/2023.findings-emnlp.831

Williams A, Nangia N, Bowman SR (2018) A broad-coverage challenge corpus for sentence understanding through inference. In: Proceedings of NAACL-HLT 2018, pp 1112–1122. https://doi.org/10.18653/v1/N18-1101
