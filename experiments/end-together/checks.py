"""The checks named in the plan. checks.py S06"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import end_together as e  # noqa: E402

tags = e.load(sys.argv[1])
rng = np.random.default_rng(20261222)
ds = {t: e.dives(t, *v) for t, v in tags.items()}
rows = e.joint(ds)


def line(name, rows, ds, point=2):
    got, null = np.median(e.lags(rows, ds, point)), e.chance(rows, ds, point, rng, 1999)
    print(f"  {name:36s} {len(rows):2d} pairs, median {got:4.1f} min apart, by chance {np.median(null):4.1f}, as near p {(1 + (null <= got + 1e-9).sum()) / 2000:.4f}, as far p {(1 + (null >= got - 1e-9).sum()) / 2000:.4f}")


line("as planned", rows, ds)
for turn in (.7, .9):
    e.TURN, keep = turn, e.TURN
    line(f"turn at {turn:.0%} of the depth", rows, {t: e.dives(t, *v) for t, v in tags.items()}, 1)
    e.TURN = keep
line("begun within 5 min", e.joint(ds, 300), ds)
for d in sorted({r[0] for r in rows}):
    line(f"without {d}", [r for r in rows if r[0] != d], ds)
flat = {}
for t, v in ds.items():
    n = v[:, 2] - v[:, 0]
    k = np.arange(len(n))
    n = n - np.polyval(np.polyfit(k, n, 1), k) + n.mean() if len(n) > 3 else n
    flat[t] = np.c_[v[:, 0], v[:, 1], v[:, 0] + n]
line("a trend over the day taken out", rows, flat)


def match(ds, n=None):
    """Correlation of the two dive times, each whale's own mean taken out."""
    own = {t: (v[:, 2] - v[:, 0]) if n is None else n[t] for t, v in ds.items()}
    x, y = np.array([[own[t][i] - own[t].mean() for t, i in zip(tg, ij)] for _, tg, ij in rows]).T
    return np.corrcoef(x, y)[0, 1]


null = np.array([match(ds, {t: rng.permutation(v[:, 2] - v[:, 0]) for t, v in ds.items()}) for _ in range(4999)])
print(f"  dive times of the two whales, own mean taken out: r {match(ds):+.2f}, p {(1 + (null >= match(ds)).sum()) / 5000:.4f}")
near = e.lags(rows, ds, 2)
print(f"  ends within 1 min in {(near <= 1).sum()}, 2 min {(near <= 2).sum()}, 5 min {(near <= 5).sum()}, 10 min {(near <= 10).sum()} of {len(near)}")
print("  by date, median minutes apart: " + ", ".join(f"{d} {np.median(near[[r[0] == d for r in rows]]):.1f} ({sum(r[0] == d for r in rows)})" for d in sorted({r[0] for r in rows})))
