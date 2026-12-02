# Project status: GOLD-01 statutory identity controls

Last updated: 2026-12-02. Branch: `paper/phase3-primary-manuscript-2026-11-28`.

**State: design v2 frozen, pushed and scored by CI. Run of record for identity controls: 46490182381 (commit `402888d`, artifact 15411272387). The results of this run have been inspected and analysed by the research lead.** The RoBERTa replication (run 46567780113, artifact 15449545816) has been independently analysed by the research lead. Runs 46481842469 (`8adbe74`) and 46485098216 (`8cec7a9`) are earlier executions of the same v2 design, superseded and not analysed. The submission manuscript is now `NYAYAMIND_DIAGNOSTIC_MANUSCRIPT_v2_ANONYMISED.md` with `NYAYAMIND_TITLE_PAGE_v2.md`; earlier drafts are marked superseded.

## Earlier inference on the old design

Two workflow runs on 2026-11-29 completed inference and uploaded predictions before the redesign: 46271598049 (`9de7b85`, artifact 15314407580) and 46271621818 (`febe07f`, artifact 15314328027, SHA-256 `4916d5a69ed5f4ca27ae2d125a60be75040a9d8f9983f32cc5efcb2ca92bea22`). An earlier version of this file said no identity-control row had been scored. That was wrong. The authors report that the predictions from runs 46271598049 and 46271621818 were not inspected before the v2 design decisions. Because this cannot be independently verified, conditions 1-4, 7 and 8 are conservatively described as re-runs, and only conditions 5 and 6 as prospectively frozen.

| Condition | Rows | Same input as the earlier runs |
|---|---:|---:|
| 1 bare_original | 151 | 151 |
| 2 bare_hypothesis_normalized | 151 | 1 (150 differ only in the first letter) |
| 3 labelled_original | 151 | 151 |
| 4 labelled_hypothesis_normalized | 151 | 1 (150 differ only in the first letter) |
| 5 wrong_same_act_number | 88 | 2 |
| 6 wrong_act_provision | 92 | 0 |
| 7 synthetic_impossible_type | 92 | 92 |
| 8 identity_only | 92 | 92 |

Conditions 5 and 6 are prospectively frozen, apart from the two coinciding condition 5 rows. Conditions 1 to 4, 7 and 8 are re-runs. The negation rule post-dates the earlier runs.

## Commits

| Commit | Content | Pushed |
|---|---|---|
| `a7054c2` | Branch head before this work | yes |
| `d27d103` | identity controls: freeze design before inference (protocol, code, tests) | yes |
| `8adbe74` | identity controls: freeze design v2 before inference (rename, negation audit, sensitivity analysis) | yes |
| `8cec7a9` | identity controls: final negation audit, design status and construction record | yes |
| `402888d` | GOLD-01: add pinned-revision bare-vs-labelled rerun | yes |
| `3dd27e4` | identity controls: name run of record and record authors' inspection statement | yes, published with the `ff4542e` push |
| `ff4542e` | identity controls: add pinned RoBERTa-large-MNLI replication | yes |

## Environment

Python 3.11.9 on Windows, fresh `research/.venv`. Pins: torch 2.2.2+cpu, transformers 4.40.2, numpy 1.26.4, sentencepiece 0.2.2, PyYAML 6.0.3, pytest 9.1.1, pandas 2.2.2, openpyxl 3.1.5, scikit-learn 1.4.2, rank_bm25 0.2.2, sentence-transformers 2.7.0, scipy 1.13.0. This matches the CI Python minor version and pins. CI itself runs Linux. The identity workflow runs only `test_identity_controls.py`; no workflow runs the full research suite.

## Commands and results

`PY` is `research/.venv/Scripts/python.exe`. Test commands run from `research/prototype` with `PYTHONPATH=.`.

