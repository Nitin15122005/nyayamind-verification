"""Figures 1-6 for the diagnostic manuscript.
Usage: python -I make_figures.py DEBERTA_predictions.jsonl ROBERTA_predictions.jsonl DEBERTA_stats.json ROBERTA_stats.json OUTDIR"""
import json, sys, collections, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
COL = {"ENTAILED": "#257de0", "CONTRADICTED": "#f47230", "NOT_ENOUGH_INFORMATION": "#00b894"}
NAME = {"ENTAILED": "Entailed", "CONTRADICTED": "Contradicted", "NOT_ENOUGH_INFORMATION": "Not enough information"}
ORDER = ["ENTAILED", "CONTRADICTED", "NOT_ENOUGH_INFORMATION"]
COND = [("bare_original", "1  Bare / original"), ("bare_hypothesis_normalized", "2  Bare / citation removed"),
        ("labelled_original", "3  Labelled / original"), ("labelled_hypothesis_normalized", "4  Labelled / citation removed"),
        ("wrong_same_act_number", "5  Wrong number, same Act"), ("wrong_act_provision", "6  Wrong Act"),
        ("synthetic_impossible_type", "7  Impossible type (synthetic)"), ("identity_only", "8  Identity only")]
EXP = {c: ("92 E, 59 C" if i < 4 else "NEI") for i, (c, _) in enumerate(COND)}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": GRID, "text.color": INK})

def counts(path):
    by = collections.defaultdict(collections.Counter)
    for l in open(path, encoding="utf-8"):
        r = json.loads(l); by[r["condition"]][r["predicted_label"]] += 1
    return by

def fig_results(deb, rob, out):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 4.6), sharey=True)
    for ax, (title, data) in zip(axes, [("DeBERTa-v3-base", deb), ("RoBERTa-large", rob)]):
        ys = list(range(len(COND)))[::-1]
        for y, (c, _) in zip(ys, COND):
            n = sum(data[c].values()); left = 0
            for lab in ORDER:
                k = data[c][lab]
                if not k: continue
                w = k / n
                ax.barh(y, w - 0.006 if w > 0.01 else w, left=left, height=0.62, color=COL[lab], edgecolor=SURF, linewidth=0)
                if w >= 0.08:
                    ax.text(left + w / 2, y, str(k), ha="center", va="center", fontsize=7.5, color=SURF, fontweight="bold")
                left += w
        ax.axhline(3.5, color=INK2, lw=0.6, ls=(0, (2, 2)))
        ax.set_xlim(0, 1); ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(["0", "25", "50", "75", "100"], color=INK2, fontsize=7)
        ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
        for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
        ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", length=0)
        ax.set_title(title, fontsize=9, color=INK, loc="left", pad=6)
    axes[0].set_yticks(list(range(len(COND)))[::-1]); nn = {c: sum(deb[c].values()) for c, _ in COND}
    axes[0].set_yticklabels([f"{t}\nn = {nn[c]}; expected {EXP[c]}" for c, t in COND], fontsize=7.2, color=INK, linespacing=1.25)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COL[l]) for l in ORDER]
    fig.legend(handles, [NAME[l] for l in ORDER], loc="lower center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.58, -0.01))
    fig.text(0.58, 0.075, "Percentage of pairs by predicted label (counts inside segments)", ha="center", fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.1, 0.97, 1)); fig.subplots_adjust(wspace=0.08)
    for ext in ("pdf", "png"): fig.savefig(os.path.join(out, f"Fig4_predicted_labels.{ext}"), dpi=300, facecolor=SURF)
    plt.close(fig)

