"""Chosen after the score. checks.py clall.txt [seconds of silence, default 300] [companions or strangers]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import first_click_cue as f  # noqa: E402

h = f.h
clicks = f.cs.read(Path(sys.argv[1]))
f.SILENT = int(sys.argv[2]) if sys.argv[2:] else 300
days = h.FAR if sys.argv[3:] == ["strangers"] else h.NEAR
rng = np.random.default_rng(20261222)
f.cs.shared = lambda x, y: np.array([])         # only labels a start as heard on both lists; not needed here


def count(moved):
    rows = []
    for d, groups in days.items():
        g2 = [{t: o + (rng.choice([-1, 1]) * rng.uniform(1200, 5400) if k and moved else 0) for k, (t, o) in enumerate(g.items())} for g in groups]
        rows += f.joint(clicks, g2, d)
    left = {d: [r[2] - r[3] / f.FAST for r in rows if r[0] == d and np.isfinite(r[3])] for d in days}
    return left


def cut(left):
    v = np.array([x for q in left.values() for x in q])
    return [len(v), (v < 0).sum(), (v >= 0).sum(), ((v >= 0) & (v < 60)).sum(), ((v >= 60) & (v < 180)).sum(), (v >= 180).sum()]


real, luck = count(False), [count(True) for _ in range(999)]
got, null = cut(real), np.array([cut(q) for q in luck])
print(f"silence of {f.SILENT} s, {'whales 5 to 54 km apart' if days is h.FAR else 'companions'}")
for name, g, n in zip(("joint starts", "left before the first click", "could have left after it", "  within 1 min", "  1 to 3 min", "  later"), got, null.T):
    print(f"  {name:28s} {g:3d}, by luck {n.mean():5.1f}, as many in {(1 + (n >= g).sum()) / 1000:.3f}")
if days is h.NEAR:
    late = np.array([[sum(x >= 0 for x in q[d]) for d in days] for q in luck])
    own = np.array([sum(x >= 0 for x in real[d]) for d in days])
    p = [(1 + ((late.sum(1) - late[:, k]) >= own.sum() - own[k]).sum()) / 1000 for k in range(len(days))]
    print("  could have left after it, without one date: p " + ", ".join(f"{d[2:]} {v:.3f}" for d, v in zip(days, p)))
