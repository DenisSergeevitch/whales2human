"""Recount via per-second slices and crossed times. Also check pre-existing descent."""
from math import floor
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.io import loadmat

p = Path(sys.argv[1])
with (p/'deployments.csv').open() as f:
    limits = {r['tag']: (int(r['on_whale_s']), int(r['off_whale_s'])) for r in csv.DictReader(f)}


def depth(tag):
    data = loadmat(p/'S06'/(tag+'prh10.mat'), variable_names=['p', 'fs'])
    assert data['fs'].item() == 10
    lo, hi = limits[tag]
    return np.r_[np.full(lo, np.nan), data['p'].flatten()[10*lo:10*hi:10]].astype(float)


def segment(z, t, follow):
    if t < 60 or t+follow >= len(z):
        return False
    return np.max(np.abs(np.diff(z[t-60:t+follow+1]))) <= 5


for date, lag in [('078', 1224.22), ('090', 1449.7), ('100', 2751)]:
    first, second = [depth('sw15_'+date+k) for k in 'ab']
    rows = []
    for x, y, d in ((first, second, lag), (second, first, -lag)):
        for t in range(60, len(x)):
            if not (x[t] > 2 and max(x[t-15:t]) <= 2 and segment(x, t, 0)):
                continue
            j = floor(t-d)
            if not segment(y, j, 30) or y[j] > 2:
                continue
            growing = y[j] > y[j-5]
            peers = [k for k in range(j-180, j+181, 60) if k != j and segment(y, k, 30)
                     and y[k] <= 2 and abs(y[k]-y[j]) <= 1 and (y[k] > y[k-5]) == growing]
            if peers:
                actual = max(y[j+1:j+31]) > 2
                chance = sum(int(max(y[k+1:k+31]) > 2) for k in peers)/len(peers)
                rows.append((actual, chance, growing))
    print(date, len(rows), np.sum(rows, axis=0))
    keep = [r for r in rows if not r[2]]
    print('post hoc, not deepening', len(keep), np.sum(keep, axis=0))
