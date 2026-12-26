"""Planned checks, then the look for a clock error, made after the score. python checks.py DIR"""
import sys

import numpy as np

import rest_together as r

R, P = r.company(sys.argv[1])
rng = np.random.default_rng(5)
say = lambda name, Q, w=r.MAIN: print(f"  {name}: {(v := r.test(Q, rng, w=w))[0]} of {sum(len(p['x']) + len(p['y']) for p in Q)}, chance {v[1].mean():.1f}, p {v[2]:.4f}")
for p in P:
    say(f"only {p['a']} and {p['b']}", [p])
late = 1175018880.0 + 6 * 3600                                          # 27 March 2007 18:08 UTC, the last tagging of the group
say("without the first 6 hours", [{**p, "x": p["x"][p["x"] > late], "y": p["y"][p["y"] > late]} for p in P])
D = r.tags.load(sys.argv[1])
for p in P:
    A, B = R[p["a"]], R[p["b"]]
    A, B = A[np.isin(A[:, 0], p["x"])], B[np.isin(B[:, 0], p["y"])]
    both = np.minimum(A[:, 1][:, None], B[:, 1]) - np.maximum(A[:, 0][:, None], B[:, 0]) > 0
    d = (B[:, 0] - A[:, 0][:, None])[both]
    print(f"  rests that overlap, {p['a']} and {p['b']}: {both.sum()}, second start minus first, s: {np.round(d).astype(int).tolist()}")
print("after the score: the constant clock error that fits best, up to 10 min")
for p in P:
    m = np.arange(-600, 601, 10)
    h = np.array([r.hits(p, k) for k in m])
    far = np.array([max(r.hits(p, c + k) for k in m) for c in np.r_[np.arange(-7200, -1200, 300), np.arange(1500, 7500, 300)]])
    print(f"  {p['a']} and {p['b']}: most hits {h.max()} at {m[h.argmax()]:+d} s; best of as many shifts around a wrong time: {np.mean(far):.1f} on average, as many in {np.mean(far >= h.max()):.0%}")
