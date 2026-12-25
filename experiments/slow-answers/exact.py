"""Added on 24 December 2026, after the score and @DenisSergeevitch's review. Chance counted exactly over every pair and
every three callers instead of 4,000 draws: with and without rule 4 of plan.md (one sound heard from two directions is no
hit), and with and without a caller drawn twice.

    python3 -I exact.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import answers as A  # noqa: E402

R = A.read()
C = A.cases(R)
WEEK = np.array([r["minute"] // 10080 for r in C])
HIT = np.array([A.soon(r["rows"][None])[0] for r in C])


def donors(long, day, alike):
    """Callers of other days in recordings of that length, and their weights: every caller, or every recording, alike"""
    rows, w = [], []
    for r in R:
        if r["long"] == long and len(r["rows"]) and r["rows"][:, 0].min() >= A.SEEN and r["minute"] // 1440 != day:
            rows.extend(r["rows"])
            w.extend([1 / len(r["rows"]) if alike == "recordings" else 1.] * len(r["rows"]))
    return np.array(rows), np.array(w)


def exact(k, x, w, rule4, twice):
    """Chance that some two of k drawn callers begin at most 60 s apart"""
    near = abs(x[:, None, 0] - x[None, :, 0]) <= A.SOON
    if rule4:
        near &= ~((abs(x[:, None, 0] - x[None, :, 0]) < 8) & (abs(x[:, None, 1] - x[None, :, 1]) < 8)
                  & (abs(np.log(x[:, None, 2] / x[None, :, 2])) < 0.02))
    may = np.ones(near.shape) if twice else 1. - np.eye(len(x))
    miss = may * ~near
    if k == 2:
        return 1 - w @ miss @ w / (w @ may @ w)
    three = lambda m: np.einsum("i,j,k,ij,jk,ik->", w, w, w, m, m, m, optimize=True)  # noqa: E731
    return 1 - three(miss) / three(may)


print(f"{len(C)} recordings, {HIT.sum()} hits, {sum(len(r['rows']) > 2 for r in C)} with three callers")
for rule4 in (True, False):
    for twice in (True, False):
        for alike in ("callers", "recordings"):
            known = {}
            for r in C:
                key = r["long"], r["minute"] // 1440, len(r["rows"])
                if key not in known:
                    known[key] = exact(key[2], *donors(*key[:2], alike), rule4, twice)
            q = np.array([known[r["long"], r["minute"] // 1440, len(r["rows"])] for r in C])
            word, yes, yes2, no, no2 = A.decide(HIT, q, WEEK)
            print(f"{'rule 4 kept' if rule4 else 'rule 4 left out'}, a caller {'can' if twice else 'cannot'} be drawn twice, {alike} "
                  f"alike: {q.sum():.2f} by chance, p {yes:.3f} ({yes2:.3f} without the week that helps most); "
                  f"as few if a third answered {no:.3f} ({no2:.3f}); {word}")
