"""After the review of T-2843: the author's own check of three of its points, with the planned program. NumPy.
    python3 -I experiments/marmoset-call-again/corrections.py DATA TABLE     # TABLE is the S19A table of T-2637
All of it was chosen after the score. The reviewer's separate programs are review_check.py and review_attack.py.
"""
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marmosets as Q  # noqa: E402
S, T = Q.S, Q.T
root, table = sys.argv[1:3]
rng = np.random.default_rng(2843)


def within(D, oth, lo, hi, end=0):
    """Pairs in which another starts between lo and hi s after the start (end=0) or the end (end=1) of her first call,
    and more than 0.15 s before the start of her second."""
    a, b, out = D.at["a"][end], D.at["b"][0], np.zeros(D.n, bool)
    for k, o in enumerate(oth):
        i = np.flatnonzero(D.sess == k)
        if len(o) and len(i):
            s, stop = np.sort(o[:, 0]), b[i] - S.JOINT
            out[i] = np.searchsorted(s, np.minimum(a[i] + hi, stop)) > np.searchsorted(s, np.minimum(a[i] + lo, stop))
    return out


W = S.Data(S.sessions(S.load(table)))
print(f"1. Whales, {W.n} pairs of T-2637: when does another whale's coda start? Counted from the START of her first coda")
moved = [W.moved(rng) for _ in range(500)]
for lo, hi in ((.15, 1), (1, 2), (2, 3), (3, 5), (5, 10), (10, 30)):
    null = np.array([within(W, m, lo, hi).sum() for m in moved])
    x, y = np.percentile(null, [2.5, 97.5])
    print(f"   {lo:>4} to {hi:>2} s: {within(W, W.oth, lo, hi).sum():3d} pairs; others moved in time {null.mean():.0f} ({x:.0f} to {y:.0f})")

D = T.data(T.cage(root, "real"))
F = Q.Fast(D, Q.bank(D, rng, 200))
quiet, gap = F.M[0, :, 0] == 1, np.array([q[5] for q in D.pairs])
print("2. Cage, planned model, without the quick runs of calls")
for least in (0, 1.5):
    i = gap > least
    e = F.effects(D.y, i, slice(0, 1))[0, 0]
    us = sorted(set(F.u))
    j = np.array([F.effects(D.y, i & (F.u != u), slice(0, 1))[0, 0] for u in us])
    m = len(j)
    w = Q.t975(m) * np.sqrt((m - 1) / m * np.sum((j - j.mean()) ** 2))
    print(f"   silence over {least} s: unanswered {int(D.y[i & quiet].sum())}/{(i & quiet).sum()}, answered {int(D.y[i & ~quiet].sum())}/{(i & ~quiet).sum()}, "
          f"{100 * e:+.1f} ({100 * (e - w):+.1f} to {100 * (e + w):+.1f})")

fast = within(D, D.oth, 0, 1, 1) & ~quiet
null = np.mean([within(D, D.moved(rng), 0, 1, 1).sum() for _ in range(200)])
real = 1 - null / fast.sum()
print(f"3. Cage: the mate calls within 1 s after the end of hers in {fast.sum()} answered pairs, {null:.0f} by chance. "
      f"So about {fast.sum() - null:.0f} real quick answers, {100 * (fast.sum() - null) / (~quiet).sum():.0f}% of {(~quiet).sum()} answered pairs")
print("   A reaction planted after real quick answers only, on top of her real calls. 100 trials a row, planned rule")
for d in (-.1, -.2, -.3, -.5, -.6, .1, .2, .3, .35):
    to = float(d > 0)
    room = (D.y[fast] != to).mean()
    r = []
    for _ in range(100):
        y = D.y.copy()
        y[fast & (rng.random(D.n) < real) & (y != to) & (rng.random(D.n) < abs(d) / room)] = to
        r.append(F.judge(y))
    old = Counter(x[0] for x in r)
    print(f"   {100 * d:+4.0f} points of repeats: effect {100 * np.mean([x[2] for x in r]):+.1f}; planned yes above 5 points "
          f"{sum(x[3] == 'above 5' for x in r)}%; T-2637's own rule: " + ", ".join(f"{k} {v}%" for k, v in old.most_common()))
