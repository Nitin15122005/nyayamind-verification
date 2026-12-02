"""Recompute the figures in NYAYAMIND_DIAGNOSTIC_MANUSCRIPT_v1.md from prediction files.

Usage: python -I research/paper/audit_diagnostic_manuscript_numbers.py <artifacts dir> <repo root>
<artifacts dir> holds one folder per extracted artifact: deberta_record (15411272387),
roberta (15449545816) and deberta_repeat (15448607575). Prints the recomputed facts as JSON.
"""
import csv
import hashlib
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ART, REPO = Path(sys.argv[1]), Path(sys.argv[2])
PROTO = REPO / "research/prototype"
E, C, N = "ENTAILED", "CONTRADICTED", "NOT_ENOUGH_INFORMATION"
COND = ["bare_original", "bare_hypothesis_normalized", "labelled_original",
        "labelled_hypothesis_normalized", "wrong_same_act_number", "wrong_act_provision",
        "synthetic_impossible_type", "identity_only"]
SEED, REPS = 20261201, 10000


def load(path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def boot(rows, stat):
    clusters = defaultdict(list)
    for row in rows:
        clusters[row["evidence_key"]].append(row)
    names = sorted(clusters)
    rng = random.Random(SEED)
    values = []
    for _ in range(REPS):
        sample = [r for _ in names for r in clusters[names[rng.randrange(len(names))]]]
        values.append(stat(sample))
    values.sort()
    pct = lambda p: values[int(round(p * (len(values) - 1)))]
    return [round(pct(0.025), 4), round(pct(0.975), 4)], len(names)


def argmax(row):
    return max(row["raw_scores"], key=row["raw_scores"].get)


facts = {}
flag = {r["benchmark_id"] for r in csv.DictReader(open(REPO / "research/paper/negation_audit.csv", encoding="utf-8")) if r["decision"] == "flag"}
facts["n_flagged_items"] = len(flag)
items = load(PROTO / "outputs/controlled_verifier_benchmark.jsonl")

models = {}
for name in ("deberta_record", "roberta", "deberta_repeat"):
    rows = load(ART / name / "identity_controls_predictions.jsonl")
    report = json.loads((ART / name / "identity_controls_report.json").read_text(encoding="utf-8"))
    models[name] = {(r["benchmark_id"], r["condition"]): r for r in rows}
    facts[name + "_files"] = {"predictions_sha256": sha(ART / name / "identity_controls_predictions.jsonl"),
                              "n_rows": len(rows), "model": report["model_id"], "revision": report["model_revision"],
                              "row_revisions": sorted({r["model_revision"] for r in rows}),
                              "row_models": sorted({r["verifier_model"] for r in rows})}

# Repeat vs record
rec, rep = models["deberta_record"], models["deberta_repeat"]
assert rec.keys() == rep.keys()
facts["repeat_vs_record"] = {
    "same_inputs": all(rec[k]["premise"] == rep[k]["premise"] and rec[k]["hypothesis"] == rep[k]["hypothesis"] for k in rec),
    "labels_identical": sum(rec[k]["predicted_label"] == rep[k]["predicted_label"] for k in rec),
    "max_raw_diff": max(abs(rec[k]["raw_scores"][l] - rep[k]["raw_scores"][l]) for k in rec for l in rec[k]["raw_scores"]),
}

for name in ("deberta_record", "roberta"):
    m = models[name]
    out = {}
    by = defaultdict(list)
    for (bid, cond), r in m.items():
        by[cond].append(r)
    for cond in COND:
        g = by[cond]
        correct = sum(r["predicted_label"] == r["expected_label"] for r in g)
        conf = Counter(r["predicted_label"] for r in g)
        d = {"n": len(g), "correct": correct, "acc": round(correct / len(g), 4),
             "E/C/N": f"{conf[E]}/{conf[C]}/{conf[N]}",
             "FE_on_expected_C": sum(r["expected_label"] == C and r["predicted_label"] == E for r in g),
             "n_provisions": len({r["evidence_key"] for r in g})}
        d["acc_ci"], d["n_clusters"] = boot(g, lambda s: sum(r["predicted_label"] == r["expected_label"] for r in s) / len(s))
        if cond in COND[4:]:
            d["ent_rate_ci"], _ = boot(g, lambda s: sum(r["predicted_label"] == E for r in s) / len(s))
            d["provisions_with_E"] = len({r["evidence_key"] for r in g if r["predicted_label"] == E})
            d["argmax_E"] = sum(argmax(r) == "entailment" for r in g)
            d["low_conf_E_to_NEI"] = sum(r["predicted_label"] == N and argmax(r) == "entailment" for r in g)
            nei = [r for r in g if r["predicted_label"] == N]
            d["NEI_argmax_counts"] = dict(Counter(argmax(r) for r in nei))
            d["NEI_below_threshold"] = sum(r["confidence"] < 0.70 for r in nei)
            cpred = [r["confidence"] for r in g if r["predicted_label"] == C]
            d["median_conf_C_preds"] = round(statistics.median(cpred), 4) if cpred else None
            d["median_conf_all"] = round(statistics.median(r["confidence"] for r in g), 4)
            d["E_rows"] = sorted((r["benchmark_id"], r["provision_type"] + " " + r["provision_number"] + " " + r["act_name"],
                                  "->", r.get("substituted_provision_type"), r.get("substituted_provision_number")) for r in g if r["predicted_label"] == E)
        if cond == "synthetic_impossible_type":
            for src in ("Section", "Article"):
                s = [r for r in g if r["provision_type"] == src]
                d[f"{src}_to_other_E"] = f"{sum(r['predicted_label'] == E for r in s)}/{len(s)}"
            d["E_rate_ci_pct"] = d["ent_rate_ci"]
        # sensitivity
        kept = [r for r in g if r["benchmark_id"] not in flag]
        kc = sum(r["predicted_label"] == r["expected_label"] for r in kept)
        d["excl_flagged"] = {"n": len(kept), "correct": kc, "acc": round(kc / len(kept), 4),
                             "FE": sum(r["expected_label"] == C and r["predicted_label"] == E for r in kept),
                             "FE_from_flagged": sum(r["expected_label"] == C and r["predicted_label"] == E and r["benchmark_id"] in flag for r in g)}
        if cond == "bare_original":
            exp_e = [r for r in g if r["expected_label"] == E]
            d["expected_E_labels"] = dict(Counter(r["predicted_label"] for r in exp_e))
        out[cond] = d

    def correct_set(cond):
        return {r["benchmark_id"] for r in by[cond] if r["predicted_label"] == r["expected_label"]}
    c1, c2, c3, c4 = (correct_set(c) for c in COND[:4])
    ids = {r["benchmark_id"] for r in by["bare_original"]}
    lab = lambda cond, bid: m[(bid, cond)]["predicted_label"]
    out["transitions"] = {
        "c1->c3 fixed": len(c3 - c1), "c1->c3 broken": len(c1 - c3),
        "c1->c2 fixed": len(c2 - c1), "c1->c2 broken": len(c1 - c2),
        "fixed sets equal (c2 vs c3 relative to c1)": (c3 - c1) == (c2 - c1),
        "c2 vs c3 both correct": len(c2 & c3), "both wrong": len(ids - c2 - c3),
        "only c2": sorted((b, lab("bare_hypothesis_normalized", b), lab("labelled_original", b)) for b in c2 - c3),
        "only c3": sorted((b, lab("bare_hypothesis_normalized", b), lab("labelled_original", b)) for b in c3 - c2),
        "c4 == c2 correct set": c4 == c2, "c4 correct": len(c4),
        "c2 vs c3 identical labels": sum(lab("bare_hypothesis_normalized", b) == lab("labelled_original", b) for b in ids),
    }
    out["c5+c6"] = {"not_E": sum(r["predicted_label"] != E for c in COND[4:6] for r in by[c]),
                    "C": sum(r["predicted_label"] == C for c in COND[4:6] for r in by[c]),
                    "n": sum(len(by[c]) for c in COND[4:6])}
    facts[name] = out

a, b = models["deberta_record"], models["roberta"]
facts["models_agree"] = sum(a[k]["predicted_label"] == b[k]["predicted_label"] for k in a)

# GOLD-01 saved predictions and pinned label digests published by CI run 46490182682
def digest(rows):
    return hashlib.sha256("\n".join(f"{r['benchmark_id']}\t{r['predicted_label']}" for r in sorted(rows, key=lambda r: r["benchmark_id"])).encode()).hexdigest()
for arm, ci in (("bare", "10af876c847fb4957756fe6343f3ca826c8d71919b83d1e9921d3036c47be8fe"),
                ("labeled", "9555796b4dbd91c085e2e07c68bc213ad71a6dba4f2680ff3df1ffc47fe3c332")):
    rows = load(PROTO / f"outputs/gold01_{arm}_results.jsonl")
    facts[f"gold01_{arm}"] = {"correct": sum(r["correct"] for r in rows), "n": len(rows),
                              "label_digest_matches_CI_pinned": digest(rows) == ci}

# Section 4.1 / 4.4 descriptive counts
src = [i for i in items if i["factor_attribution"]]
prov = {i["evidence_key"]: (i["act_name"], i["provision_type"]) for i in items}
facts["pool"] = {"n_provisions": len(prov), "by_act": dict(Counter(a for a, _ in prov.values())),
                 "by_type": dict(Counter(t for _, t in prov.values())),
                 "attributed": dict(Counter(i["condition"] for i in src)), "n_items": len(items)}
fl_items = [i for i in items if i["benchmark_id"] in flag]
facts["audit"] = {"flag_rows": sum(1 for r in csv.DictReader(open(REPO / "research/paper/negation_audit.csv", encoding="utf-8")) if r["decision"] == "flag"),
                  "flag_items": len(flag), "flag_provisions": len({i["evidence_key"] for i in fl_items})}
art12 = {r["condition"]: r["premise"][:60] for (bid, c), r in a.items() if bid.startswith("cb_497b51ec_E2")}
facts["table1_art12_premises"] = art12
print(json.dumps(facts, indent=1, default=str))
