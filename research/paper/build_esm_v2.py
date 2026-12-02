#!/usr/bin/env python3
"""Build Online Resource 1 (ESM_1.zip) for the anonymised diagnostic manuscript v2.

Usage: python research/paper/build_esm_v2.py [--output dist/submission/ESM_1.zip]

The build:
- copies the frozen inputs, normalised to LF line endings;
- refuses to run unless each prediction file has its run-of-record SHA-256;
- re-runs diagnostic_stats.py and requires its output to equal the shipped JSON;
- replaces absolute paths with paths relative to the repository root;
- refuses to finish if any identifying string remains in a file name, a file's
  contents or the zip metadata;
- writes a deterministic zip (fixed timestamps and permissions, no comments).
Every replacement is printed, so the build log is the record of what was removed.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROTO = ROOT / "research/prototype"
TITLE = ("Where Does Statutory Identity Enter NLI-Based Verification of Legal Claims? "
         "A Controlled Diagnostic with Two NLI Models")

MODELS = {
    "deberta-v3-base": {
        "model": "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli",
        "revision": "6f5cf0a2b59cabb106aca4c287eed12e357e90eb",
        "predictions": PROTO / "outputs/identity_controls_runs/deberta_run_of_record/identity_controls_predictions.jsonl",
        "sha256": "55d1cba2a17356124a3fd489f981fa1f359b2429e64b9db7107816a0a8255e9e",
        "stats": PROTO / "outputs/diagnostic_stats/deberta_run_of_record_46490182381.json",
    },
    "roberta-large": {
        "model": "FacebookAI/roberta-large-mnli",
        "revision": "2a8f12d27941090092df78e4ba6f0928eb5eac98",
        "predictions": PROTO / "outputs/identity_controls_runs/roberta_replication/identity_controls_predictions.jsonl",
        "sha256": "93f1b4c8e590f572c1a32bc4ad9fe93417a0dbafac10da6d130d540d9a2f4368",
        "stats": PROTO / "outputs/diagnostic_stats/roberta_run_46567780113.json",
    },
}
# Pinned GOLD-01 re-run (run 46490182682, artifact 15411592265). Hashes are the per-file
# SHA-256 values that run published in its annotations.
GOLD01_DIR = PROTO / "outputs/gold01_pinned_runs/run_46490182682"
GOLD01 = {
    "gold01_pinned_bare_results.jsonl": "12b9fc3685a28bcd1d386278c00257912b0b1effa54a28edd888166d75975ef2",
    "gold01_pinned_labeled_results.jsonl": "994f28d7124e9a4c03984b6a63fb25741326bc569ca7eb93f21403c3984113ac",
}
STATIC = {
    "constructed_rows.csv": PROTO / "outputs/identity_controls_construction.csv",
    "negation_audit.csv": ROOT / "research/paper/negation_audit.csv",
    "diagnostic_stats.py": PROTO / "scripts/diagnostic_stats.py",
    "make_figures.py": PROTO / "scripts/make_figures.py",
    "gold01/reproduce_gold01_cluster_statistics.py": PROTO / "evaluation/scripts/reproduce_gold01_cluster_statistics.py",
    "gold01/gold01_clustered_analysis.json": PROTO / "outputs/gold01_clustered_analysis.json",
}

# Absolute paths (CI runner, Windows or POSIX home directories) up to the repository root.
# Windows separators may be doubled, as they are inside JSON strings.
ABSOLUTE = re.compile(
    r"(?:/home/runner/work/[^/\s\"']+/[^/\s\"']+/"
    r"|/(?:home|Users)/[^/\s\"']+/(?:[^/\s\"']+/)*?nyayamind-verification/"
    r"|[A-Za-z]:[\\/]+(?:[^\\/\s\"']+[\\/]+)*?nyayamind-verification[\\/]+)",
    re.IGNORECASE)
FORBIDDEN = {
    "absolute path": re.compile(r"(?:/home/|/Users/|[A-Za-z]:[\\/]+(?:Users|Documents and Settings)\b)", re.IGNORECASE),
    "project name": re.compile(r"nyaya\s*mind|nyaya-mind", re.IGNORECASE),
    "GitHub": re.compile(r"github|Nitin15122005", re.IGNORECASE),
    "institution": re.compile(r"\bspit\b|spit\.ac\.in|sardar\s+patel", re.IGNORECASE),
    "author name": re.compile(r"tamboli|vedant|\bnitin\b|darshan|yadav|sharma", re.IGNORECASE),
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.IGNORECASE),
}
FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def text(path: Path) -> str:
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def relativise(name: str, body: str, log: list[str]) -> str:
    def replace(match):
        log.append(f"{name}: removed absolute path prefix {match.group(0)!r}")
        return ""
    return ABSOLUTE.sub(replace, body)


def readme(files: dict[str, bytes]) -> str:
    rows = "\n".join(f"| `{name}` | {len(data.splitlines()) if name.endswith(('.csv', '.jsonl')) else ''} | `{sha256(data)}` |"
                     for name, data in sorted(files.items()))
    models = "\n".join(f"- `{d}/`: `{m['model']}`, revision `{m['revision']}`" for d, m in MODELS.items())
    return f"""# Online Resource 1

