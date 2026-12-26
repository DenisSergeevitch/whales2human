"""Second program, no shared code. recount.py S06 retag.csv

Change of course of each whale from one ten minutes to the next (no forecast, only the angle between them). Agreement: cosine of the
difference of the two whales' changes, counted once per ten minutes that do not overlap. Compared: windows with a coda begun in
the ten minutes before against windows without, inside each date. Chance: the labels of a date are moved along its windows."""
import glob
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat

START = {"061b": 0, "061c": 3833.84, "078a": 0, "078b": 1224.22, "078c": 2466.84, "090a": 0, "090b": 1449.72, "091a": 0, "091b": 2011.47}
D = pd.read_csv(sys.argv[2], usecols=["Tag", "TsTo"], encoding="utf-8-sig")
course, talk = {}, {}
for k, s in START.items():
    m = loadmat(glob.glob(f"{sys.argv[1]}/*{k}prh*.mat")[0], variable_names=["pitch", "head", "fs", "p"])
    f = int(round(float(m["fs"].item())))
    n = len(m["p"].ravel()) // f
    if k == "078c":
        n = 16346
    v = np.cos(m["pitch"].ravel()[:n * f]) * np.exp(1j * m["head"].ravel()[:n * f])
    v = np.nan_to_num(v.reshape(-1, f).mean(1))
    t = np.arange(n) + s + (np.arange(n) > 6432) * (11.23 if k == "091a" else 0)
    course[k] = pd.Series(v).groupby((t // 600).astype(int)).agg(["sum", "count"])
    c = D[D.Tag == "sw" + k].TsTo.to_numpy(float)
    talk.setdefault(k[:3], []).append(c + s + (c > 6432) * (11.23 if k == "091a" else 0))
rows = []
for d in talk:
    said = set((np.concatenate(talk[d]) // 600).astype(int))
    names = [k for k in course if k[:3] == d]
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            A, B = (x[x["count"] > 550]["sum"] for x in (course[a], course[b]))
            for w in A.index:
                if w + 1 in A.index and w in B.index and w + 1 in B.index:
                    x, y = np.angle(A[w + 1] / A[w]), np.angle(B[w + 1] / B[w])
                    rows.append((d, a + b[-1], w, np.cos(x - y), w in said))
Q = pd.DataFrame(rows, columns=["date", "pair", "w", "agree", "said"])


def diff(q, said):
    u = said - pd.Series(said, index=q.index).groupby(q.pair).transform("mean")
    return (u * q.agree).sum() / (u * u).sum()


rng, real = np.random.default_rng(4), diff(Q, Q.said.astype(float))
null = []
span = {d: (g.w.min(), g.w.max() + 1) for d, g in Q.groupby("date")}
lab = {(d, w): s for d, w, s in zip(Q.date, Q.w, Q.said)}
for _ in range(1999):
    s = {d: rng.integers(3, b - a - 2) for d, (a, b) in span.items()}
    x = np.array([lab.get((d, (w - span[d][0] + s[d]) % (span[d][1] - span[d][0]) + span[d][0]), False) for d, w in zip(Q.date, Q.w)], float)
    null.append(diff(Q, x))
null = np.array(null)
print(f"{len(Q)} windows, {int(Q.said.sum())} after codas; agreement of the two changes {Q.agree.mean():+.3f}; after codas less without {real:+.3f}, labels moved {null.mean():+.3f} (to {np.percentile(null, 95):+.3f}), p {(1 + (null >= real).sum()) / 2000:.4f}")
for d, g in Q.groupby("date"):
    print(f"  {d}: after codas {g.agree[g.said].mean():+.2f} ({int(g.said.sum())}), without {g.agree[~g.said].mean():+.2f} ({int((~g.said).sum())})")
