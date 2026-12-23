"""Post hoc: is a tag's own side tied to the moment of a call, or to the minutes around it?

Usage: python3 -I experiments/which-ear/moment.py S19A.csv S06_DIR
E3 again with every call moved by a small fixed time. A response to a call must fade when the
moment is wrong by half a minute. A side that belongs to the situation must not.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(3)
tags = s.read(sys.argv[1], sys.argv[2])
for who in ("others", "own"):
    null = {(t.name, k): np.array([t.score(k, who, o) for o in rng.uniform(60, 600, 600) * rng.choice([-1, 1], 600)]) for t in tags for k in ("Roll", "Turn")}
    fake = {}
    for t in tags:
        z = []
        for k in ("Roll", "Turn"):
            n = null[t.name, k]
            n = n[np.isfinite(n)]
            if np.isfinite(t.score(k, who, 0)) and len(n):
                z.append(np.abs(rng.choice(n, 4000) - n.mean()) / n.std())
        if z:
            fake[t.name] = np.mean(z, 0)
    base = np.mean(list(fake.values()), 0)
    for move in (-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60):
        v = []
        for t in tags:
            z = []
            for k in ("Roll", "Turn"):
                n = null[t.name, k]
                n = n[np.isfinite(n)]
                x = t.score(k, who, move)
                if np.isfinite(x) and len(n):
                    z.append(abs(x - n.mean()) / n.std())
            if z:
                v.append(np.mean(z))
        print(f"calls of {who:6} moved {move:+3} s: size of side {np.mean(v):.3f}, far shifts {base.mean():.3f}  p {(1 + np.sum(base >= np.mean(v))) / 4001:.4f}")
