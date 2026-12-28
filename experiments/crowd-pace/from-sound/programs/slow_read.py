"""c) Counting. Whales of one recording are alike in tempo, and a slower whale is found less often. Together that gives slow whales less counted company, without any crowd effect. How large is this false slope?

    python3 slow_read.py REPO        REPO: the repository. Reads slow.*.pkl of slow.py in the current folder

1. Loss: whales found in all recordings against the stretch of time, in % for each 1% of slower clicking; whole days drawn anew.
2. The false slope. Linear: loss times the mean over whales of z * (sum of the others' z) / (1 + others) / ln 2, over the mean square of centred log2(1 + others); z is the log interval centred within its recorder.
   Check by drawing: whales of the published table are taken out by lot, once regardless of tempo and once with a chance that falls with the interval; the difference of the two slopes, over 300 draws.
   Slow whales are then also missing as rows. That works the other way, because very slow whales are mostly alone; the last number holds both and is the one that counts for the slope of the page.
The likeness is taken from the published table, so it may hold some of a real effect of company, and whales that were never found are not in it."""
import glob
import pickle
import sys
import numpy as np
import pandas as pd
F = np.array([0.9, 1.0, 1.1, 1.2]); D = [x for f in sorted(glob.glob("slow.*.pkl")) for x in pickle.load(open(f, "rb"))]; N = np.array([x[2] for x in D], float); rng = np.random.default_rng(0)
days, i = np.unique([r + n.split(".")[1][:8] for r, n, _ in D], return_inverse=True); S = np.array([np.bincount(i, N[:, k]) for k in range(4)]).T; B = rng.integers(len(days), size=(4000, len(days)))
loss = lambda n, p, q: -np.log(n[..., q] / n[..., p]) / np.log(F[q] / F[p])
print(len(D), "recordings,", len(days), "days; whales found with time stretched by", F, ":", N.sum(0).astype(int))
for p, q in ((0, 2), (1, 2), (1, 3), (0, 3)): v = loss(S[B].sum(1), p, q); print(f"  {F[p]} to {F[q]}: {loss(N.sum(0), p, q):.2f}% fewer whales for each 1% of slower clicking (95%: {np.percentile(v, 2.5):.2f} to {np.percentile(v, 97.5):.2f})")
e, eb = loss(N.sum(0), 0, 2), loss(S[B].sum(1), 0, 2)
A = pd.read_csv(sys.argv[1] + "/experiments/crowd-pace/atlantic.csv.gz", dtype=dict(day=str)); A = A[A.region == "Off Virginia to Florida"].copy(); A["y"] = np.log(A.interval)
def parts(t):
    g = t.groupby(["recorder", "recording"]); z = t.y - t.y.groupby(t.recorder).transform("mean"); n = g.y.transform("size"); x = np.log2(n); x = x - x.groupby(t.recorder).transform("mean"); o = z.groupby([t.recorder, t.recording]).transform("sum") - z
    return z * o / n / np.log(2), x * x, x * z
def slope(t, w=None):
    """log interval on log2(1 + others) within the recorder; w: weight of a whale as a row, not as company"""
    x, y, r, w = np.log2(t.groupby(["recorder", "recording"]).y.transform("size")).values, t.y.values, np.unique(t.recorder, return_inverse=True)[1], np.ones(len(t)) if w is None else w
    m = lambda v: (np.bincount(r, w * v) / np.bincount(r, w))[r]; x, y = x - m(x), y - m(y); return (w * x * y).sum() / (w * x * x).sum()
for name, t in (("AMAR384 and AMAR705 at Blake Escarpment", A[A.recorder.isin(["bleAMAR384", "bleAMAR705"])]), ("all 22 recorders", A)):
    t = t.reset_index(drop=True); c, xx, _ = parts(t); d, j = np.unique(t.recorder + t.day, return_inverse=True); C, X = np.bincount(j, c), np.bincount(j, xx); k = rng.integers(len(d), size=(4000, len(d))); f = c.sum() / xx.sum(); fb = C[k].sum(1) / X[k].sum(1); v = -100 * fb * eb
    z = (t.y - t.y.groupby(t.recorder).transform("mean")).values; w = []
    for _ in range(300): u = rng.random(len(t)); q = u < 0.7 * np.exp(-e * z); s0 = slope(t[u < 0.7]); w.append((slope(t[q], np.exp(e * z[q])) - s0, slope(t[q]) - s0))
    print(f"{name}: false slope {-100 * f * e:+.2f}% for each doubling (95%: {np.percentile(v, 2.5):+.2f} to {np.percentile(v, 97.5):+.2f}), = {100 * f:.2f} times the loss; by drawing {100 * np.mean(w, 0)[0]:+.2f}% (company alone), {100 * np.mean(w, 0)[1]:+.2f}% (company, and slow whales missing as rows too)")
