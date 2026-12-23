"""Separate interval scan, posture extraction, extrapolations, votes and loss."""
from collections import defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial import cKDTree

S = 10**9


def construct(api, data, day, b, shift):
    check = api['other']
    l, r, c = api['PAIRS'][day]
    offsets = {day+l: 0, day+r: c+100*shift}
    a = next(k for k in offsets if k != b)
    u, v = [data[k][0]+offsets[k]*10**7 for k in (a, b)]
    times, flags, medians = [], [], []
    for t in range(0, min(u[-1], v[-1])//S+1, 8):
        if (t-60)*S < max(u[0], v[0]) or (t+8)*S > min(u[-1], v[-1]):
            continue
        i = u.searchsorted((t-1)*S+1)
        if i < 9 or u[i-1] <= (t-3)*S:
            continue
        g = list(np.diff(u[i-9:i]))
        if min(g) < 200000000 or max(g) > 1500000000 or check['common'](u, v, t):
            continue
        def close(gaps):
            return sum(abs(x-y) <= 20000000 for x, y in zip(gaps, gaps[1:]))
        times.append(t)
        flags.append(close(g[-4:]) > close(g[:4]))
        medians.append(sum(sorted(g)[3:5])/(2*S))
    q = np.array(times)
    ok = np.ones(len(q), bool)
    features = {}
    for k in (a, b):
        p = check['seconds'](data[k][1], offsets[k], q)
        old = check['seconds'](data[k][1], offsets[k], q-12)
        ok &= check['valid'](*p) & np.isfinite(sum(old)[:, :20]).all(1)
        features[k] = check['posture'](*p)

    info, design, errors = [], [], []
    for i in np.flatnonzero(ok):
        t = q[i]
        z = p[0][i]
        s = 3*z[19]-2*z[15]
        l = (3*z[19]-z[3])/2
        if abs(s-l) <= 2 or not np.isfinite(z[27]):
            continue
        ds, dl = abs(s-z[27]), abs(l-z[27])
        ps = abs(3*z[11]-2*z[7]-z[19])
        pl = abs((3*z[11]-old[0][i, 7])/2-z[19])
        info.append((t, flags[i], np.sign(s-l), np.sign(z[19]-z[3]), ds < dl,
                     abs(s-l) > 3, ps >= pl))
        errors.append((ds, dl))
        def count(track, end):
            return (track.searchsorted(end*S+1)-track.searchsorted((end-10)*S+1))/10
        own = [x[i] for x in features[b]]+[count(v, t), (s-l)/5, abs(s-l)/5,
                                           (z[19]+z[11])/2-z[15], ps/5, pl/5]
        design.append(own+[x[i] for x in features[a]]+[medians[i], count(u, t-10)])
    return np.array(info, int), np.array(design), np.array(errors)


def subsets(m):
    groups = defaultdict(list)
    rotated = np.zeros(len(m), bool)
    for i in range(len(m)):
        groups[tuple(m[i, 2:4])].append(i)
    for group in groups.values():
        for i, idx in enumerate(group):
            rotated[idx] = m[group[i-1], 1]
    return rotated


def votes(test, training):
    count = np.ones(len(test), int)
    for x, y in training:
        d, j = cKDTree(x).query(test, k=13, p=1)
        for i in np.flatnonzero(d[:, 11] == d[:, 12]):
            j[i] = np.argsort(abs(x-test[i]).sum(1), kind='stable')[:13]
        count += y[j[:, :12]].sum(1)
    return count


def cost(y, shared, own):
    votes = np.array([19*shared+26, 20*shared, 20*own, 19*shared,
                      np.full(len(y), 520), np.zeros(len(y))])
    return ((votes.T-520*y[:, None])**2)/(520**2)


if __name__ == '__main__':
    methods = runpy.run_path(sys.argv[1])
    folder = Path(sys.argv[2])
    api = runpy.run_path(str(folder/'coda_1219.py'))
    api['other'] = runpy.run_path(str(folder/'coda_1219_check.py'))
    methods['run'](api, api['load'](*map(Path, sys.argv[3:])), construct, votes, subsets, cost)
