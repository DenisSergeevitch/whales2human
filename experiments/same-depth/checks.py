"""The checks named in the plan, and below the line what was chosen after the score. checks.py S06"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import same_depth as s  # noqa: E402


def line(name, tags, share=s.SHARE, f=np.log, keep=lambda c, t: True, unit=""):
    c = [x for x in s.cases(tags, share) if keep(x, tags)]
    d = s.differences(c, {t: f(v[:, 2]) for t, v in tags.items()})
    v = s.score(c, d)
    v = v[~np.isnan(v)]
    print(f"  {name:28s} {len(c):2d} cases, {len(v)} pairs: {v.mean():+.3f}{unit}, p {s.flip(v):.3f}; every case alike {np.nanmean(d):+.3f}")


tags = s.load(sys.argv[1])
line("as planned", tags)
for x in (.3, .7):
    line(f"overlap of {x:.0%}", tags, share=x)
line("metres", tags, f=lambda x: x, unit=" m")
for d in sorted({t[:8] for t in tags}):
    line(f"without {d}", tags, keep=lambda c, t, d=d: c[0][:8] != d)
line("begun within two minutes", tags, keep=lambda c, t: abs(t[c[0]][c[1], 0] - t[c[2]][c[3], 0]) <= 120)
plain = s.dives


def greatest(tag, p, fs):
    v = plain(tag, p, fs)
    for r in v:
        a = r[0] - s.ADD[tag]
        b = r[1] - s.ADD[tag]
        at, n = s.SKIP.get(tag, (np.inf, 0))
        a, b = (x - n if x - n > at else x for x in (a, b))
        r[2] = p[int(a * fs):int(b * fs) + 1].max()
    return v


s.dives = greatest
line("greatest depth", s.load(sys.argv[1]))
s.dives = plain
print("after the score")
c, z = s.cases(tags), {t: np.log(v[:, 2]) for t, v in tags.items()}
d = s.differences(c, z)
for k in sorted({x + y for x, _, y, _ in c}):
    i = [n for n, (x, _, y, _) in enumerate(c) if x + y == k]
    now = [abs(z[c[n][0]][c[n][1]] - z[c[n][2]][c[n][3]]) for n in i]
    print(f"  {k[2:9]} {k[14:]}: {len(i)} cases, apart now {np.exp(np.mean(now)) - 1:.0%}, against neighbours {np.nanmean(d[i]):+.3f}")
rng = np.random.default_rng(20261222)
now = np.mean([abs(z[x][i] - z[y][j]) for x, i, y, j in c])
null = [np.mean([abs(q[x][i] - q[y][j]) for x, i, y, j in c]) for q in ({t: rng.permutation(v) for t, v in z.items()} for _ in range(4999))]
print(f"  against any dive of the day: apart now {np.exp(now) - 1:.0%}, by chance {np.exp(np.mean(null)) - 1:.0%}, p {(1 + sum(x <= now for x in null)) / 5000:.4f}")
