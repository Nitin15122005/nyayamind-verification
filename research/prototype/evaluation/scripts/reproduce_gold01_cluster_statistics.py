#!/usr/bin/env python3
"""Reproduce NyayaMind GOLD-01 cluster-aware statistics from saved paired predictions.

Inputs are the canonical bare/labeled JSONL files. The cluster unit is evidence_key.
Bootstrap: resample the 59 evidence_key clusters with replacement; compute the
mean within-cluster accuracy difference and pooled-item macro-F1 difference.
Randomization: independently sign-flip each cluster's within-cluster accuracy
difference; use the two-sided absolute mean statistic and plus-one correction.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import defaultdict
from pathlib import Path

LABELS = ("ENTAILED", "CONTRADICTED", "NOT_ENOUGH_INFORMATION")
EXPECTED = {
    "n_items_per_arm": 420,
    "n_clusters": 59,
    "bare_item_accuracy": 0.7333333333333333,
    "labeled_item_accuracy": 0.9714285714285714,
    "bare_equal_cluster_accuracy": 0.739406779661017,
    "labeled_equal_cluster_accuracy": 0.9731638418079096,
    "equal_cluster_accuracy_difference": 0.23375706214689265,
    "equal_cluster_accuracy_difference_95pct_bootstrap_ci": [0.21751412429378528, 0.2507062146892655],
    "paired_cluster_sign_flip_p_two_sided": 9.99990000099999e-06,
    "macro_f1_bare_item_pooled": 0.7486646586649771,
    "macro_f1_labeled_item_pooled": 0.9683612674297156,
    "macro_f1_difference_95pct_cluster_bootstrap_ci": [0.20653312123524167, 0.2353842738172675],
}

def load_rows(path: Path):
    rows = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            x = json.loads(line)
            key = x["benchmark_id"]
            if key in rows:
                raise ValueError(f"Duplicate benchmark_id in {path}: {key}")
            rows[key] = x
    return rows

def macro_f1(rows):
    scores = []
    for label in LABELS:
        tp = sum(r["expected_label"] == label and r["predicted_label"] == label for r in rows)
        fp = sum(r["expected_label"] != label and r["predicted_label"] == label for r in rows)
        fn = sum(r["expected_label"] == label and r["predicted_label"] != label for r in rows)
        denom = 2 * tp + fp + fn
        scores.append((2 * tp / denom) if denom else 0.0)
    return sum(scores) / len(scores)

def percentile(values, p):
    vals = sorted(values)
    pos = (len(vals) - 1) * p
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return vals[lo]
    return vals[lo] * (hi - pos) + vals[hi] * (pos - lo)

def close(a, b, tol=1e-10):
    return abs(a - b) <= tol

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bare", type=Path, default=Path("research/prototype/outputs/gold01_bare_results.jsonl"))
    ap.add_argument("--labeled", type=Path, default=Path("research/prototype/outputs/gold01_labeled_results.jsonl"))
    ap.add_argument("--bootstrap", type=int, default=20000)
    ap.add_argument("--permutations", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=20261104)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()

    bare = load_rows(args.bare)
    labeled = load_rows(args.labeled)
    if bare.keys() != labeled.keys():
        raise ValueError("Bare and labeled benchmark_id sets differ")
    ids = sorted(bare)
    clusters = defaultdict(list)
    for key in ids:
        b, l = bare[key], labeled[key]
        for field in ("evidence_key", "expected_label"):
            if b[field] != l[field]:
                raise ValueError(f"Paired mismatch for {key}: {field}")
        if b["premise_framing"] != "bare" or l["premise_framing"] != "labeled":
            raise ValueError(f"Unexpected framing metadata for {key}")
        clusters[b["evidence_key"]].append(key)

    cluster_names = sorted(clusters)
    if len(ids) != EXPECTED["n_items_per_arm"] or len(cluster_names) != EXPECTED["n_clusters"]:
        raise ValueError(f"Unexpected benchmark dimensions: n={len(ids)}, clusters={len(cluster_names)}")

    per_cluster = []
    for name in cluster_names:
        keys = clusters[name]
        bacc = sum(bool(bare[k]["correct"]) for k in keys) / len(keys)
        lacc = sum(bool(labeled[k]["correct"]) for k in keys) / len(keys)
        per_cluster.append((bacc, lacc, lacc - bacc))

    bare_acc = sum(bool(bare[k]["correct"]) for k in ids) / len(ids)
    labeled_acc = sum(bool(labeled[k]["correct"]) for k in ids) / len(ids)
    bare_eq = sum(x[0] for x in per_cluster) / len(per_cluster)
    labeled_eq = sum(x[1] for x in per_cluster) / len(per_cluster)
    observed = labeled_eq - bare_eq
    bare_f1 = macro_f1([bare[k] for k in ids])
    labeled_f1 = macro_f1([labeled[k] for k in ids])

    rng = random.Random(args.seed)
    boot_acc, boot_f1 = [], []
    for _ in range(args.bootstrap):
        sampled = [cluster_names[rng.randrange(len(cluster_names))] for _ in cluster_names]
        b_rows, l_rows, diffs = [], [], []
        for name in sampled:
            keys = clusters[name]
            b_rows.extend(bare[k] for k in keys)
            l_rows.extend(labeled[k] for k in keys)
            diffs.append(per_cluster[cluster_names.index(name)][2])
        boot_acc.append(sum(diffs) / len(diffs))
        boot_f1.append(macro_f1(l_rows) - macro_f1(b_rows))

    extreme = 0
    diffs = [x[2] for x in per_cluster]
    for _ in range(args.permutations):
        stat = sum(d * (1 if rng.getrandbits(1) else -1) for d in diffs) / len(diffs)
        if abs(stat) >= abs(observed) - 1e-15:
            extreme += 1
    p_value = (extreme + 1) / (args.permutations + 1)

    result = {
        "analysis": "paired cluster bootstrap and sign-flip randomization",
        "cluster_unit": "evidence_key (source provision)",
        "n_clusters": len(cluster_names),
        "n_items_per_arm": len(ids),
        "bare_item_accuracy": bare_acc,
        "labeled_item_accuracy": labeled_acc,
        "item_accuracy_difference": labeled_acc - bare_acc,
        "bare_equal_cluster_accuracy": bare_eq,
        "labeled_equal_cluster_accuracy": labeled_eq,
        "equal_cluster_accuracy_difference": observed,
        "equal_cluster_accuracy_difference_95pct_bootstrap_ci": [percentile(boot_acc, .025), percentile(boot_acc, .975)],
        "paired_cluster_sign_flip_p_two_sided": p_value,
        "permutations": args.permutations,
        "bootstrap_replicates": args.bootstrap,
        "seed": args.seed,
        "macro_f1_bare_item_pooled": bare_f1,
        "macro_f1_labeled_item_pooled": labeled_f1,
        "macro_f1_difference_95pct_cluster_bootstrap_ci": [percentile(boot_f1, .025), percentile(boot_f1, .975)],
    }

    checks = {
        "bare_item_accuracy": bare_acc,
        "labeled_item_accuracy": labeled_acc,
        "bare_equal_cluster_accuracy": bare_eq,
        "labeled_equal_cluster_accuracy": labeled_eq,
        "equal_cluster_accuracy_difference": observed,
        "macro_f1_bare_item_pooled": bare_f1,
        "macro_f1_labeled_item_pooled": labeled_f1,
    }
    failed = [k for k, v in checks.items() if not close(v, EXPECTED[k], 1e-9)]
    result["point_estimate_checks_against_saved_record"] = "PASS" if not failed else "FAIL: " + ", ".join(failed)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if failed:
        raise SystemExit(2)

if __name__ == "__main__":
    main()
