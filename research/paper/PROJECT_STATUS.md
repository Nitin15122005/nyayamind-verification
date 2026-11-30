# Project status: GOLD-01 statutory identity controls

Last updated: 2026-12-01. Branch: `paper/phase3-primary-manuscript-2026-11-28`.

**State: design v2 frozen, pushed and scored by CI. Results not yet read: downloading run logs and artifacts needs GitHub authentication.** The manuscript has not been edited.

## Earlier inference on the old design

Two workflow runs on 2026-11-29 completed inference and uploaded predictions before the redesign: 46271598049 (`9de7b85`, artifact 15314407580) and 46271621818 (`febe07f`, artifact 15314328027, SHA-256 `4916d5a69ed5f4ca27ae2d125a60be75040a9d8f9983f32cc5efcb2ca92bea22`). An earlier version of this file said no identity-control row had been scored. That was wrong. [TEAM TO CONFIRM: whether earlier predictions were inspected]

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

## Environment

Python 3.11.9 on Windows, fresh `research/.venv`. Pins: torch 2.2.2+cpu, transformers 4.40.2, numpy 1.26.4, sentencepiece 0.2.2, PyYAML 6.0.3, pytest 9.1.1, pandas 2.2.2, openpyxl 3.1.5, scikit-learn 1.4.2, rank_bm25 0.2.2, sentence-transformers 2.7.0, scipy 1.13.0. This matches the CI Python minor version and pins. CI itself runs Linux. The identity workflow runs only `test_identity_controls.py`; no workflow runs the full research suite.

## Commands and results

`PY` is `research/.venv/Scripts/python.exe`. Test commands run from `research/prototype` with `PYTHONPATH=.`.

| Command | Result |
|---|---|
| `PY -m py_compile research/prototype/scripts/run_identity_controls.py` (from the repository root) | exit 0 |
| `PY -m pytest tests/test_identity_controls.py -q` | 17 passed |
| `PY -m pytest tests -q -W ignore` | **crashed**, exit 139, access violation importing `sentencepiece` (run at `d27d103`; not repeated at `8adbe74`) |
| `PY -c "import sentencepiece,sys,pytest; sys.exit(pytest.main(['tests','-q','-W','ignore','-rsfE','--tb=line']))"` | 366 passed, 3 subtests passed, 0 skipped, 0 failed |

The crash is an import-order conflict: `PY -c "import sklearn,sentencepiece"` crashes by itself, and the reverse order does not. It reproduces without the identity tests. No test was skipped or changed to work around it. Whether it occurs on Linux is untested.

An earlier run set `HF_HUB_OFFLINE=1` and failed 4 retrieval tests because the MiniLM embedder was not cached. The flag was removed; the 366-pass run above is without it.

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

Hashes are the artifact digests GitHub reports. Not yet confirmed: that the log shows revision `6f5cf0a2b59cabb106aca4c287eed12e357e90eb`; confusion matrices; false-ENTAILED counts.

## Cluster statistics workflow

It re-analyses saved predictions (`gold01_bare_results.jsonl`, `gold01_labeled_results.jsonl`) with the Python standard library. It loads no model and pins no model revision. The saved prediction rows name the model but record no revision.

## Open points

- Condition 5 omits four rows (Arms Act s. 27 and Negotiable Instruments Act s. 138, verbatim and paraphrased), as approved.
- The seed string for condition 6 is still `wrong_same_number_act`. Changing it would have redrawn 90 of 92 substitutes.
- Any push to the PR re-runs the identity experiment. Inputs and model are fixed, so reruns are expected to repeat the same predictions; this has not been checked.