| Command | Result |
|---|---|
| `PY -m py_compile research/prototype/scripts/run_identity_controls.py` (from the repository root) | exit 0 |
| `PY -m pytest tests/test_identity_controls.py -q -W ignore` | 27 passed (at `ff4542e`) |
| `PY -m pytest tests -q -W ignore` | **crashed**, exit 139, access violation importing `sentencepiece` (run at `d27d103`; not repeated at `8adbe74`) |
| `PY -c "import sentencepiece,sys,pytest; sys.exit(pytest.main(['tests','-q','-W','ignore','-rsfE','--tb=line']))"` | 381 passed, 3 subtests passed, 0 skipped, 0 failed (at `ff4542e`) |

The crash is an import-order conflict: `PY -c "import sklearn,sentencepiece"` crashes by itself, and the reverse order does not. It reproduces without the identity tests. No test was skipped or changed to work around it. Whether it occurs on Linux is untested.

An earlier run set `HF_HUB_OFFLINE=1` and failed 4 retrieval tests because the MiniLM embedder was not cached. The flag was removed; the 381-pass run above is without it.

The full suite loads models for existing tests (the MiniLM embedder, and the unpinned DeBERTa verifier in `test_correction_path_real_integration.py`). It ran before `d27d103` was committed. It scores none of the identity-control rows.

## Construction check (no model)

Normalized versus paired bare hypothesis: 151 of 151 pairs byte-identical; no mismatches. Normalizer check on conditions 2 and 4: 302 rows, 0 flagged.

| Condition | Rows |
|---|---:|
| bare_original | 151 |
| bare_hypothesis_normalized | 151 |
| labelled_original | 151 |
| labelled_hypothesis_normalized | 151 |
| wrong_same_act_number | 88 |
| wrong_act_provision | 92 |
| synthetic_impossible_type | 92 |
| identity_only | 92 |
| Total | 968 |

CSV: `research/prototype/outputs/identity_controls_construction.csv`, SHA-256 `fd87faa1d5e604f18e6a8a6ab23092eda6a784b447f43b0da70d5309587a3dc2 (LF line endings)`.

## Negation audit

`PY research/prototype/scripts/audit_negation.py` wrote `research/paper/negation_audit.csv` (SHA-256 `0605510a9a8b92f4d0a2fa481b9b5ca3d2e8b86d1cb39ab1ea43c6c66969bc68`): 120 rows, 66 `flag` and 54 `not_flag`. The flagged rows come from 11 of 59 provisions: 11 C1, 11 C2 and 44 derived control rows. The flagged set is final and was fixed before the v2 results were inspected. No label or fixture text changed. The report gives results on all rows and with flagged rows excluded. Conditions 1 to 4 drop from 151 to 140 rows; conditions 5 to 8 are unaffected.

Flagged provisions: Articles 21, 22, 31 and 311; s. 151 CPC; ss. 173, 313 and 482 CrPC; ss. 2 and 25F Industrial Disputes Act; s. 201 IPC.

Reviewed against the same rules and not flagged: Articles 19, 226 and 227; ss. 34 IPC, 10 and 66 Income Tax Act, 164 and 302 CrPC, 18 Land Acquisition Act.

## Workflow runs for `8adbe74`

| Workflow | Run ID | Outcome | Artifact | SHA-256 |
|---|---|---|---|---|
| GOLD-01 statutory identity controls | 46481842469 | success | 15408316244 | `040d165a1e5ee85e4cb44684b6188208cf8714d409b96956f92c8109f1649a5d` |
| GOLD-01 cluster statistics reproduction | 46481841471 | success | 15406854638 | `392752533860ab178dd70139f7f39c6a2ac7284f2a5f3e719737765dd26327fb` |
| Lawyer-review benchmark checks | 46481841368 | success | | |
| Build journal submission Word files | 46481842427 | success | | |

Hashes are the artifact digests GitHub reports. This run is superseded; the run of record is 46490182381.

## Workflow runs for `8cec7a9` and `402888d`