Supplementary material for: **{TITLE}**

This archive contains the inputs, predictions and analysis needed to check the results in Sections 5.3 and 6, and to redraw the figures, without running a model.
Labels are constructed by rule, not annotated by experts.

## Files

| File | Lines | SHA-256 |
|---|---|---|
{rows}

- `constructed_rows.csv`: the 968 premise-hypothesis rows of the eight conditions (one header line), with expected labels and substitute identities.
- `negation_audit.csv`: the negation audit. Rows with `decision` = `flag` are excluded in the sensitivity analysis; `not_flag` rows were reviewed and kept.
- `<model>/identity_controls_predictions.jsonl`: one JSON object per row: inputs, expected label, predicted label, confidence and raw class probabilities.
- `<model>/diagnostic_stats.json`: output of `diagnostic_stats.py` for that model.
- `diagnostic_stats.py`: computes every interval, paired statistic and threshold result reported in Section 6.
- `gold01/gold01_pinned_bare_results.jsonl`, `gold01/gold01_pinned_labeled_results.jsonl`: the pinned GOLD-01 re-run (420 items, bare and labelled premise) behind Section 5.3 and Figure 3. Each row records the model and tokenizer revisions, library versions and input hashes.
- `gold01/reproduce_gold01_cluster_statistics.py` and `gold01/gold01_clustered_analysis.json`: the provision-cluster analysis of Section 5.3, and the saved result it checks against.
- `make_figures.py`: redraws Figures 1–7.

Models:

{models}

The prediction files are byte-identical to the per-example predictions of the runs of record. The archive hashes given in the manuscript are of the original run archives, which also contained run reports not included here.

## Rerunning the analysis

Requires Python 3.8 or later; no third-party packages. From the archive's root folder:

```
cd deberta-v3-base
python ../diagnostic_stats.py identity_controls_predictions.jsonl > check.json
cd ../roberta-large
python ../diagnostic_stats.py identity_controls_predictions.jsonl > check.json
```

Each `check.json` should be identical to the `diagnostic_stats.json` beside it (seed 20261201, 10,000 cluster resamples). On Windows, the redirected output has CRLF line endings; compare the files ignoring line endings.

Section 5.3 (also Python 3.8 or later, no third-party packages; ends with `"checks_against_saved_record": "PASS"`):

```
cd gold01
python reproduce_gold01_cluster_statistics.py --bare gold01_pinned_bare_results.jsonl --labeled gold01_pinned_labeled_results.jsonl --reference gold01_clustered_analysis.json
```

Figures (requires matplotlib; the figures were drawn with matplotlib 3.11.2), from the archive's root folder:

