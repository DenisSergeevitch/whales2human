"""The checks named in the plan, and below the line what was chosen after the score. checks.py S06"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import who_waits as w  # noqa: E402


def line(name, tags, near=w.NEAR, far=w.FAR, value=None, keep=lambda x: True):
    c = [x for x in w.cases(tags, near, far) if keep(x)]
    r = w.ranks(value or {t: v[:, 1] - v[:, 0] for t, v in tags.items()})
    got, null = w.score(c, r), w.chance(c, r, np.random.default_rng(20261222), 1999)
    p = w.judge(got, null)
    print(f"  {name:28s} {len(c):2d} cases; first {got[0]:.2f}, p {p[0]:.3f}; second {got[1]:.2f}, p {p[1]:.3f}")


tags = w.load(sys.argv[1])
line("as planned", tags)
for f in (600., 1200.):
    line(f"gaps up to {f / 60:.0f} min", tags, far=f)
for d in sorted({t[:8] for t in tags}):
    line(f"without {d}", tags, keep=lambda x, d=d: x[0][:8] != d)
for s in (5., 25.):
    plain = w.stays
    w.stays = lambda tag, p, fs, s=s: plain(tag, p, fs, s)
    line(f"surface at {s:.0f} m", w.load(sys.argv[1]))
    w.stays = plain
before = {}
for t, v in tags.items():
    rest, dive = v[:, 1] - v[:, 0], np.r_[np.nan, v[1:, 0] - v[:-1, 1]]
    ok = ~np.isnan(dive)
    fit = np.polyfit(dive[ok], rest[ok], 1) if ok.sum() >= 4 else (0, rest.mean())
    before[t] = np.where(ok, rest - np.polyval(fit, np.where(ok, dive, 0)), rest - rest.mean())
line("less the dive before", tags, value=before)
print("after the score")
c = w.cases(tags)
rest = {t: v[:, 1] - v[:, 0] for t, v in tags.items()}
rng = np.random.default_rng(20261222)


def left(q):
    return np.array([abs(q[b][j] + g - q[a][i]) for a, i, b, j, g in c]) / 60


null = [left({t: rng.permutation(v) for t, v in rest.items()}) for _ in range(4999)]
got = left(rest)
print(f"  they left a median {np.median(got):.1f} min apart, by chance {np.median([np.median(x) for x in null]):.1f}, p {(1 + sum(np.median(x) <= np.median(got) for x in null)) / 5000:.4f}")
k = [(x <= 1).sum() for x in null]
print(f"  within a minute {(got <= 1).sum()} of {len(c)}, by chance {np.mean(k):.1f}, p {(1 + sum(x >= (got <= 1).sum() for x in k)) / 5000:.4f}")
print(f"  the first was gone before the second came in {sum(rest[a][i] < g for a, i, _, _, g in c)}, the second left first in {sum(rest[a][i] > g + rest[b][j] for a, i, b, j, g in c)}")
print("  each case, gap of arrivals, rest of the first and of the second, minutes, and their own medians:")
for a, i, b, j, g in c:
    print(f"    {a[2:]} then {b[2:]}: {g / 60:.1f}; {rest[a][i] / 60:.1f} ({np.median(rest[a]) / 60:.1f}); {rest[b][j] / 60:.1f} ({np.median(rest[b]) / 60:.1f})")
