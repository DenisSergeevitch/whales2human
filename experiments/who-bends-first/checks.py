"""The checks named in the plan, all with the corrected bend, and four on the correction itself. checks.py S06"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corrected as c  # noqa: E402

w = c.w

tags = w.load(sys.argv[1])


def line(name, rows):
    gaps, before = map(np.array, zip(*[w.measure(r) for r in rows]))
    print(f"  {name:28s} {len(rows):2d} pairs, median {np.median(gaps):4.1f} s, within 3 s {(gaps <= 3).sum()}, within 10 s {(gaps <= 10).sum()}, second bent before the first was gone {before.sum()}")


joint = [r for r in w.shared(tags)[0] if r[4]]
line("corrected", joint)
keep = w.BEND
for deg in (-5., -20.):
    w.BEND = deg
    line(f"bend at {-deg:.0f} degrees", [r for r in w.shared(tags)[0] if r[4]])
w.BEND = keep
for a, b in ((60., 20.), (300., 20.), (120., 40.)):
    c.FROM, c.TO, old = a, b, (c.FROM, c.TO)
    line(f"level from {a:.0f} to {b:.0f} s before", [r for r in w.shared(tags)[0] if r[4]])
    c.FROM, c.TO = old
line("without the two shifted", [r for r in joint if max(abs(v[4]) for v in r[3]) < 20])
gone = np.array([abs(r[3][0][2] - r[3][1][2]) for r in joint])
print(f"  no pitch at all: from the first whale below 2 m to the second, median {np.median(gone):.1f} s, within 3 s {(gone <= 3).sum()}, within 10 s {(gone <= 10).sum()}")
for d in sorted({r[0] for r in joint}):
    line(f"without {d}", [r for r in joint if r[0] != d])
for move in (-2, -1, 1, 2):
    line(f"second tag moved by {move:+d} s", [(*r[:3], (r[3][0], tuple(t + move for t in r[3][1][:4])), r[4]) for r in joint])
first = Counter(r[1][int(r[3][1][1] < r[3][0][1])] for r in joint)
print("  first to bend: " + ", ".join(f"{t[2:]} {n}" for t, n in sorted(first.items())))
order = sum((r[3][0][1] < r[3][1][1]) == (r[3][0][3] < r[3][1][3]) for r in joint)
print(f"  the first to bend is also the first below 10 m in {order} of {len(joint)}")
rng = np.random.default_rng(20261222)
for last in (30., 120.):
    w.LAST, old = last, w.LAST
    rank = []
    for r in joint:
        end = min(v[1] for v in r[3])
        k = np.array([w.alike(tags, r, e, last) for e in np.arange(r[2] + last, end - last, 10)])
        if len(k) >= 12:
            rank.append((k < w.alike(tags, r, end, last)).mean())
    w.LAST = old
    print(f"  headings alike in the last {last:.0f} s: rank {np.mean(rank):.2f} ({len(rank)} stays), p {(1 + (rng.random((9999, len(rank))).mean(1) >= np.mean(rank)).sum()) / 10000:.4f}")
now = [w.alike(tags, r, min(v[1] for v in r[3])) for r in joint]
print(f"  mean cosine between the headings in the last minute, median {np.median(now):+.2f}, above .7 in {sum(q > .7 for q in now)} of {len(now)}")