def box(ax, x, y, w, h, txt, fc="#f5f7fa", ec="#c9d3e0", fs=7.2, bold=False, col=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.012", fc=fc, ec=ec, lw=0.8))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, color=col, fontweight="bold" if bold else "normal", wrap=True)

def fig_design(out):
    fig, ax = plt.subplots(figsize=(7.2, 5.2)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.0, 1.0, "(a) Conditions 1\u20134 (151 items each): where the identity appears", fontsize=8.6, fontweight="bold", va="top")
    ax.text(0.40, 0.925, "Hypothesis keeps citation\n\"According to Article 12 of \u2026, in this part \u2026\"", ha="center", va="top", fontsize=6.8, color=INK2)
    ax.text(0.76, 0.925, "Hypothesis: citation removed\n\"In this part \u2026\"", ha="center", va="top", fontsize=6.8, color=INK2)
    ax.text(0.11, 0.765, "Premise: bare text\n\"In this part \u2026\"", ha="center", va="center", fontsize=6.8, color=INK2)
    ax.text(0.11, 0.615, "Premise: labelled\n\"Article 12 of \u2026:\nIn this part \u2026\"", ha="center", va="center", fontsize=6.8, color=INK2)
    box(ax, 0.25, 0.705, 0.30, 0.12, "1  identity only in hypothesis\n(mismatch)")
    box(ax, 0.61, 0.705, 0.30, 0.12, "2  identity in neither")
    box(ax, 0.25, 0.555, 0.30, 0.12, "3  identity in both")
    box(ax, 0.61, 0.555, 0.30, 0.12, "4  identity only in premise")
    ax.text(0.0, 0.47, "(b) Conditions 5\u20138 (expected-ENTAILED items only; expected label NEI)", fontsize=8.6, fontweight="bold", va="top")
    ax.text(0.0, 0.425, "Hypothesis in all four: \"According to Article 12 of Constitution of India, in this part \u2026\"", fontsize=6.8, color=INK2, va="top")
    cells = [("5  Wrong number,\nsame Act", "Article 31 of\nConstitution of India:\n\u27e8text of Art. 12\u27e9", "n = 88"),
             ("6  Wrong Act", "a real provision of\nanother Act:\n\u27e8text of Art. 12\u27e9", "n = 92"),
             ("7  Impossible type\n(synthetic)", "Section 12 of\nConstitution of India:\n\u27e8text of Art. 12\u27e9", "n = 92"),
             ("8  Identity only", "Article 12 of\nConstitution of India\n(no statute text)", "n = 92")]
    for k, (t, prem, n) in enumerate(cells):
        x = 0.012 + k * 0.245
        ax.text(x + 0.115, 0.36, t, ha="center", va="top", fontsize=7.0, fontweight="bold", linespacing=1.15)
        box(ax, x + 0.005, 0.10, 0.22, 0.175, "Premise:\n" + prem, fs=6.6)
        ax.text(x + 0.115, 0.075, n, ha="center", fontsize=6.8, color=INK2, va="top")
    ax.text(0.0, 0.0, "Example provision: Article 12, Constitution of India (text truncated). E = ENTAILED, C = CONTRADICTED, NEI = not enough information.", fontsize=6.3, color=INK2, va="bottom")
    for ext in ("pdf", "png"): fig.savefig(os.path.join(out, f"Fig2_design.{ext}"), dpi=300, facecolor=SURF, bbox_inches="tight")
    plt.close(fig)

MOD = {"DeBERTa-v3-base": ("#6a4ce2", "o"), "RoBERTa-large": ("#008a17", "s")}

def clean(ax):
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    ax.tick_params(length=0, colors=INK2, labelsize=7.2)

def fig_architecture(out):
    fig, ax = plt.subplots(figsize=(7.2, 3.9)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    def arrow(x1, y1, x2, y2, dashed=False):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.9, ls=(0, (3, 2)) if dashed else "-", shrinkA=1, shrinkB=1))
    y, h = 0.52, 0.18
    box(ax, 0.010, y, 0.11, h, "Judgment\ntext", fs=6.8)
    box(ax, 0.155, y, 0.14, h, "Summary\ngenerator\n(Qwen2.5-7B)", fs=6.8)
    box(ax, 0.330, y, 0.14, h, "Claim\nextraction\n(cited provision)", fs=6.8)
    box(ax, 0.505, y, 0.17, h, "Evidence lookup\nkeyed on citation\n(exact, then fuzzy\nAct name)", fs=6.4)
    box(ax, 0.715, y - 0.03, 0.275, h + 0.06, "NLI verifier (studied here)\nDeBERTa-v3, MNLI/FEVER/ANLI\ntop label accepted if p \u2265 0.70", fs=6.5, fc="#eef0fd", ec="#6a4ce2", col=INK)
    for a, b in [(0.12, 0.155), (0.295, 0.33), (0.47, 0.505), (0.675, 0.715)]: arrow(a, y + h / 2, b, y + h / 2)
    box(ax, 0.47, 0.83, 0.215, 0.14, "Content-based retrieval\n(other systems): evidence\nlabelled with its own identity", fs=5.9, fc=SURF, ec=GRID, col=INK2)
    arrow(0.685, 0.90, 0.80, y + h + 0.03, dashed=True)
    yo, ho = 0.04, 0.20
    box(ax, 0.40, yo, 0.175, ho, "NO_EVIDENCE\nnever corrected", fs=6.4, fc=SURF, ec=GRID)
    box(ax, 0.605, yo, 0.19, ho, "CONTRADICTED, or NEI\nwith p < 0.70: corrector\n(keeps the citation;\nfirst eligible claim;\nnegated claims excluded)", fs=5.9)
    box(ax, 0.825, yo, 0.165, ho, "ENTAILED, or NEI\nwith p \u2265 0.70:\nclaim left\nunchanged", fs=6.1)
    arrow(0.56, y, 0.49, yo + ho); ax.text(0.50, 0.40, "no match", fontsize=6.2, color=INK2, ha="right")
    arrow(0.80, y - 0.03, 0.70, yo + ho)
    arrow(0.93, y - 0.03, 0.907, yo + ho)
    ax.text(0.17, 0.20, "Verify-and-correct prototype.\nOnly the verification step\nis evaluated in this paper.", fontsize=6.8, color=INK2, ha="center", va="center")
    for ext in ("pdf", "png"): fig.savefig(os.path.join(out, f"Fig1_architecture.{ext}"), dpi=300, facecolor=SURF, bbox_inches="tight")
    plt.close(fig)