| Commit | Workflow | Run ID | Outcome | Artifact | SHA-256 |
|---|---|---|---|---|---|
| `8cec7a9` | GOLD-01 statutory identity controls | 46485098216 | success | 15409193382 | `7f92c75c56d071b79f873b6a12af07601ec9ba4dfee8768192fe40eec18068f0` |
| `8cec7a9` | GOLD-01 cluster statistics reproduction | 46485098203 | success | 15408269805 | `21803d00671cf4bd1c09096c5e18db1a65f4585f1e3272667a99b282163b3ad5` |
| `8cec7a9` | Lawyer-review benchmark checks | 46485098213 | success | 15410165450 | `8e31e85bd9d5ff9975e46159c0eb93e5fda8bc459596efe8ae90868bf6ea55c2` |
| `8cec7a9` | Build journal submission Word files | 46485098228 | success | 15409960802 | `49cb33d4815a49b35ce0b6037aa662c50afa8d577ddb9bb2931f2ac22b8c64f9` |
| `402888d` | GOLD-01 pinned bare-vs-labelled rerun | 46490182682 | success | 15411592265 | `6f2ff6fff0afddde83f57b20da89f68dc2f8aa27f2a2168559699a2e92841541` |
| `402888d` | GOLD-01 statutory identity controls | 46490182381 | success | 15411272387 | `c0cbb2ef397bd4e9991e7ac7fae5252c3796da921b5cff28bafac1ef4cb5f4e7` |
| `402888d` | GOLD-01 cluster statistics reproduction | 46490182528 | success | 15410874819 | `815ef4e9527b14679be76eb64ce938a58f30dcf0c6e5a9d927e248b27223a8a3` |
| `402888d` | Lawyer-review benchmark checks | 46490182622 | success | 15409799992 | `68b6c1e413b39b1eaea3a57de0ce35788e7ec8a55afb54470c5abb8f636692a6` |
| `402888d` | Build journal submission Word files | 46490182383 | success | 15410498802 | `faf4c84acb171add6f358c763612f0d4be3a4b9aa90ceb03e5c93f7319beb1c4` |

No identity-control artifact was opened while preparing the entries above. The research lead has since inspected and analysed the results of 46490182381.

**Caveat for run of record 46490182381:** Revision 6f5cf0a2… was requested via from_pretrained(revision=) and recorded in every row, but not verified after loading (post-load check added in ff4542e). Supporting evidence: the same pin, verified post-load, reproduced 840/840 GOLD-01 predictions (run 46490182682). CLOSED 1 Dec 2026: the post-load-verified DeBERTa repeat (artifact 15448607575) matches run of record 46490182381 on all 968 rows (identical premise and hypothesis; labels 968/968 identical; max raw-score difference 4.9e-6), confirming revision 6f5cf0a2… for the run of record.

## Workflow runs for `ff4542e`

Pushed on 2026-12-01. The push also published `3dd27e4`, which had been held for the manuscript changes.

| Workflow | Run ID | Outcome | Artifact | SHA-256 | Status |
|---|---|---|---|---|---|
| GOLD-01 statutory identity controls, RoBERTa job | 46567780113 | success | 15449545816 | `6bfbb52911a32aaec7ec0eff90ffaae34d4d80a972e0b9ed5338cec07dec5c1d` | **independently analysed by the research lead** |
| GOLD-01 statutory identity controls, DeBERTa job | 46567780113 | success | 15448607575 | `d032c7f4803f4fc7201fcbd5a9e628ee3c05a23ae56b320eb500e006515ea406` | repeat, not the run of record; matches 46490182381 on all 968 rows |
| GOLD-01 pinned bare-vs-labelled rerun | 46567780147 | success | 15447944592 | `914497aaf75098e0c46e56352d0a6cee9ffb8555aced43c239985a07e438d298` | repeat of 46490182682 |
| GOLD-01 cluster statistics reproduction | 46567779899 | success | 15449276646 | `08ad1d05e4a03d170a7483344f9e320faefad47a66d5b6c0d9c3c31af4f85ea2` | |
| Lawyer-review benchmark checks | 46567779903 | success | 15447854882 | `be8b0f3f3caaaeb66e9b0b90ad8ac11d03542552c4b3765b9734e8df255505b2` | |
| Build journal submission Word files | 46567779923 | success | 15448287959 | `8b9c2e8b8ad33b26c531fd37fb2d9cba75cf8e74389922374de44fb29c6b0d40` | |

