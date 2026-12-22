"""T-1219. Rebuild windows, counts, shifts and predictions separately from the main analysis."""
from bisect import bisect_right
from fractions import Fraction
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial import cKDTree

S = 10**9


def triggers(times, clock):
    # Index regular runs by their final mark.
    steps = np.diff(times)
    windows = np.lib.stride_tricks.sliding_window_view(steps, 4)
    good = np.flatnonzero((windows.min(1) >= 200000000) &
                          (windows.max(1) <= 1500000000)) + 4
    valid = np.zeros(len(times)+1, bool)
    valid[good+1] = True
    fast = np.zeros_like(valid)
    fast[good+1] = (100*(steps[good-1]+steps[good-2]) <=
                    85*(steps[good-3]+steps[good-4]))
    j = np.searchsorted(times, clock*S+1)
    elapsed = clock*S-times[j-1]
    code = np.zeros(len(j), int)
    code[valid[j] & (elapsed < 7*S)] = 1
    code[(code == 1) & (elapsed >= 2*S)] = 2
    code[(code == 1) & fast[j]] = 3
    return code


def common(a, b, q):
    pairs = [t[bisect_right(t, (q-20)*S):bisect_right(t, q*S)] for t in (a, b)]
    count = max(4, (min(map(len, pairs))+4)//5)
    distances = np.subtract.outer(*pairs).ravel()
    distances = np.sort(distances[(distances >= -3*S) & (distances <= 3*S)])
    return (distances[count-1:]-distances[:1-count] <= 4000000).any()


def seconds(data, offset, q):
    # Align the grid by integer centiseconds. Make the entire local trace first.
    phase = -(offset//10) % 10
    n = (len(data['p'])-phase)//10
    rows = []
    for field in ('p', 'pitch', 'head', 'roll'):
        values = data[field][phase:phase+n*10].reshape(n, 10)
        if field == 'p':
            rows.append(values.mean(1))
        elif field == 'pitch':
            rows.append(np.degrees(values.sum(1)/10))
        else:
            rows.append(np.degrees(np.arctan2(np.sin(values).sum(1),
                                              np.cos(values).sum(1))))
    grid = q[:, None] + np.arange(-20, 16) - (offset + 10*phase)//100
    grid[(grid < 0) | (grid >= n)] = n
    return [np.append(v, np.nan)[grid] for v in rows]


def valid(z, p, h, r):
    return np.isfinite((z+p+h+r)[:, :20]).all(1) & (z[:, 19] >= 100)


def posture(z, p, h, r):
    step = np.diff(np.unwrap(h[:, 17:20], period=360))
    return [z[:, 19]/500, (z[:, 19]-z[:, 14])/10, p[:, 19]/45,
            np.sin(np.radians(r[:, 19])), step[:, 1]/10, step[:, 0]/10]


def rebuild(data, day, shift, b):
    local = {'sw14_119': {'a': 0, 'b': 187017},
             'sw15_078': {'b': 0, 'c': 124262},
             'sw15_090': {'a': 0, 'b': 144972}}[day]
    order = [day+name for name in local]
    a = next(k for k in order if k != b)
    offset = {order[0]: 0, order[1]: local[order[1][-1]] + shift*100}
    u, v = [data[k][0]+offset[k]*10000000 for k in (a, b)]
    grid = np.arange(max(u[0], v[0])//S, min(u[-1], v[-1])//S+1)
    grid = grid[((grid-60)*S >= max(u[0], v[0])) & ((grid+20)*S <= min(u[-1], v[-1]))]
    q = grid[triggers(u, grid-1) != 0]
    q = np.array([t for t in q if not common(u, v, t)])
    first = seconds(data[a][1], offset[a], q)
    second = seconds(data[b][1], offset[b], q)
    use = valid(*first) & valid(*second)
    q = q[use]
    z, p, h, r = (m[use] for m in second)
    extra = [col[use] for col in posture(*first)]
    count = np.searchsorted(v, q*S+1)-np.searchsorted(v, (q-10)*S+1)
    own = posture(z, p, h, r) + [count/10]
    now, sham = [triggers(u, q-lag) for lag in (1, 31)]
    path = np.cumsum(np.column_stack((h[:, 0], (np.diff(h)+180)%360-180)), axis=1)

    lower, upper = path[:, :20].min(1), path[:, :20].max(1)
    step = np.diff(path[:, 17:20])
    candidate = ((step.prod(1) > 0) & (abs(step.sum(1)) >= 2) &
                 (upper-lower >= 10) & (np.max(abs(p[:, :35]), axis=1) <= 60) &
                 np.isfinite(path[:, :35]).all(1))
    meta, design, shifts = [], [], []
    for i in np.flatnonzero(candidate):
        start = (q[i]-20)*S
        marks = v[bisect_right(v, start):bisect_right(v, start+35*S)]-start
        locations = (marks-1)//S
        history = locations[locations < 20]
        future = locations[locations >= 20]-20
        if len(history) < 4 or len(future) == 0:
            continue
        length = upper[i]-lower[i]
        u = (path[i, :35]-lower[i])/length
        edge = (u < .25) | (u > .75)
        old = edge[history].mean()-edge[:20].sum()/20
        extra_b = [(path[i, 19]-lower[i])/30, (upper[i]-path[i, 19])/30,
                   old, edge[:20].sum()/20]
        design.append([v[i] for v in own]+extra_b+[v[i] for v in extra])
        first = history[history < 10]
        last = history[history >= 10]
        prior = -2
        if len(first) and len(last):
            d1 = Fraction(int(edge[first].sum()), len(first))-Fraction(int(edge[:10].sum()),10)
            d2 = Fraction(int(edge[last].sum()), len(last))-Fraction(int(edge[10:20].sum()),10)
            prior = int(np.sign(d2-d1))
        mask = edge[20:]
        shifted = (future[:, None]-np.arange(15))%15
        shifts.append(mask[shifted].mean(0)-mask.mean())
        meta.append([q[i], now[i] == 3, sham[i] == 3, prior,
                     len(future), mask.sum(), mask[future].sum()])
    return np.array(meta, dtype=int), np.array(design), np.array(shifts)


def neighbours(test, train):
    estimates = []
    for x, y in train:
        tree = cKDTree(x)
        d, _ = tree.query(test, k=12, p=1)
        hits = tree.query_ball_point(test, d[:, -1]+1e-9, p=1)
        values = []
        for point, choices in zip(test, hits):
            distance = np.abs(x[choices]-point).sum(1)
            take = np.array(choices)[np.lexsort((choices, distance))[:12]]
            assert len(take) == 12
            values.append(y[take].mean())
        estimates.append(values)
    return np.mean(estimates, axis=0)


def cut(data):
    # Post-score check at an actual counterexample, on a held date.
    b, q = 'sw15_090a', 27447
    def row():
        meta, design, shifts = rebuild(data, b[:-1], 0, b)
        i, = np.flatnonzero(meta[:, 0] == q)
        return meta[i, :4], design[i], shifts[i, 0]
    old = row()
    v, channels = data[b]
    channels['head'][10*q:10*(q+15)] = 0
    keep = (v <= q*S) | (v > (q+15)*S)
    data[b] = np.sort(np.append(v[keep], (q+1)*S)), channels
    new = row()
    assert np.array_equal(old[0], new[0]) and np.array_equal(old[1], new[1])
    assert old[2] != new[2]
    print('cut', b, q, old[2], new[2], 'identical predictors')


if __name__ == '__main__':
    api = runpy.run_path(sys.argv[1])
    data = api['load'](*map(Path, sys.argv[2:5]))
    if sys.argv[5:] == ['--cut']:
        cut(data)
    else:
        api['run'](data, rebuild, neighbours)
