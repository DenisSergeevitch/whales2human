"""Post hoc checks on dive_in_step.py, written after its score.

checks.py S06 clall.txt s19a.csv

1. Known dates without the minutes near any sound both tags recorded (clicks from S429C, codas from S19A).
2. Known dates without any one date. 3. Known against unused dates: every way of calling three of the eight dates unused.
4. Sounds each pair shares at its scored clock and, for comparison, at wrong ones. Prints no click or call times.
"""
import csv
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dive_in_step as d  # noqa: E402

folder, clall, table = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
old, new = d.pairs(folder, d.OLD), d.pairs(folder, d.NEW)
offset = {t: o for g in (*d.OLD.values(), *d.NEW.values()) for t, o in g.items()}
clicks, codas = defaultdict(set), defaultdict(list)
with open(clall) as f:
    next(f)
    for line in f:
        _, s, tag, _ = line.replace('"', "").split()
        if tag in offset:
            clicks[tag].add(float(s))
clicks = {t: np.array(sorted(c)) for t, c in clicks.items()}
with open(table) as f:
    for r in csv.DictReader(f):
        try:
            n = int(float(r["nClicks"]))
        except ValueError:
            continue
        tag = next((t for t in offset if t[-4:] == r["Tag"][-4:]), None)
        if tag and n >= 4:
            codas[tag].append((float(r["TsTo"]), np.array([float(r[f"ICI{i}"] or 0) for i in range(1, min(n, 41))])))


def lags(a, b):
    """(time on a's own clock, a minus b) for each run of four click gaps, or whole coda, equal to 2 ms on both tags."""
    out = []
    if a in clicks and b in clicks:
        ga, gb = (np.lib.stride_tricks.sliding_window_view(np.diff(clicks[t]), 4) for t in (a, b))
        order = np.argsort(gb[:, 0])
        lo, hi = np.searchsorted(gb[order, 0], ga[:, 0] - .002), np.searchsorted(gb[order, 0], ga[:, 0] + .002)
        for i in np.flatnonzero((ga.min(1) > .15) & (ga.max(1) < 3) & (np.ptp(ga, axis=1) > .02)):
            k = order[lo[i]:hi[i]]
            for j in k[(np.abs(gb[k] - ga[i]) < .002).all(1)]:
                out.append((clicks[a][i], clicks[a][i] - clicks[b][j]))
    heard = [(s, s - u) for s, x in codas[a] for u, y in codas[b] if len(x) == len(y) and np.abs(x - y).max() < .002]
    return np.array(out).reshape(-1, 2), np.array(heard).reshape(-1, 2)


def show(label, dates):
    got, z = d.mean(dates, lambda p: (0, 0)), d.null(dates, d.anywhere, 1999)
    print(f"  {label}: {got:+.3f}, p {(1 + (z >= got).sum()) / 2000:.4f}")


print("1. known dates, minutes near a sound on both tags left out")
shared = {}
for v in old.values():
    for a, b, *_ in v:
        c, k = lags(a, b)
        want = offset[b] - offset[a]
        c, k = c[np.abs(c[:, 1] - want) < 3], k[np.abs(k[:, 1] - want) < 15]     # 091a's two clocks differ by 11 s
        shared[a, b] = np.unique((np.r_[c[:, 0], k[:, 0]] + offset[a]) // 60)
plain = d.phi


def away(width):
    def phi(p, i=0, j=0):
        a, b, (oa, x, _), (ob, y, _), s, e = p
        x, y = np.roll(x, i)[s - oa:e - oa], np.roll(y, j)[s - ob:e - ob]
        near = shared[a, b]
        ok = np.abs(np.arange(s, e)[:, None] - near).min(1) > width if len(near) else np.ones(e - s, bool)
        x, y = x[ok], y[ok]
        return np.corrcoef(x, y)[0, 1] if len(x) >= 60 and x.std() and y.std() else np.nan
    return phi


for width in (20, 45, 60):
    d.phi = away(width)
    show(f"more than {width} min away", old)
    print("     " + ", ".join(f"{p[0][-4:]}/{p[1][-1]} {d.phi(p):+.2f}" for v in old.values() for p in v))
d.phi = plain

print("2. known dates without one date")
for day in old:
    show(f"without {day}", {k: v for k, v in old.items() if k != day})

print("3. known against unused")
value = np.array([np.nanmean([d.phi(p) for p in v]) for v in (*old.values(), *new.values())])
gaps = []
for pick in combinations(range(8), 3):
    rest = [i for i in range(8) if i not in pick]
    gaps.append(value[rest].mean() - value[list(pick)].mean())
real = value[:5].mean() - value[5:].mean()
print(f"  difference {real:+.3f}; {sum(g >= real - 1e-9 for g in gaps)} of {len(gaps)} ways of picking three dates give as much")

print("4. sounds on both tags of a pair at its scored clock (clicks within 3 s, codas within 15 s), and the most within 3 s of any clock over 60 s away")
for v in (*old.values(), *new.values()):
    for a, b, *_ in v:
        row, want = [], offset[b] - offset[a]
        for m, width in zip(lags(a, b), (3, 15)):
            x = np.sort(m[:, 1])
            far = x[np.abs(x - want) > 60]
            wrong = (np.searchsorted(far, far + 3, "right") - np.arange(len(far))).max() if len(far) else 0
            row.append(f"{(np.abs(x - want) < width).sum()} (wrong clock up to {wrong})")
        print(f"  {a[-4:]}/{b[-1]}: clicks {row[0]}, codas {row[1]}")
