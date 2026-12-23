"""Recount all nominal matching minutes by brute force on screened bins."""
import math
import sys
from collections import defaultdict
from statistics import median, pstdev

pairs = [('sw14_119a', 'b', 1870.17), ('sw15_061b', 'c', 3833.84),
         ('sw15_090a', 'b', 1449.72), ('sw18_140a', 'b', 2093.46),
         ('sw21_215a', 'b', 13570.05), ('sw19_241a', 'b', 4230)]
shift = {k: 0 for k, _, _ in pairs}
shift.update({k[:-1]+v: lag for k, v, lag in pairs})
raw = defaultdict(dict)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, t, name, z = line.split()
        tag = name.strip('"')
        if tag in shift:
            raw[tag].setdefault(float(t)+shift[tag], float(z if z != 'NA' else 'nan'))


def group(tag):
    bins = defaultdict(list)
    for t, z in sorted(raw[tag].items()):
        bins[math.ceil(t/60)].append((t, z))
    for m, rows in bins.items():
        t = [x for x, _ in rows]
        vs = [[z for x, z in rows if math.ceil(x/10) == 6*m-j and math.isfinite(z)]
              for j in range(6)]
        if min(map(len, vs)) < 3 or median(vs[0]) < 100:
            continue
        gaps = [y-x for x, y in zip(t, t[1:])]
        yield m, (t, gaps, list(map(median, vs)))


for a, last, _ in pairs:
    x, y = dict(group(a)), dict(group(a[:-1]+last))
    hits, total = [], 0
    for m in sorted(x.keys() & y.keys()):
        ta, ga, za = x[m]
        tb, gb, zb = y[m]
        if m*60 > max(raw[a]) or max(median(ga), median(gb))/min(median(ga), median(gb)) < 1.1:
            continue
        if sorted(abs(u-v) for u, v in zip(za, zb))[1] < 20:
            continue
        total += 1
        for i in range(len(ta)-7):
            p = ga[i:i+7]
            if min(p) < .2 or max(p) > 1.5 or pstdev(p) < .01:
                continue
            if any(abs(ta[i]-tb[j]) <= 3 and all(.2 <= gb[j+k] <= 1.5 and
                   abs(gb[j+k]-p[k]) <= .002 for k in range(7)) for j in range(len(tb)-7)):
                hits.append(m)
                break
    print(a, total, hits)