def fig_accuracy(sd, sr, out):
    names = [("bare_original", "1  Bare /\noriginal"), ("bare_hypothesis_normalized", "2  Bare /\ncitation removed"),
             ("labelled_original", "3  Labelled /\noriginal"), ("labelled_hypothesis_normalized", "4  Labelled /\ncitation removed")]
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    for k, (m, st) in enumerate([("DeBERTa-v3-base", sd), ("RoBERTa-large", sr)]):
        col, mk = MOD[m]
        for i, (c, _) in enumerate(names):
            v = st["conditions"][c]; x = i + (-0.12 if k == 0 else 0.12)
            lo, hi = v["accuracy_ci95"]
            ax.plot([x, x], [lo * 100, hi * 100], color=col, lw=2, solid_capstyle="round")
            ax.plot(x, v["accuracy"] * 100, marker=mk, ms=7, color=col, mec=SURF, mew=1.2, ls="none", label=m if i == 0 else None)
            ax.text(x + (-0.06 if k == 0 else 0.06), v["accuracy"] * 100, f'{v["correct"]}/151', fontsize=6.4, color=INK,
                    ha="right" if k == 0 else "left", va="center")
    ax.set_xticks(range(4)); ax.set_xticklabels([n for _, n in names], fontsize=7.2, color=INK)
    ax.set_ylim(0, 105); ax.set_ylabel("Accuracy (%)", fontsize=7.5, color=INK2); ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    clean(ax); ax.set_xlim(-0.5, 3.5)
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")
    fig.tight_layout()
    for ext in ("pdf", "png"): fig.savefig(os.path.join(out, f"Fig5_accuracy_conditions1to4.{ext}"), dpi=300, facecolor=SURF)
    plt.close(fig)

