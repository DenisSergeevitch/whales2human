"""After the score: does one whale come back to its own depth at a place? python one_whale.py DIR"""
import sys

import numpy as np

import same_place as m

d = m.load(sys.argv[1])
D = {w: m.dives(*v) for w, v in d.items()}
D = {w: v for w, v in D.items() if len(v) >= 20}
P = m.places(sys.argv[1], D)
z = np.log(np.concatenate([D[w][:, 2] for w in sorted(D)]))
for w in sorted(D):
    Q = m.Pairs({w: D[w]}, P, who="same")
    if len(Q.a) >= 10:
        s, _, p = Q.test(np.log(D[w][:, 2]), np.random.default_rng(1), 999)
        print(f"  {w} alone, 1 km, 24 h: {s:+.4f}, p {p:.3f}, {Q.v.max() + 1} visit pairs")
for km in (.5, 1, 2, 4):
    for h in (24, 72, 168):
        Q = m.Pairs(D, P, near=km, apart=h, who="same")
        s, _, p = Q.test(z, np.random.default_rng(1), 999)
        print(f"  all, one whale at both visits, {km} km, {h} h: {s:+.4f}, p {p:.3f}, {Q.v.max() + 1} visit pairs")
