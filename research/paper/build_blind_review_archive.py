#!/usr/bin/env python3
"""Build an author-anonymized supplementary archive for peer review."""
from __future__ import annotations

import argparse
import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT = Path(".")
FILES = {
    "research/prototype/outputs/controlled_verifier_benchmark.jsonl": "data/controlled_verifier_benchmark.jsonl",
    "research/prototype/outputs/gold01_bare_results.jsonl": "data/gold01_bare_predictions.jsonl",
    "research/prototype/outputs/gold01_labeled_results.jsonl": "data/gold01_labelled_predictions.jsonl",
    "research/prototype/outputs/gold01_bare_metrics.json": "data/gold01_bare_metrics.json",
    "research/prototype/outputs/gold01_labeled_metrics.json": "data/gold01_labelled_metrics.json",
    "research/prototype/outputs/gold01_clustered_analysis.json": "data/gold01_clustered_analysis.json",
    "research/prototype/evaluation/actual_outputs/natural_data_runs/209_paired/paired_209_metrics.json": "data/paired_209_evidence_coverage_metrics.json",
    "research/prototype/evaluation/actual_outputs/natural_data_runs/209_paired/paired_209_full_records.jsonl": "data/paired_209_full_records.jsonl",
}

IDENTIFIERS = ("NyayaMind", "NyayaRAG", "Vedant Tamboli", "Nitin Sharma", "Darshan Yadav", "Nitin15122005")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path("dist/submission/ESM_1.zip"))
    args = ap.parse_args()

    work = args.output.parent / "blind_review_archive"
    if work.exists():
        shutil.rmtree(work)
    (work / "data").mkdir(parents=True)

    for source, target in FILES.items():
        src = ROOT / source
        if not src.is_file():
            raise FileNotFoundError(src)
        dst = work / target
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

    source_script = (ROOT / "research/prototype/evaluation/scripts/reproduce_gold01_cluster_statistics.py").read_text(encoding="utf-8")
    source_script = source_script.replace("NyayaMind GOLD-01 cluster-aware statistics", "GOLD-01 cluster-aware statistics")
    source_script = source_script.replace(
        'Path("research/prototype/outputs/gold01_bare_results.jsonl")',
        'Path("data/gold01_bare_predictions.jsonl")',
    )
    source_script = source_script.replace(
        'Path("research/prototype/outputs/gold01_labeled_results.jsonl")',
        'Path("data/gold01_labelled_predictions.jsonl")',
    )
    source_script = source_script.replace(
        'Path("research/prototype/outputs/gold01_clustered_analysis.json")',
        'Path("data/gold01_clustered_analysis.json")',
    )
    script_path = work / "scripts/reproduce_gold01_cluster_statistics.py"
    script_path.parent.mkdir(parents=True, exist_ok=True)
    script_path.write_text(source_script, encoding="utf-8")

    coverage_script = """#!/usr/bin/env python3
import argparse
import json
import math
from pathlib import Path

def close(a, b, tol=1e-9):
    return abs(a - b) <= tol

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", type=Path, default=Path("data/paired_209_full_records.jsonl"))
    ap.add_argument("--reference", type=Path, default=Path("data/paired_209_evidence_coverage_metrics.json"))
    args = ap.parse_args()
    rows = [json.loads(line) for line in args.records.read_text(encoding="utf-8").splitlines() if line.strip()]
    reference = json.loads(args.reference.read_text(encoding="utf-8"))
    a = [bool(row["fresh_evidence_matched_A"]) for row in rows]
    b = [bool(row["fresh_evidence_matched_B"]) for row in rows]
    gained = sum((not x) and y for x, y in zip(a, b))
    lost = sum(x and (not y) for x, y in zip(a, b))
    unchanged_matched = sum(x and y for x, y in zip(a, b))
    unchanged_missing = sum((not x) and (not y) for x, y in zip(a, b))
    n = len(rows)
    chi2 = ((abs(gained - lost) - 1) ** 2 / (gained + lost)) if gained + lost else 0.0
    p_value = math.erfc(math.sqrt(chi2 / 2.0))
    result = {
        "n_paired_claims": n,
        "matched_A": sum(a),
        "matched_B": sum(b),
        "coverage_A": sum(a) / n,
        "coverage_B": sum(b) / n,
        "gained": gained,
        "lost": lost,
        "unchanged_matched": unchanged_matched,
        "unchanged_missing": unchanged_missing,
        "mcnemar_continuity_corrected_chi2": chi2,
        "mcnemar_p_value": p_value,
    }
    checks = [
        n == reference["n_paired_claims"],
        result["matched_A"] == round(reference["fresh_evidence_coverage_arm_A"] * n),
        result["matched_B"] == round(reference["fresh_evidence_coverage_arm_B"] * n),
        gained == reference["evidence_change_counts"]["evidence_gained"],
        lost == 0,
        unchanged_matched == reference["evidence_change_counts"]["unchanged_matched"],
        unchanged_missing == reference["evidence_change_counts"]["unchanged_no_evidence"],
        close(chi2, reference["mcnemar_evidence_coverage"]["chi2"]),
        close(p_value, reference["mcnemar_evidence_coverage"]["p_value"]),
    ]
    result["checks_against_saved_record"] = "PASS" if all(checks) else "FAIL"
    print(json.dumps(result, indent=2))
    if not all(checks):
        raise SystemExit(2)

if __name__ == "__main__":
    main()
"""
    coverage_path = work / "scripts/reproduce_paired_209_coverage.py"
    coverage_path.write_text(coverage_script, encoding="utf-8")

    readme = """# Supplementary Reproducibility Archive

This author-anonymized archive accompanies a research manuscript on statutory-identity-aware natural-language-inference verification.

## Contents

- data/controlled_verifier_benchmark.jsonl: 420 deterministically constructed benchmark examples, grouped by 59 source-provision clusters. Each row contains the source evidence, hypothesis, construction factors, and expected NLI label.
- data/gold01_bare_predictions.jsonl and data/gold01_labelled_predictions.jsonl: paired predictions for the bare-premise and statutory-identity-labelled-premise conditions.
- data/gold01_bare_metrics.json and data/gold01_labelled_metrics.json: per-condition aggregate metrics.
- data/gold01_clustered_analysis.json: saved cluster-aware analysis record.
- data/paired_209_evidence_coverage_metrics.json and data/paired_209_full_records.jsonl: paired evidence-coverage metrics and 209 natural-data claim records. These support reproduction of the evidence-availability counts; they are not a legal-correctness gold standard.
- scripts/reproduce_gold01_cluster_statistics.py: standard-library Python script that recomputes the GOLD-01 paired point estimates, cluster-bootstrap intervals, and cluster sign-flip test from the supplied prediction files.\n- scripts/reproduce_paired_209_coverage.py: standard-library Python script that recomputes the paired 209-claim evidence coverage counts and continuity-corrected McNemar result.

## Reproduce GOLD-01 statistics

Run from the archive root with Python 3.11 or later:

    python scripts/reproduce_gold01_cluster_statistics.py --output reproduced_cluster_statistics.json

The GOLD-01 script uses 20,000 cluster-bootstrap replicates, 100,000 cluster sign flips, and seed 20261104. It checks all point estimates, both confidence intervals, and the cluster sign-flip p-value against the saved analysis record and exits non-zero if they differ beyond numerical tolerance.\n\nReproduce the paired natural-data coverage metrics with:\n\n    python scripts/reproduce_paired_209_coverage.py\n\nThis checks the 209 paired records against the saved coverage metrics, including the 15 gains, zero losses, and continuity-corrected McNemar p-value.

## Interpretation and limitations

GOLD-01 labels are mechanically constructed from the benchmark's explicit construction rules. They are not lawyer annotations and do not establish legal correctness on naturally occurring claims. The cluster unit is the source-provision key. The 209-claim evidence-coverage metrics describe evidence availability only; they are not accuracy, precision, recall, or legal-validity measures.

The archive contains frozen inputs, predictions, and statistical reproduction code. It does not contain model weights or a complete environment for rerunning the original generation and verifier inference. The original production model-weight revisions were not pinned in the source loading code; this limitation is disclosed in the manuscript.

No author names, affiliations, repository URL, or Git history are included in this archive.
"""
    (work / "README.md").write_text(readme, encoding="utf-8")

    for path in work.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in {".json", ".jsonl", ".md", ".py"}:
            content = path.read_text(encoding="utf-8", errors="ignore")
            found = [token for token in IDENTIFIERS if token.casefold() in content.casefold()]
            if found:
                raise ValueError(f"Potential author/project identifier in {path.relative_to(work)}: {found}")

    sums = []
    for path in sorted(p for p in work.rglob("*") if p.is_file()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        sums.append(f"{digest}  {path.relative_to(work).as_posix()}")
    (work / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(p for p in work.rglob("*") if p.is_file()):
            archive.write(path, path.relative_to(work).as_posix())
    print(f"Created {args.output} with {len(sums)} files")
    print(f"SHA-256: {hashlib.sha256(args.output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