def fig_confidence(paths, out):
    import random
    rnd = random.Random(7)
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7), sharey=True)
    for ax, (m, path) in zip(axes, paths):
        rows = [json.loads(l) for l in open(path, encoding="utf-8")]
        groups = [("Genuine contradictions\n(cond. 3, expected C; n = 59)", [r["raw_scores"]["contradiction"] for r in rows if r["condition"] == "labelled_original" and r["expected_label"] == "CONTRADICTED"]),
                  ("Wrong provision\n(cond. 5 + 6; n = 180)", [r["raw_scores"]["contradiction"] for r in rows if r["condition"] in ("wrong_same_act_number", "wrong_act_provision")])]
        col, mk = MOD[m]
        for y, (lab, vals) in enumerate(groups):
            ax.scatter(vals, [y + rnd.uniform(-0.17, 0.17) for _ in vals], s=9, color=col, alpha=0.55, edgecolors="none", marker=mk)
            hi = sum(v >= 0.9 for v in vals)
            ax.text(0.02, y + 0.33, f"p ≥ 0.90: {hi}/{len(vals)}", fontsize=6.6, color=INK, va="center")
        for t in (0.7, 0.9):
            ax.axvline(t, color=INK2, lw=0.7, ls=(0, (2, 2))); ax.text(t, 1.52, f"{t:.2f}", fontsize=6.3, color=INK2, ha="center")
        ax.set_yticks([0, 1]); ax.set_yticklabels([g[0] for g in groups], fontsize=6.8, color=INK)
        ax.set_xlim(0, 1.02); ax.set_ylim(-0.5, 1.62); ax.set_title(m, fontsize=8.6, loc="left", color=INK, pad=10)
        ax.set_xlabel("Model probability of contradiction", fontsize=7.2, color=INK2); ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
        clean(ax)
    fig.tight_layout(); fig.subplots_adjust(wspace=0.12)
    for ext in ("pdf", "png"): fig.savefig(os.path.join(out, f"Fig6_contradiction_confidence.{ext}"), dpi=300, facecolor=SURF)
    plt.close(fig)

def fig_threshold(sd, sr, out):
    keys = ["argmax", "0.50", "0.70", "0.90"]; xl = ["arg-max", "0.50", "0.70", "0.90"]
    panels = [("(a) Cond. 7 (impossible type):\n% labelled ENTAILED", lambda t: t["synthetic_impossible_type"]["ENTAILED"] / 92 * 100, (0, 105), "% of pairs"),
              ("(b) Cond. 5–6 (wrong provision):\n% labelled CONTRADICTED", lambda t: (t["wrong_same_act_number"]["CONTRADICTED"] + t["wrong_act_provision"]["CONTRADICTED"]) / 180 * 100, (0, 105), "% of pairs"),
              ("(c) Correct items: cond. 3 (labelled)\nminus cond. 2 (citation removed)", lambda t: t["labelled_original"]["correct"] - t["bare_hypothesis_normalized"]["correct"], (-5, 2), "Difference (items)")]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.8))
    for ax, (title, f, yl, ylab) in zip(axes, panels):
        for m, st in [("DeBERTa-v3-base", sd), ("RoBERTa-large", sr)]:
            col, mk = MOD[m]; ys = [f(st["threshold_sensitivity"][k]) for k in keys]
            ax.plot(range(4), ys, color=col, lw=2, marker=mk, ms=6, mec=SURF, mew=1, label=m)
            ax.text(3.15, ys[-1], f"{ys[-1]:.0f}", fontsize=6.6, color=INK, va="center")
        ax.set_xticks(range(4)); ax.set_xticklabels(xl, fontsize=6.6); ax.set_title(title, fontsize=7.0, loc="left", color=INK)
        ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True); clean(ax); ax.set_xlim(-0.3, 3.55); ax.set_ylim(*yl)
        ax.set_ylabel(ylab, fontsize=7.0, color=INK2); ax.set_xlabel("Decision rule", fontsize=6.8, color=INK2)
    axes[2].axhline(0, color=INK2, lw=0.7)
    h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    for ext in ("pdf", "png"): fig.savefig(os.path.join(out, f"Fig7_threshold_sensitivity.{ext}"), dpi=300, facecolor=SURF)
    plt.close(fig)


