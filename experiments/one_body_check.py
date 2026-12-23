"""Alternative single-pass binning on nominal clocks, no bisect."""
import sys
from collections import defaultdict
from math import ceil, isfinite
from statistics import median

clocks = {'sw19_248a': 0, 'sw19_248b': 6586, 'sw19_241a': 0, 'sw19_241b': 4230}
marks = defaultdict(dict)
with open(sys.argv[1]) as data:
    next(data)
    for line in data:
        _, t, name, z = line.split()
        k = name.strip('"')
        if k in clocks:
            marks[k][float(t)+clocks[k]] = float(z if z != 'NA' else 'nan')
minutes = defaultdict(dict)
for tag, rows in marks.items():
    group = defaultdict(list)
    for t, z in sorted(rows.items()):
        group[ceil(t/60)].append((t, z))
    for key, pts in group.items():
        means = []
        for j in range(6):
            bins = [z for t, z in pts if ceil(t/10) == 6*key-j and isfinite(z)]
            if len(bins) >= 3:
                means.append(median(bins))
        if len(means) == 6 and means[0] >= 100:
            gaps = [b[0]-a[0] for a, b in zip(pts, pts[1:])]
            minutes[tag][key] = median(gaps), means
for date in ['sw19_248', 'sw19_241']:
    total = keep = 0
    for key, (x, a) in minutes[date+'a'].items():
        if key*60 > max(marks[date+'a']) or key not in minutes[date+'b']:
            continue
        y, b = minutes[date+'b'][key]
        if max(x, y)/min(x, y) >= 1.1:
            total += 1
            keep += sorted(abs(u-v) for u, v in zip(a, b))[1] >= 20
    print(date, total, keep)
