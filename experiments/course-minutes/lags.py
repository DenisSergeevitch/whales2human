"""After the score: does one whale's change go with the companion's change earlier or later? lags.py S06 (whole compasses)"""
import sys

import numpy as np

import heading_turn as h

R = {k: v for k, v in h.load(sys.argv[1]).items() if k not in ("sw14_119b", "sw16_133b")}
rng = np.random.default_rng(4)
for w in (300, 600):
    N, _ = h.news(R, w)
    print(f"{w // 60} min windows, agreement when one whale is taken later than the other")
    for lag in (0, 300, 600, 900, 1200, 1800, 2700, 3600):
        d, n = [], []
        for a, b, _ in h.mates(R):
            for x, y in ((a, b), (b, a)):
                k = [t for t in N[x] if t + lag in N[y]]
                A, B = np.array([N[x][t] for t in k]), np.array([N[y][t + lag] for t in k])
                d.append(np.r_[(A * B).sum(), (A * A).sum(), (B * B).sum()])
        s = np.sum(d, 0)
        print(f"  {lag // 60:2d} min: {s[0] / np.sqrt(s[1] * s[2]):+.3f}")
    # both ways apart: is either whale of a pair ahead?
    for a, b, _ in h.mates(R):
        v = []
        for lag in range(-1800, 1801, 300):
            k = [t for t in N[a] if t + lag in N[b]]
            A, B = np.array([N[a][t] for t in k]), np.array([N[b][t + lag] for t in k])
            v.append((A * B).sum() / np.sqrt((A * A).sum() * (B * B).sum()))
        print(f"    {a}-{b[-1]}, second whale from 30 min earlier to 30 min later:", " ".join(f"{x:+.2f}" for x in v))