GOLD_TYPES = [("E1", "E1 verbatim (n = 59)", False), ("E2", "E2 verbatim + citation (n = 59)", True),
              ("E3", "E3 paraphrase (n = 33)", False), ("E4", "E4 paraphrase + citation (n = 33)", True),
              ("C1", "C1 negated (n = 59)", False), ("C2", "C2 negated + citation (n = 59)", True),
              ("N1", "N1 other provision (n = 59)", False), ("N2", "N2 procedural addition (n = 59)", False)]

def gold_counts(path):
    """Per-type correct counts from a GOLD-01 prediction JSONL. The item type is the E1..N2 code
    found in the row's condition/id field; correctness is predicted label == expected label.
    ADAPT the two field names below to the committed GOLD-01 prediction schema if they differ."""
    import re
    c = collections.defaultdict(lambda: [0, 0])
    for l in open(path, encoding="utf-8"):
        r = json.loads(l)
        key = str(r.get("condition") or r.get("benchmark_id") or r.get("id"))
        t = re.search(r"(?:^|_)([ECN][1-4])_", key + "_").group(1)
        ok = r.get("correct")
        if ok is None: ok = r["predicted_label"] == r["expected_label"]
        c[t][0] += int(bool(ok)); c[t][1] += 1
    return c

def fig_gold01(bare_path, lab_path, out):
    b, l = gold_counts(bare_path), gold_counts(lab_path)
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    ys = list(range(len(GOLD_TYPES)))[::-1]
    for y, (t, name, attributed) in zip(ys, GOLD_TYPES):
        if attributed: ax.axhspan(y - 0.45, y + 0.45, color="#f3f3f3", zorder=0)
        for off, cnt, col, mk, lab in [(0.17, b, "#9c9c9c", "o", "Bare premise"), (-0.17, l, "#6a4ce2", "D", "Labelled premise")]:
            k, n = cnt[t]
            ax.barh(y + off, k / n * 100, height=0.3, color=col, zorder=2, label=lab if y == ys[0] else None)
            ax.text(k / n * 100 + 1.2, y + off, f"{k}/{n}", va="center", fontsize=6.6, color=INK)
    ax.set_yticks(ys); ax.set_yticklabels([g[1] for g in GOLD_TYPES], fontsize=7.2, color=INK)
    ax.set_xlim(0, 112); ax.set_xlabel("Accuracy (%)", fontsize=7.4, color=INK2)
    ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True); clean(ax)
    tb = sum(v[0] for v in b.values()); tl = sum(v[0] for v in l.values()); nn = sum(v[1] for v in b.values())
    ax.set_title(f"Overall: bare {tb}/{nn}, labelled {tl}/{nn}. Shaded rows carry a citation in the hypothesis.", fontsize=7.4, loc="left", color=INK2)
    h_, l_ = ax.get_legend_handles_labels(); fig.legend(h_, l_, loc="lower center", ncol=2, frameon=False, fontsize=7.4)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    for ext in ("pdf", "png"): fig.savefig(os.path.join(out, f"Fig3_gold01_by_item_type.{ext}"), dpi=300, facecolor=SURF)
    plt.close(fig)

if __name__ == "__main__":
    # Usage: make_figures.py DEB_pred.jsonl ROB_pred.jsonl DEB_stats.json ROB_stats.json OUTDIR [GOLD01_bare.jsonl GOLD01_labelled.jsonl]
    d, r, sdp, srp, out = sys.argv[1:6]
    sd, sr = json.load(open(sdp, encoding="utf-8")), json.load(open(srp, encoding="utf-8"))
    fig_architecture(out); fig_design(out); fig_accuracy(sd, sr, out)
    fig_results(counts(d), counts(r), out)
    fig_confidence([("DeBERTa-v3-base", d), ("RoBERTa-large", r)], out); fig_threshold(sd, sr, out)
    if len(sys.argv) >= 8: fig_gold01(sys.argv[6], sys.argv[7], out)
