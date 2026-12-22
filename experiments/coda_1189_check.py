"""T-1189. Independent event, outcome, neighbour and score calculation."""
from bisect import bisect_right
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
    path = np.unwrap(h, period=360)
    north = (abs(np.diff(h[:, :20] % 360)) > 180).any(1)
    results = {}

    def save(name, mask, label, features, pre, side):
        trigger = 3 if name == 'sector' else 2
        rows = np.stack((q, now == trigger, sham == trigger, label, pre, side, north), axis=1)
        results[name] = (rows[mask].astype(int),
                         np.stack(own+features+extra, axis=1)[mask])

    def turn(i):
        start, mid, end = path[:, i-2:i+1].T
        return (((start < mid) & (mid < end)) | ((end < mid) & (mid < start))) & (abs(end-start) >= 2)

    def shallow(length):
        return (np.max(abs(p[:, :length]), axis=1) <= 60) & np.isfinite(path[:, :length]).all(1)

    reference = path[:, :20]
    minimum = np.amin(reference, axis=1)
    maximum = np.amax(reference, axis=1)
    sign = np.sign(path[:, 19]-path[:, 18])
    exit_side = np.zeros(len(q))
    for i in range(29, 19, -1):
        exit_side[path[:, i] >= maximum+10] = 1
        exit_side[path[:, i] <= minimum-10] = -1
    label = np.select((exit_side == sign, exit_side == -sign), (0, 1), default=2)
    save('sector', turn(19) & shallow(30), label,
         [(path[:, 19]-minimum)/30, (maximum-path[:, 19])/30, sign], turn(17), sign)

    anchor = (path[:, 0]+path[:, 1]+path[:, 2])/3
    delta = path-anchor[:, None]
    sign = np.sign(delta[:, 19])
    stays = np.ptp(path[:, :3], axis=1) <= 5

    def returning(i):
        high = np.max(delta[:, :i+1], axis=1) >= 30
        low = np.min(delta[:, :i+1], axis=1) <= -30
        pos = (sign == 1) & high & (delta[:, i] > 0) & (delta[:, i] < delta[:, i-1])
        neg = (sign == -1) & low & (delta[:, i] < 0) & (delta[:, i] > delta[:, i-1])
        return stays & (pos | neg)

    after = delta[:, 20:35]*sign[:, None]
    across = np.max(np.lib.stride_tricks.sliding_window_view(after, 2, axis=1), axis=2)
    label = np.select((across.min(1) <= -10, after.min(1) <= 0), (0, 1), default=2)
    travelled = np.where(sign > 0, maximum-path[:, 19], path[:, 19]-minimum)
    save('overshoot', returning(19) & shallow(35), label,
         [delta[:, 19]/30, travelled/30], returning(17), sign)

    for name, lag in [('pressure', 0), ('inverted', 0), ('earlier', -1), ('later', 1)]:
        if shift != 0 and name != 'pressure':
            continue
        angle = -p if name == 'inverted' else p

        def descent(i):
            return ((angle[:, i-2:i+1].max(1) < 0) & (z[:, i] > z[:, i-1]) &
                    (z[:, i-1] > z[:, i-2]))

        label = np.full(len(q), 2)
        for i in range(34, 19, -1):
            if i > 20:
                up = (z[:, i] < z[:, i-1]) & (z[:, i-1] < z[:, i-2])
                label[up] = 0
            label[angle[:, i+lag] >= 0] = 1
        valid_end = np.isfinite(z[:, 20:35]+angle[:, 20+lag:35+lag]).all(1)
        slopes = np.sign(np.diff(angle[:, :20]))
        flips = np.sum((slopes[:, :-1] * slopes[:, 1:]) == -1, axis=1)
        save(name, descent(19) & valid_end, label,
             [z[:, 19]-z[:, 18], z[:, 18]-z[:, 17], (angle[:, 19]-angle[:, 18])/10,
              flips/10], descent(17), np.zeros_like(q))
    return results


def check(test, train, meta):
    losses = []
    for width in (test.shape[1]-6, test.shape[1]):
        votes = np.ones((len(test), 3))
        for rows, labels in train:
            count = min(12, len(rows))
            if not count:
                continue
            tree = cKDTree(rows[:, :width])
            d, idx = tree.query(test[:, :width], k=range(1, count+2), p=1)
            for pos in np.flatnonzero(np.isclose(d[:, count-1], d[:, count], atol=1e-10, rtol=0)):
                dist = abs(rows[:, :width]-test[pos, :width]).sum(axis=1)
                idx[pos, :count] = np.argsort(dist, kind='stable')[:count]
            votes += np.eye(3)[labels[idx[:, :count]]].sum(1)
        probability = votes / votes[0].sum() if len(votes) else votes
        choices = [probability]
        if width == test.shape[1]:
            for flag in (1, 2):
                updated = probability.copy()
                active = meta[:, flag] == 1
                updated[active] *= .96
                updated[active, 0] += .04
                choices.append(updated)
        for p in choices:
            losses.append(1 - 2*p[np.arange(len(p)), meta[:, 3]] + np.square(p).sum(1))
    return np.stack(losses, axis=1)[:, [2, 1, 0, 3]]


def test_cut(shared, data):
    # Post-score examples. Preserve extent explicitly, then remove later marks
    # and flatten later motion. Labels can change but predictors must not.
    cases = [('sector', 'sw15_078b', 13734), ('overshoot', 'sw14_119b', 9070),
             ('pressure', 'sw15_090a', 2431)]
    for key, b, q in cases:
        day = b[:-1]
        left, right, cs = shared['PAIRS'][day]
        results = []
        for modified in (False, True):
            local = {}
            for tag, offset in ((day+left, 0), (day+right, cs*S//100)):
                times, m = data[tag]
                cut = q*S - offset
                start, stop = cut-60*S, cut+20*S
                keep = (times > start) & (times < stop)
                if modified:
                    keep &= times <= cut
                    m = {name: m[name].copy() for name in ('p', 'head', 'pitch', 'roll')}
                    index = (cut + S//10 - 1)//(S//10)
                    for channel in m.values():
                        channel[index:] = 0
                local[tag] = np.r_[start, times[keep], stop], m
            results.append(shared['arm_rows'](local, day, 0, b)[key])
        (before, x), (after, altered) = results
        assert len(before) == len(after) == 1 and before[0, 1] == 1
        assert np.array_equal(x, altered)
        assert np.array_equal(np.delete(before, 3, 1), np.delete(after, 3, 1))
        print('cut', key, b, q, before[0, 3], after[0, 3])


if __name__ == '__main__':
    shared = runpy.run_path(sys.argv[1])
    inputs = shared['load'](*map(Path, sys.argv[2:5]))
    if '--cut' in sys.argv:
        test_cut(shared, inputs)
    else:
        shared['run'](inputs, rebuild, check)
