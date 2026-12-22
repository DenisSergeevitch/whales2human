"""Independent recount from nominal clock grids, cumulative pressure and local marks."""
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat

pairs = [('sw14_119a', 'b', 1870.17), ('sw15_061b', 'c', 3833.84),
         ('sw15_078a', 'b', 1224.22), ('sw15_090a', 'b', 1449.72)]
limits = {'061b': 26830, '078a': 35600, '090b': 32485, '119a': 33470, '119b': 31620}
times = {name: [] for a, b, _ in pairs for name in (a, a[:-1]+b)}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, t, name, _ = line.split()
        if name[1:-1] in times:
            times[name[1:-1]].append(float(t))


def read(tag, off):
    mat = loadmat(Path(sys.argv[2])/(tag+'prh10.mat'), variable_names=['p'])
    z = mat['p'].flatten().astype(float)
    jumps = np.flatnonzero(~np.isfinite(z[1:]) | ~np.isfinite(z[:-1]) | (abs(np.diff(z)) > 5))
    end = min((z.size-1)/10, limits.get(tag[5:], 1e9))-30
    marks = np.unique(times[tag])
    rows = {}
    for tick in range(180, int(end+off)+1, 30):
        t = tick-off
        ix = int(np.floor(10*t))
        if ix < 1809 or ((jumps >= ix-1809) & (jumps < ix)).any():
            continue
        def depth(j):
            return sum(z[j-9:j+1])/10
        a, b, c = np.searchsorted(marks, [t-60, t-30, t], side='right')
        if depth(ix) < 150 or b-a < 10:
            continue
        ok = (t+60 <= end and c-b >= 5 and
              not ((jumps >= ix) & (jumps < ix+600)).any() and
              min(depth(ix)-depth(ix-q) for q in (300, 600)) >= -5)
        rows[tick] = (c-b == 0, ok, ok and depth(ix)-depth(ix+600) >= 20)
    return rows


for a, last, offset in pairs:
    x, y = read(a, 0), read(a[:-1]+last, offset)
    hits = [(u[k][0], v[k][2]) for k in x.keys() & y.keys()
            for u, v in [(x, y), (y, x)] if v[k][1]]
    print(a, len(hits), np.sum(hits, axis=0), sum(bool(f and g) for f, g in hits))
