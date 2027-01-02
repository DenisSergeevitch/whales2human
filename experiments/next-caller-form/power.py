"""What could score.py see? The real codas and recordings, with invented answers to "who called next". See plan.md.

  python3 -I power.py DATA [studies]        prints only how often the rule gives each verdict. The real next callers are never read.
"""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S

rng = np.random.default_rng(20270101)
rows = [r for r in S.load(sys.argv[1]) if r["next"]]
for r in rows: r["next"] = None                                   # from here on nobody knows who called next
studies = int(sys.argv[2]) if len(sys.argv) > 2 else 200
X = S.table(rows, "timing without R")
rec = np.array([r["rec"] for r in rows]); day = np.array([r["day"] for r in rows]); own = S.own_parts(rows)
keep, high, _ = S.long_codas(rows); sub = [rows[i] for i in keep]
base = X[:, [0, 2, 4, 5, 6]].copy()                               # length, mean gap, share of the first two gaps, unevenness, first against last gap
base[:, 4] = np.log(np.maximum(base[:, 4], 1e-3))
base = np.where(np.isnan(base), np.nanmedian(base, 0), base); base = np.clip((base - base.mean(0)) / base.std(0), -3, 3)


def standard(v): return (v - v.mean()) / (v.std() + 1e-12)


def study(form, place, front=0.):
    """form: pull of the coda's own form (log odds for one standard deviation). place: pull of what is usual for the caller in that recording."""
    z = standard(base @ rng.normal(size=5)); usual = np.zeros(len(z)); luck = np.zeros(len(z)); drift = np.zeros(len(z))
    for i in own.values(): usual[i], luck[i] = z[i].mean(), rng.normal(0, .8)
    for f in np.unique(rec):                                      # a mood that lasts for some codas and has nothing to do with the form
        i = np.where(rec == f)[0]; e = rng.normal(size=len(i)); m = e[0]
        for k, j in enumerate(i): m = m if k == 0 else .9 * m + np.sqrt(1 - .81) * e[k]; drift[j] = .6 * m
    pull = {d: form * max(0., rng.normal(1, .5)) for d in np.unique(day)}
    lin = np.array([pull[d] for d in day]) * z + place * standard(usual) + luck + drift
    h = np.zeros(len(z)); h[keep] = front * (high - .5); lin = lin + h
    lo, hi = -5., 5.
    for _ in range(40):                                           # the share of changes as printed in the preprint, 0.618
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if (1 / (1 + np.exp(-lin - mid))).mean() < .618 else (lo, mid)
    return (rng.random(len(z)) < 1 / (1 + np.exp(-lin - mid))).astype(int)


for name, form, place, front in [("caller and recording only", 0, .7, 0), ("form, the printed edge", .57, 0, .98), ("form, half the printed edge", .33, 0, .49), ("form, three times the printed pull", 1.7, 0, 3)]:
    V, G, A, W, D, E = Counter(), Counter(), [], [], [], []
    for _ in range(studies):
        y = study(form, place, front)
        s, fold = S.forecast(X, y, rec); r = S.within_auc(rows, y, s); g = S.within_gap(sub, y[keep], high)
        V[S.verdict(r, .5, S.FULL_AUC)] += 1; G[S.verdict(g, 0, S.FULL_GAP)] += 1
        A.append(S.mean_auc(y, s, fold)); W.append(r["mean"]); D.append(g["mean"])
        E.append(y[keep][high].mean() - y[keep][~high].mean())
    print(f"{name}: invented AUC {np.mean(A):.3f}, same caller and recording {np.mean(W):.3f} (spread {np.std(W):.3f}) · {dict(V)} · long codas {np.mean(E):+.3f}, same caller and recording {np.mean(D):+.3f} (spread {np.std(D):.3f}) · {dict(G)}", flush=True)