The RoBERTa job scored the same 968 frozen rows with `FacebookAI/roberta-large-mnli` at revision `2a8f12d27941090092df78e4ba6f0928eb5eac98`. The run fails if the model or tokenizer resolves to another revision. It is a replication added after the DeBERTa v2 results were inspected, not a pre-registered test.

## Pinned GOLD-01 rerun (run 46490182682)

`scripts/run_gold01_pinned.py` scores all 420 rows, bare and labelled, with model and tokenizer resolved to `6f5cf0a2b59cabb106aca4c287eed12e357e90eb` (weights SHA-256 `06d6fd89edd4f97816831626daafbdb0b029cf63bae8edc0bccab1d64e2e7707`). Each prediction row carries model and tokenizer revisions, library versions, seed 42 and input hashes.

| Arm | Labels unchanged | Labels changed | Largest score difference | Predictions SHA-256 |
|---|---:|---:|---:|---|
| bare | 420 of 420 | 0 | 6.4e-06 | `12b9fc3685a28bcd1d386278c00257912b0b1effa54a28edd888166d75975ef2` |
| labelled | 420 of 420 | 0 | 3.3e-06 | `994f28d7124e9a4c03984b6a63fb25741326bc569ca7eb93f21403c3984113ac` |

No row changed its top class either. The existing cluster-statistics script on the new predictions returned PASS against the saved record (statistics file SHA-256 `12827aa5b0bd3a51602e220727e2be55066f024bcb2d7976d3003ecda83a4663`). A local Windows run gave the same labels on every row. The agreement supports, but does not prove, that the saved predictions came from this revision, because they record none.

## Diagnostic manuscript (2 December 2026, local commits, not pushed)

| File | Status |
|---|---|
| `NYAYAMIND_DIAGNOSTIC_MANUSCRIPT_v2_ANONYMISED.md` | Current submission manuscript |
| `NYAYAMIND_TITLE_PAGE_v2.md` | Current title page (authors, declarations) |
| `NYAYAMIND_DIAGNOSTIC_MANUSCRIPT_v1.md` | Superseded; not anonymised |
| `NYAYAMIND_PHASE3_PRIMARY_MANUSCRIPT.md` | Superseded |

**Number audit.** `DIAGNOSTIC_MANUSCRIPT_v1_NUMBER_AUDIT.md` records the audit of v1 against the run-of-record predictions, by `audit_diagnostic_manuscript_numbers.py`. v2 corrects the v1 wording findings.

