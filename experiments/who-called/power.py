#!/usr/bin/env python3
"""How likely is a pass? The times and directions of the test are real, the sound is not: every stay and every turn gets the score of a stay or a turn of the practice day, drawn by lot.

    python3 power.py near.csv far.csv [TRIES]

Written before any voice of the test was compared for this question. "Half of the voices say nothing": in half of the cases the score keeps its size but gets a random sign.
"""
import sys
import numpy as np
import whose as W

near, far = sys.argv[1:3]; tries = int(sys.argv[3]) if sys.argv[3:] else 200; by, *_ = W.calls(); V = W.sounds(near); g = np.random.default_rng(1)
P = W.cases({W.PRACTICE: by[W.PRACTICE]}); s = W.score(W.differences(P, V)); ok = np.isfinite(s); stay = np.array([k[4] for k in P]); S, T = s[ok & stay], s[ok & ~stay]
K = W.cases({e: v for e, v in by.items() if e != W.PRACTICE}); turn = np.array([not k[4] for k in K]); print(f"{len(K)} cases outside {W.PRACTICE}, {turn.sum()} turns, {len({k[0] for k in K})} encounters, {len({k[0] for k, t in zip(K, turn) if t})} with turns")
for name, noise in (("as good as on the practice day", 0.), ("half of the voices say nothing", .5), ("no voice says anything", 1.)):
    R = []
    for _ in range(tries):
        D = np.where(turn, g.choice(T, len(K)), g.choice(S, len(K))); D = np.where(g.random(len(K)) < noise, np.abs(D) * g.choice([-1, 1], len(K)), D); c = W.Count(K, D, int(g.integers(1 << 30))); x = c.measures(np.arange(len(K))); L = [c.limits(c.e, 300), c.limits(c.block, 300)]; low = lambda i: min(l[0, i] for l in L); R.append((x[0] >= .75 and low(0) > .5, x[1] >= .75 and low(1) > .6, low(2) > 0, *x[:3]))
    R = np.array(R, float); print(f"{name}: rule 1 is met in {R[:, 0].mean():.0%} of {tries} tries, rule 2 in {R[:, 1].mean():.0%}, rule 3 in {R[:, 2].mean():.0%}. Told apart {R[:, 3].mean():.2f}, right whale {R[:, 4].mean():.0%}, more by the check {100 * R[:, 5].mean():+.1f} of 100")
