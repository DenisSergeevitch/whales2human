"""The checks named in the plan, then more chosen after the score. checks.py S06 retag.csv. Counts only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import last_minute as m  # noqa: E402

rng = np.random.default_rng(20261222)
depth, codas = m.load(sys.argv[1], sys.argv[2])
rows = m.shared(depth)
joint, apart = [r for r in rows if r[4]], [r for r in rows if not r[4]]


def line(name, use, last=m.LAST, sounds=codas):
    hit, luck, up, down = m.score(use, sounds, last, rng, 19999)
    print(f"  {name:42s} {hit.sum():2d} of {len(use):2d}, by luck {luck.sum():4.1f}, as many p {up:.4f}, as few p {down:.4f}")


print("planned")
line("as planned", joint)
for w in (30, 120, 300):
    line(f"last {w} s", [r for r in joint if r[3] - r[2] >= w], w)
for s in (5, 25):
    line(f"surface above {s} m", [r for r in m.shared(depth, s) if r[4]])
for g in (10, 30, 120):
    line(f"together within {g} s", [r for r in m.shared(depth, together=g) if r[4]])
for d in sorted({r[0] for r in joint}):
    line(f"without {d}", [r for r in joint if r[0] != d])
keep, m.SKIP = m.SKIP, {}
raw = m.load(sys.argv[1], sys.argv[2])
line("clock without the skipped seconds", [r for r in m.shared(raw[0]) if r[4]], sounds=raw[1])
m.SKIP = keep
old = m.stays


def also_unknown(tag, p, fs, surface=m.SURFACE):
    """Also the stay in which the tag was put on, from the first sample."""
    got = old(tag, p, fs, surface)
    up, deep = np.flatnonzero(p < surface), np.flatnonzero(p >= m.DEEP)[0]
    first = float(m.common(tag, (up[up < deep][-1] + 1) / fs))
    return got if got and got[0][1] == first else [(float(m.common(tag, 0)), first)] + got


m.stays = also_unknown
line("with stays that began before the tag", [r for r in m.shared(depth) if r[4]])
m.stays = old
line("apart, no comparison possible", apart)
who = {"the first to leave": 0, "the other": 0, "neither wearer": 0}
for d, tags, begin, end, _, first in joint:
    last = [(t, mine, tag) for tag in tags if tag in codas for t, mine in codas[tag] if max(begin, end - 60) < t <= end]
    if last:
        made = {tag for t, mine, tag in last if mine}
        who["the first to leave" if made == {first} else "the other" if made and first not in made else "neither wearer" if not made else "the other"] += 1
print("  stays with a coda in the last minute, by marked wearers: " + str({k: v for k, v in who.items() if v}))

print("after the score")
edges = (0, 60, 120, 180, 300, 600, 1e9)
silent = []
for r in joint:
    w = m.heard(codas, r[1])
    w = w[(w >= r[2]) & (w <= r[3])]
    if len(w):
        silent.append(r[3] - w[-1])
count = np.histogram(silent, edges)[0]
print("  last coda before leaving together, minutes: " + ", ".join(f"{n} {c}" for n, c in zip(("0-1", "1-2", "2-3", "3-5", "5-10", "over 10"), count)))
early = sum(((w := m.heard(codas, r[1])) > r[3]) @ (w <= r[3] + 120) > 0 for r in joint)
print(f"  a coda in the two minutes after the first whale left: {early} of {len(joint)}")
some = np.array([((w := m.heard(codas, r[1])) >= r[2]) @ (w <= r[3]) > 0 for r in rows])
yes, long, day = np.array([r[4] for r in rows]), np.array([r[3] - r[2] for r in rows]), np.array([r[0] for r in rows])
print(f"  any coda in the stay (seen before the plan): together {some[yes].sum()} of {yes.sum()}, apart {some[~yes].sum()} of {(~yes).sum()}")


def within_days(use, n=9999):
    got, null = (some & yes)[use].sum(), []
    for _ in range(n):
        s = some.copy()
        for d in sorted(set(day[use])):
            k = np.flatnonzero(use & (day == d))
            s[k] = s[rng.permutation(k)]
        null.append((s & yes)[use].sum())
    return got, np.mean(null), (1 + (np.array(null) >= got).sum()) / (n + 1)


print("    codas dealt out again within each date: {} joint stays with codas, by luck {:.1f}, p {:.4f}".format(*within_days(np.ones(len(rows), bool))))
print("    the same, only stays of 9 min or more: {} joint stays with codas, by luck {:.1f}, p {:.4f}".format(*within_days(long >= 540)))
print(f"    median length of a stay: together {np.median(long[yes]) / 60:.0f} min, apart {np.median(long[~yes]) / 60:.0f} min")
