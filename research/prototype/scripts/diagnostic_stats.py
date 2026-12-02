"""Reproduce every interval and paired statistic reported in the diagnostic manuscript.

Usage: python -I diagnostic_stats.py PREDICTIONS.jsonl [--reps 10000] [--seed 20261201]
Cluster bootstrap over provisions (evidence_key). The SAME resampled cluster sets are
used for every condition, so conditions with identical per-item outcomes get identical
intervals. Percentile intervals: 2.5th and 97.5th percentiles with linear interpolation between order statistics (numpy-free).
"""
import argparse, collections, json, math, random

COND = ['bare_original','bare_hypothesis_normalized','labelled_original','labelled_hypothesis_normalized',
        'wrong_same_act_number','wrong_act_provision','synthetic_impossible_type','identity_only']

def pct(vals, q):
    s = sorted(vals); k = (len(s) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


TOP = {'entailment': 'ENTAILED', 'contradiction': 'CONTRADICTED', 'neutral': 'NOT_ENOUGH_INFORMATION'}

def relabel(r, th):
    """Re-apply the decision rule at threshold th (None = arg-max) from saved raw_scores."""
    top = max(r['raw_scores'], key=r['raw_scores'].get)
    lab = TOP[top]
    return 'NOT_ENOUGH_INFORMATION' if th is not None and r['raw_scores'][top] < th else lab

def threshold_sensitivity(by, thresholds=(None, 0.5, 0.7, 0.9)):
    res = {}
    for th in thresholds:
        key = 'argmax' if th is None else f'{th:.2f}'; res[key] = {}
        for c in COND:
            cnt = collections.Counter(); cor = 0
            for r in by[c]:
                p = relabel(r, th); cnt[p] += 1; cor += p == r['expected_label']
            res[key][c] = {'correct': cor, 'n': len(by[c]), 'ENTAILED': cnt['ENTAILED'],
                           'CONTRADICTED': cnt['CONTRADICTED'], 'NOT_ENOUGH_INFORMATION': cnt['NOT_ENOUGH_INFORMATION']}
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('pred'); ap.add_argument('--reps', type=int, default=10000)
    ap.add_argument('--seed', type=int, default=20261201); a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.pred, encoding='utf-8')]
    by = collections.defaultdict(list)
    for r in rows: by[r['condition']].append(r)
    clusters = sorted({r['evidence_key'] for r in rows})
    rng = random.Random(a.seed)
    draws = [[rng.choice(clusters) for _ in clusters] for _ in range(a.reps)]
    out = {'predictions': a.pred, 'reps': a.reps, 'seed': a.seed, 'n_clusters': len(clusters), 'conditions': {}}
    for c in COND:
        g = collections.defaultdict(list)
        for r in by[c]: g[r['evidence_key']].append(r)
        def stat(f):
            vals = []
            for d in draws:
                s = [r for k in d for r in g.get(k, [])]
                if s: vals.append(sum(f(r) for r in s) / len(s))
            return [round(pct(vals, .025), 4), round(pct(vals, .975), 4)]
        n = len(by[c]); cor = sum(r['correct'] for r in by[c]); ent = sum(r['predicted_label']=='ENTAILED' for r in by[c])
        out['conditions'][c] = {'n': n, 'correct': cor, 'accuracy': round(cor/n,4), 'accuracy_ci95': stat(lambda r: r['correct']),
                                'entailed': ent, 'entailed_rate_ci95': stat(lambda r: r['predicted_label']=='ENTAILED'),
                                'n_provisions': len(g)}
    idx = {c: {r['benchmark_id']: r for r in by[c]} for c in COND}
    pairs = {}
    for x, y in [('bare_original','labelled_original'),('bare_original','bare_hypothesis_normalized'),
                 ('bare_hypothesis_normalized','labelled_original'),('labelled_original','labelled_hypothesis_normalized')]:
        t = collections.Counter((idx[x][k]['correct'], idx[y][k]['correct']) for k in idx[x])
        b, cc = t[(True,False)], t[(False,True)]
        p = min(1.0, 2*sum(math.comb(b+cc,i) for i in range(min(b,cc)+1))/2**(b+cc)) if b+cc else 1.0
        same_label = sum(idx[x][k]['predicted_label']==idx[y][k]['predicted_label'] for k in idx[x])
        pairs[f'{x}__vs__{y}'] = {'both_correct': t[(True,True)], 'only_first': b, 'only_second': cc,
                                  'neither': t[(False,False)], 'exact_mcnemar_p': round(p,4), 'identical_labels': same_label}
    out['paired'] = pairs
    out['threshold_sensitivity'] = threshold_sensitivity(by)
    print(json.dumps(out, indent=1))

if __name__ == '__main__': main()