```
mkdir figures
python make_figures.py deberta-v3-base/identity_controls_predictions.jsonl roberta-large/identity_controls_predictions.jsonl deberta-v3-base/diagnostic_stats.json roberta-large/diagnostic_stats.json figures gold01/gold01_pinned_bare_results.jsonl gold01/gold01_pinned_labeled_results.jsonl
```
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("dist/submission/ESM_1.zip"))
    args = parser.parse_args()
    log: list[str] = []
    files: dict[str, bytes] = {}

    for name, path in STATIC.items():
        files[name] = relativise(name, text(path), log).encode("utf-8")
    for folder, spec in MODELS.items():
        raw = spec["predictions"].read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw) != spec["sha256"]:
            raise SystemExit(f"{spec['predictions']}: SHA-256 {sha256(raw)} is not the run-of-record {spec['sha256']}")
        files[f"{folder}/identity_controls_predictions.jsonl"] = relativise(folder, raw.decode("utf-8"), log).encode("utf-8")
        files[f"{folder}/diagnostic_stats.json"] = relativise(folder, text(spec["stats"]), log).encode("utf-8")
    for name, expected in GOLD01.items():
        raw = (GOLD01_DIR / name).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw) != expected:
            raise SystemExit(f"{GOLD01_DIR / name}: SHA-256 {sha256(raw)} is not the run-of-record {expected}")
        files[f"gold01/{name}"] = relativise(name, raw.decode("utf-8"), log).encode("utf-8")

    # The shipped statistics must be what the shipped script produces from the shipped predictions.
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "diagnostic_stats.py").write_bytes(files["diagnostic_stats.py"])
        for folder in MODELS:
            (tmp / folder).mkdir()
            (tmp / folder / "identity_controls_predictions.jsonl").write_bytes(
                files[f"{folder}/identity_controls_predictions.jsonl"])
            result = subprocess.run(
                [sys.executable, "-I", "../diagnostic_stats.py", "identity_controls_predictions.jsonl"],
                cwd=tmp / folder, capture_output=True, check=True)
            if result.stdout.replace(b"\r\n", b"\n") != files[f"{folder}/diagnostic_stats.json"]:
                raise SystemExit(f"{folder}: diagnostic_stats.py output differs from the shipped JSON")
            print(f"{folder}: diagnostic_stats.py output reproduces the shipped JSON")
        # Section 5.3: the cluster analysis of the shipped GOLD-01 predictions must match the saved record.
        gold = tmp / "gold01"
        gold.mkdir()
        for name, data in files.items():
            if name.startswith("gold01/"):
                (gold / name.split("/", 1)[1]).write_bytes(data)
        result = subprocess.run(
            [sys.executable, "-I", "reproduce_gold01_cluster_statistics.py", "--bare", "gold01_pinned_bare_results.jsonl",
             "--labeled", "gold01_pinned_labeled_results.jsonl", "--reference", "gold01_clustered_analysis.json"],
            cwd=gold, capture_output=True)
        if result.returncode != 0 or b'"checks_against_saved_record": "PASS"' not in result.stdout:
            raise SystemExit("gold01: cluster statistics do not reproduce the saved record:\n"
                             + result.stdout.decode()[-600:] + result.stderr.decode()[-600:])
        print("gold01: cluster statistics on the shipped predictions reproduce the saved record (PASS)")

    files["README.md"] = readme(files).encode("utf-8")

    problems = []
    for name, data in files.items():
        body = data.decode("utf-8")
        for label, pattern in FORBIDDEN.items():
            for where, value in (("name", name), ("contents", body)):
                for match in pattern.finditer(value):
                    problems.append(f"{name} ({where}): {label}: {value[max(0, match.start() - 40):match.end() + 40]!r}")
    if problems:
        raise SystemExit("Identifying content remains:\n" + "\n".join(problems))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "w") as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            archive.writestr(info, files[name], compresslevel=9)
    with zipfile.ZipFile(args.output) as archive:
        meta = [archive.comment] + [i.comment + i.extra for i in archive.infolist()]
        if any(meta):
            raise SystemExit("zip metadata is not empty")
    print("\n".join(log) if log else "No absolute paths or identifying strings found in the inputs; none removed.")
    print(f"Wrote {args.output} ({len(files)} files), SHA-256 {sha256(args.output.read_bytes())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
