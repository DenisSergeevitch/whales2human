"""Slow whales lost by force, and many whales mixed. Announced in plan.md, settings chosen while the score was running.   python3 forced.py

A found whale is left out with a chance that grows with its interval, so that `loss` percent of the whales go for each 1% of slower clicking, on top of what the programs lose."""
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

import sea as S

BASE = dict(lost=1.0, stray=0.0, blur=0.5, near=0, rough=1.0, extra=0.1)
LOSS, PAIRS = (0.6, 1.9, 3.0, 4.0), 4
CASES = [(f"{e:g}% lost for each 1% of slower clicking", e, {}) for e in LOSS] + [("half as many whales again, close to the others", 0, dict(near=1, extra=0.5, blur=1.2)), ("twice as many whales, close to the others", 0, dict(near=1, extra=1.0, blur=1.2)), ("more clicks missed, close to the others", 0, dict(near=1, lost=1.3, extra=0.5, blur=1.2))]


def one(a):
    c, k, n, g = a
    _, loss, o = CASES[c]
    o = dict(BASE, **S.PACES[k], **o)
    F, W = S.real()
    by = defaultdict(list)
    for w in W:
        by[w["file"]["unit"]].append(w["y"])
    low = {u: np.quantile(v, 0.05) for u, v in by.items()}
    stay = lambda w: min(1.0, np.exp(-loss * (w["y"] - low[w["file"]["unit"]])))
    if loss:                                               # so that about as many whales are found
        o["extra"] = (1 + o["extra"]) / np.mean([stay(w) for w in W]) - 1
    G, V = S.sea((700 + n, dict(o, sign=g)))
    if loss:
        V = [w for w, r in zip(V, np.random.default_rng([10, n]).random(len(V))) if r < stay(w)]
    return S.slope(V), len(V), np.mean(abs(np.log(S.looks(G, V) / S.looks(F, W)))), S.likeness(V)


if __name__ == "__main__":
    W = S.real()[1]
    v, d = S.slope(W, reps=S.REPS)
    t = [50 - S.LEVEL / 2, 50 + S.LEVEL / 2]
    print(f"Real slope {v:+.2f}% ({np.percentile(d, t[0]):+.1f} to {np.percentile(d, t[1]):+.1f}). Its upper end reaches 0 when a sea makes {np.percentile(d, t[1]):+.2f}% or more")
    J = [(c, k, n, g) for c in range(len(CASES)) for k in range(2) for n in range(PAIRS) for g in (1, -1)]
    with Pool(S.JOBS) as P:
        A = np.array(P.map(one, J, chunksize=1)).reshape(len(CASES), 2, PAIRS, 2, 4)
    for (name, _, _), a in zip(CASES, A):
        for k, q in enumerate(("pace shared as in the real recordings", "shared more, for days, slower")):
            m = a[k, :, :, 0].mean(1)
            x, y = np.percentile(d - np.random.default_rng(1).normal(m.mean(), m.std(ddof=1) / PAIRS ** 0.5, S.REPS), t)
            z = a[k].mean((0, 1))
            print(f"{name}; {q}: without a link {m.mean():+.2f}% ({m.std(ddof=1) / PAIRS ** 0.5:.2f}); left {v - m.mean():+.1f}% ({x:+.1f} to {y:+.1f}); {z[1]:.0f} whales, distance {z[2]:.3f}, likeness {z[3]:+.2f}", flush=True)