**Statistics script.** `research/prototype/scripts/diagnostic_stats.py` (the lead's script; seed 20261201, 10,000 shared cluster resamples) was run on both run-of-record prediction files:

| Input predictions (SHA-256) | Output |
|---|---|
| DeBERTa 46490182381, `55d1cba2a17356124a3fd489f981fa1f359b2429e64b9db7107816a0a8255e9e` | `research/prototype/outputs/diagnostic_stats/deberta_run_of_record_46490182381.json` |
| RoBERTa 46567780113, `93f1b4c8e590f572c1a32bc4ad9fe93417a0dbafac10da6d130d540d9a2f4368` | `research/prototype/outputs/diagnostic_stats/roberta_run_46567780113.json` |

Every interval, count and McNemar p in v2 matches these outputs at the reported precision, and agrees with the independent audit script.

Open points on v2:

- Resolved in the lead's updates of 2 December:
  - R4 and §5.2 corrected.
  - `diagnostic_stats.py` docstring fixed; the script now also computes the threshold-sensitivity results.
  - The Online Resource 1 claim now holds and is checked by the build.
  - Table 1 numbered.
  - The Figure 3 text now notes the single C1 label difference.
- Figures 1–7 are in `research/paper/figures/`. Figure 3 was drawn by `research/prototype/scripts/make_figures.py` from the pinned GOLD-01 predictions; its per-type counts match §5.3 (bare 308, labelled 408).
  - Figures 1, 4, 5, 6 and 7 redraw pixel-identically.
  - Figure 2 has the same content but is 31 px wider, a font-measurement difference between machines.
- Table 5, the §6.2 confidence counts (162/180, 50/59, 150/180, 49/59) and the §6.6 statements match the regenerated statistics. The 0.70 rule reproduces all 968 run-of-record labels for both models.
- References: 5 random entries verified. Demir and Canbaz (2026) stays cited as arXiv; the ICAIL DOI listed on its arXiv page (10.1145/3836937.3836948) returned 404 from doi.org and Crossref on 2 December 2026.

**Online Resource 1.** `research/paper/build_esm_v2.py` builds `ESM_1.zip` (13 files). It contains:

- the 968 constructed rows and the negation audit;
- both models' predictions, with their `diagnostic_stats.json` outputs and `diagnostic_stats.py`;
- the pinned GOLD-01 predictions, with `reproduce_gold01_cluster_statistics.py` and the saved result it checks;
- `make_figures.py`;
- a README.

The pinned GOLD-01 predictions come from run 46490182682 (artifact 15411592265, zip SHA-256 `6f2ff6ff…`). They are committed under `research/prototype/outputs/gold01_pinned_runs/` and hash-gated (bare `12b9fc36…`, labelled `994f28d7…`). The build also requires the §5.3 analysis of them to report PASS.

The run-of-record prediction files are committed under `research/prototype/outputs/identity_controls_runs/`, marked `-text` in `.gitattributes`. The build refuses to run unless their SHA-256 matches the run-of-record files. It also re-runs `diagnostic_stats.py` and requires the output to equal the shipped JSON.

The zip is deterministic: local build SHA-256 `b1410a808d406769ac6d6191e3a0f30e9d96c8522e7de9396ed4cf51dbc5752b`, identical on repeated builds. The inputs contained no absolute paths or identifiers, so nothing was removed. The build relativises paths and fails on identifiers if any appear in future. The Phase 3 archive now builds to `dist/superseded/phase3/ESM_1.zip`.

**Submission checklist.** `SUBMISSION_CHECKLIST.md`: 13 of 13 PASS, covering double-blind (manuscript, figure PDFs, title page, ESM), Word format, abstract, keywords, references, declarations, AI use in Methods, ESM naming and content, and figure and table citation order and captions. The publisher's guideline pages could not be read from this environment, so the rules checked are those listed by the research lead.

**Word build.** The workflow builds `anonymous_manuscript.docx` from v2, with the 7 figures embedded at full text width and their captions below; `title_page.docx`; `Fig1.pdf`–`Fig7.pdf`; and `ESM_1.zip`. Superseded builds go under `dist/superseded/`. Locally, the anonymised .docx contains no author names, emails, "NyayaMind", "SPIT" or GitHub URL in its text, tables, core or app properties or custom XML. Its only match is "Sharma A", a different co-author in two references (Joshi et al. 2024; Vats et al. 2023). The converter now renders Markdown backslash escapes correctly; the Phase 3 build output is unchanged.

## Cluster statistics workflow

It re-analyses saved predictions (`gold01_bare_results.jsonl`, `gold01_labeled_results.jsonl`) with the Python standard library. It loads no model and pins no model revision. The saved prediction rows name the model but record no revision.

## Open points

- Condition 5 omits four rows (Arms Act s. 27 and Negotiable Instruments Act s. 138, verbatim and paraphrased), as approved.
- The seed string for condition 6 is still `wrong_same_number_act`. Changing it would have redrawn 90 of 92 substitutes.
- Any push to the PR re-runs the identity experiment. One DeBERTa repeat (artifact 15448607575) matched the run of record on all 968 rows.
