"""Decompose held-out day losses from compare.py. No fitting."""
import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, pvariance


def parts(rows, before, after):
    y = [int(r['y']) for r in rows]
    a, b = ([float(r[k]) for r in rows] for k in (before, after))
    ea, eb = ([v - t for v, t in zip(p, y)] for p in (a, b))
    gain = mean(x*x - z*z for x, z in zip(ea, eb))
    offset = mean(ea)**2 - mean(eb)**2
    centered = pvariance(ea) - pvariance(eb)
    spread = pvariance(a) - pvariance(b)
    rate = mean(y)
    alignment = 2 * mean((z-x)*(t-rate) for x, z, t in zip(a, b, y))
    assert abs(gain - offset - centered) < 1e-12
    assert abs(centered - spread - alignment) < 1e-12
    # Post hoc review diagnostic. Match each spread, allowing expansion.
    scale = (pvariance(b)/pvariance(a))**0.5 if pvariance(a) else 1.
    center = mean(a)
    shrunk = [center + scale*(v-center) for v in a]
    matched = pvariance(ea) - pvariance(v-t for v,t in zip(shrunk, y))

    def auc(pred):
        return mean((x > z) + .5*(x == z) for x,t in zip(pred, y) if t
                    for z,u in zip(pred, y) if not u) if len(set(y)) == 2 else None

    print('diagnostic', rows[0]['tag'], len(y), sum(y), scale, matched, auc(a), auc(b))
    return gain, offset, centered, spread, alignment, matched


groups = defaultdict(list)
with (Path(sys.argv[1]) / 'predictions.csv').open() as f:
    for row in csv.DictReader(f):
        if row['split'] == 'day':
            groups[row['panel'], row['tag']].append(row)
print('panel baseline tag n gain offset centered spread alignment matched')
for panel, n in [('manual_history', 800), ('auto_history', 693)]:
    days = sorted((t, g) for (p, t), g in groups.items() if p == panel)
    assert len(days) == 6 and sum(len(g) for _, g in days) == n
    for a, b in [('rhythm', 'rhythm_now'), ('context', 'now')]:
        scores = []
        for tag, rows in days:
            assert len({r['code'] for r in rows}) == len(rows)
            scores.append(parts(rows, a, b))
            print(panel, a, tag, len(rows), *scores[-1])
        print(panel, a, 'mean', n, *map(mean, zip(*scores)))
        for key, col in [('centered', 2), ('alignment', 4)]:
            v = [s[col] for s in scores]
            omissions = [(sum(v)-x)/5 for x in v]
            print(key, 'positive dates', sum(x > 0 for x in v),
                  'omit range', min(omissions), max(omissions))
