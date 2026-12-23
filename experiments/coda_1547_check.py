"""Second clock scan, covariance plane, tree matching and integer loss."""
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import median
import runpy
import sys

import numpy as np
from scipy.spatial import cKDTree

S = 10**9


def axis(m, offset, t, rate):
    width = 10//rate
    start = 10*(t-12)-offset//10
    def samples(field):
        return m[field][start:start+220].reshape(-1, width)
    if start < 0 or start+220 > len(m['head']):
        return
    h = np.angle(np.exp(1j*samples('head')).sum(1))
    p = samples('pitch').sum(1)/width
    vec = np.array([np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)])
    if not np.isfinite(vec).all():
        return
    n = 12*rate
    past = vec[:, :n]
    w, e = np.linalg.eigh(past @ past.T)
    if w[1] < 4*w[0]:
        return
    deviation = np.rad2deg(np.arcsin(abs(e[:, 0] @ vec).clip(0, 1)))
    if deviation[n-1] > 8:
        return
    span = np.rad2deg(np.arccos((past[:, 0] @ past).clip(-1, 1))).max()
    walked = np.rad2deg(np.arccos((past[:, :-1]*past[:, 1:]).sum(0).clip(-1, 1))).sum()
    run = longest = 0
    for value in deviation[n:]:
        run = run+1 if value > 8 else 0
        longest = max(run, longest)
    return span, longest >= 2*rate, [span/30, walked/60, np.linalg.norm(deviation[:n])/np.sqrt(n)/8,
                                    deviation[n-1]/8]


def construct(api, data, day, b, shift, rate, limit):
    check = api['other']
    l, r, c = api['PAIRS'][day]
    offsets = {day+l: 0, day+r: c+100*shift}
    a = next(k for k in offsets if k != b)
    u, v = [data[k][0]+offsets[k]*10**7 for k in (a, b)]
    selected, cues, medians = [], [], []
    for t in range(max(u[0], v[0])//S+60, u[-1]//S+3):
        if (t-60)*S < max(u[0], v[0]):
            continue
        if any(bisect_right(x, t*S) == bisect_right(x, (t-60)*S) for x in (u, v)):
            continue
        i = bisect_right(u, (t-1)*S)
        if i < 6 or u[i-1] <= (t-2)*S:
            continue
        cue = u[i-5]-u[i-6] > 1500000000
        if not cue and t%10:
            continue
        g = list(np.diff(u[i-5:i]))
        if min(g) < 200000000 or max(g) > 1500000000 or check['common'](u, v, t):
            continue
        selected.append(t)
        cues.append(cue)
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
        result = axis(data[b][1], offsets[b], t, rate)
        if result is None or result[0] < limit:
            continue
        _, hit, features = result
        roll = B[3][i, 8:20]
        theta = np.r_[roll[0], (np.diff(roll)+180)%360-180].cumsum()
        info.append((t, cues[i], np.sign(B[0][i, 19]-B[0][i, 14]), hit))
        def count(x, end):
            return (bisect_right(x, end*S)-bisect_right(x, (end-10)*S))/10
        f = [x[i] for x in own]+[count(v, t), *features, np.std(theta)/30]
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
    count = np.ones(len(test), int)
    for x, y in training:
        d, j = cKDTree(x).query(test, k=13, p=1)
        for i in np.flatnonzero(d[:, 11] == d[:, 12]):
            j[i] = np.argsort(abs(x-test[i]).sum(1), kind='stable')[:13]
        count += y[j[:, :12]].sum(1)
    return count


def errors(y, shared, own):
    scaled = np.column_stack([19*shared+26, 20*shared, 20*own])
    return (520*y[:, None]-scaled)**2/(520**2)


if __name__ == '__main__':
    methods = runpy.run_path(sys.argv[1])
    folder = Path(sys.argv[2])
    api = runpy.run_path(str(folder/'coda_1219.py'))
    api['other'] = runpy.run_path(str(folder/'coda_1219_check.py'))
    methods['run'](api, api['load'](*map(Path, sys.argv[3:])), construct, votes, rotate, errors)
