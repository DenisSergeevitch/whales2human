"""Separate detection scan, crossing walk, nearest votes and loss."""
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import median
import runpy
import sys

import numpy as np
from scipy.spatial import cKDTree

S = 10**9


def excursions(values):
    cross = [i for i in range(1, len(values)) if (values[i-1] < 0) != (values[i] < 0)]
    if len(cross) < 2:
        return len(cross), 2
    for l, r in zip(cross, cross[1:]):
        if r-l <= 2 and max(abs(v) for v in values[l:r]) <= 5:
            return len(cross), 0
    return len(cross), 1


def construct(api, data, day, b, shift, width):
    check = api['other']
    l, r, c = api['PAIRS'][day]
    offsets = {day+l: 0, day+r: c+100*shift}
    a = next(k for k in offsets if k != b)
    u, v = [data[k][0]+offsets[k]*10**7 for k in (a, b)]
    selected, cues, medians = [], [], []
    for t in range(0, len(data[b][1]['p'])//10+offsets[b]//100+2, 12):
        if (t-60)*S < max(u[0], v[0]):
            continue
        if any(bisect_right(x, t*S) == bisect_right(x, (t-60)*S) for x in (u, v)):
            continue
        i = bisect_right(u, (t-1)*S)
        if i < 5 or u[i-1] <= (t-3)*S:
            continue
        g = list(np.diff(u[i-5:i]))
        if min(g) < 200000000 or max(g) > 1500000000 or check['common'](u, v, t):
            continue
        selected.append(t)
        cues.append((g[0] < g[1] > g[2] < g[3]) or (g[0] > g[1] < g[2] > g[3]))
        medians.append(median(g)/S)
    q = np.array(selected)
    A, B = [check['seconds'](data[k][1], offsets[k], q) for k in (a, b)]
    ready = check['valid'](*A) & check['valid'](*B)
    ready &= np.max(np.abs(A[1][:, :20]), axis=1) <= 60
    ready &= np.max(np.abs(B[1][:, :20]), axis=1) <= 60
    own, shared = [check['posture'](*p) for p in (B, A)]
    info, design = [], []
    for i in np.flatnonzero(ready):
        t = q[i]
        raw = B[3][i, :32]
        if not np.isfinite(raw).all():
            continue
        roll = [raw[0]]
        for d in np.diff(raw):
            roll.append(roll[-1]+(d+180)%360-180)
        center = [sum(roll[j-width+1:j+1])/width for j in range(7, 32)]
        values = [r-m for r, m in zip(roll[7:], center)]
        n, past = excursions(values[:13])
        info.append((t, cues[i], np.sign(B[0][i, 19]-B[0][i, 14]), n, past,
                     *excursions(values[12:])))
        def count(x, end):
            return (bisect_right(x, end*S)-bisect_right(x, (end-10)*S))/10
        f = [x[i] for x in own]+[count(v, t), np.std(roll[7:20])/20,
                                (center[12]-center[0])/20, n/4, past == 0]
        design.append(f+[x[i] for x in shared]+[count(u, t-10), medians[i]])
    return np.array(info, int), np.array(design)


def rotate(m):
    groups = defaultdict(list)
    flags = np.zeros(len(m), bool)
    for i, sign in enumerate(m[:, 2]):
        groups[sign].append(i)
    for ids in groups.values():
        for k, i in enumerate(ids):
            flags[i] = m[ids[k-1], 1]
    return flags


def votes(test, training):
    count = np.ones((len(test), 3), int)
    for x, y in training:
        d, j = cKDTree(x).query(test, k=13, p=1)
        for i in np.flatnonzero(d[:, 11] == d[:, 12]):
            j[i] = np.argsort(abs(x-test[i]).sum(1), kind='stable')[:13]
        for k in range(3):
            count[:, k] += (y[j[:, :12]] == k).sum(1)
    return count


def errors(y, shared, own):
    def loss(v):
        total = v.sum(1)
        return (total**2+(v*v).sum(1)-2*total*v[np.arange(len(y)), y])/total**2
    return np.column_stack([loss(shared*19+[27, 0, 0]), loss(shared), loss(own)])


if __name__ == '__main__':
    methods = runpy.run_path(sys.argv[1])
    folder = Path(sys.argv[2])
    api = runpy.run_path(str(folder/'coda_1219.py'))
    api['other'] = runpy.run_path(str(folder/'coda_1219_check.py'))
    methods['run'](api, api['load'](*map(Path, sys.argv[3:])), construct, votes, rotate, errors)
