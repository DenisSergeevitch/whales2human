"""Apply the original DSWP acoustic fits to one Azores deployment."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
from math import log
import runpy
import sys

import numpy as np
from scipy.io import loadmat

old = runpy.run_path(str(Path(__file__).with_name('count_dispersion.py')))
MAT = '8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004'


def rates(t, eps=0.):
    grid = np.arange(0., t[-1], .05)
    start = np.searchsorted(t, grid-.15-eps)
    stop = np.searchsorted(t, grid+.15+eps)
    return np.median(1/np.diff(t)), np.convolve(stop-start, np.ones(5), 'valid').max()/1.5


def definitions(root):
    manifest = old['load'](root/'data/manifest.csv',
                           'd261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d')
    pins = {r['path']: r['sha256'] for r in manifest}
    times = defaultdict(list)
    clicks = 'data/dswp/buzz_clicks.csv'
    for row in old['load'](root/clicks, pins[clicks]):
        seq = times[row['event_id']]
        assert int(row['click_index']) == len(seq)+1
        seq.append(float(row['click_time_from_buzz_start_s']))
    events = 'data/dswp/buzz_events.csv'
    checks = []
    for row in old['load'](root/events, pins[events]):
        if not row['median_click_rate_hz'] or not row['max_click_rate_hz']:
            continue
        t = np.array(times[row['event_id']])
        med, peak = rates(t)
        reported = float(row['max_click_rate_hz'])
        checks.append([abs(med-float(row['median_click_rate_hz'])) < 1e-6,
                       abs(peak-reported) < 1e-6])
        if not checks[-1][1]:
            assert rates(t, -1e-9)[1]-1e-6 <= reported <= rates(t, 1e-9)[1]+1e-6
    print('DSWP labels, median and peak matches', len(checks), np.sum(checks, axis=0))


def external(path, eps=0., invert=False, disjoint=False):
    if sha256(path.read_bytes()).hexdigest() != MAT:
        raise ValueError(path)
    rows = loadmat(path, simplify_cells=True)['whale']
    result = []
    count = 0
    for u in rows:
        d = u['dive_no']
        if not np.isfinite(u['buzz_no']):
            assert not np.any(np.isfinite(u['buzz_start']))
            continue
        trains = [u['CLbuzz']] if u['buzz_no'] == 1 else u['CLbuzz']
        assert len(trains) == u['buzz_no']
        count += len(trains)
        features = {}
        last = -1.
        for idx, train in enumerate(trains, 1):
            marks = np.asarray(train, dtype=float).ravel()
            assert len(marks) == np.atleast_1d(u['buzz_no_cl'])[idx-1]
            assert last < marks[0]
            last = marks[-1]
            assert abs(marks[0]-np.atleast_1d(u['buzz_start'])[idx-1]) < 1e-7
            assert abs(marks[-1]-np.atleast_1d(u['buzz_end'])[idx-1]) < 1e-7
            t = marks-marks[0]
            if not np.isfinite(t).all() or not (np.diff(t) > 0).all():
                continue
            grid = np.arange(0., t[-1], .05)
            if len(grid) < 5:
                continue
            rate, peak = rates(t, eps)
            gaps = [v-u for u, v in zip(marks, marks[1:])]
            assert abs(rate-median(1/delta for delta in gaps)) < 1e-7
            # Independent direct membership and scalar rolling sum.
            raw = [np.count_nonzero((t >= g-.15-eps) & (t < g+.15+eps)) for g in grid]
            assert abs(peak-max(sum(raw[i:i+5]) for i in range(len(raw)-4))/1.5) < 1e-9
            if invert:
                rate = 1/median(gaps)
            features[idx] = log(t[-1]), log(rate), log(len(t)), log(peak/rate)
        used = -1
        for j in range(2, len(trains)):
            if j-1 not in features or j not in features or (disjoint and j-1 <= used):
                continue
            if not (np.diff(trains[j]) > 0).all():
                continue
            a, b = features[j-1], features[j]
            x = [j, *a[:2], *b[:2], a[2], b[2], abs(a[2]-b[2]), b[3]]
            target = abs(log(len(trains[j]))-b[2])
            n = u['buzz_no_cl']
            assert abs(target-abs(log(n[j]/n[j-1]))) < 1e-10
            result.append((d, j, x, target))
            used = j+1
    print('dives in file, buzzes, triples', len(rows), count, len(result))
    return result


def apply(train, rows, label):
    x = np.array([r[2] for r in train])
    y = np.array([r[3] for r in train])
    z = np.array([r[2] for r in rows])
    obs = np.array([r[3] for r in rows])
    other = z.copy()
    dives = defaultdict(list)
    for i, (d, _, _, _) in enumerate(rows):
        dives[d].append(i)
    for idx in dives.values():
        other[idx, -1] = np.roll(z[idx, -1], -(len(idx)//2))
    predictions = []
    for k in (8, 9):
        mean, sd = x[:, :k].mean(0), x[:, :k].std(0)
        u = (x[:, :k]-mean)/sd
        v = (np.vstack([z, other])[:, :k]-mean)/sd
        b = np.linalg.solve(u.T@u+np.eye(k), u.T@(y-y.mean()))
        fitted = y.mean()+v@b
        aux = np.vstack([np.c_[np.ones(len(y)), u], np.c_[np.zeros(k), np.eye(k)]])
        alt = np.linalg.lstsq(aux, np.r_[y, np.zeros(k)], rcond=None)[0]
        np.testing.assert_allclose(alt[0]+v@alt[1:], fitted, atol=1e-9)
        forecast, moved = np.split(np.maximum(0, fitted), 2)
        predictions.append(forecast)
    predictions.extend([moved, z[:, -2], np.full(len(z), np.median(y))])
    losses = abs(np.array(predictions).T-obs[:, None])
    blocks = []
    switched = []
    for d, idx in dives.items():
        blocks.append(losses[idx].mean(0))
        if label == 'primary':
            print('dive', d, len(idx), np.round(blocks[-1], 7))
        changed = [i for i in idx if other[i, -1] != z[i, -1]]
        if changed:
            switched.append(losses[changed].mean(0))
    gain = np.subtract(*np.array(blocks).T[:2])
    boot = np.random.default_rng(744).choice(gain, (10000, len(blocks))).mean(1)
    omit = (gain.sum()-gain)/(len(gain)-1)
    print(label, 'train, slope, dives, wins', len(train), b[-1], len(blocks), (gain > 0).sum())
    print('history, peak, rotation, repeat, constant', np.round(np.mean(blocks, 0), 7))
    print('pooled', np.round(losses.mean(0), 7))
    print('gain, interval, omission range', gain.mean(), np.quantile(boot, [.025, .975]),
          omit.min(), omit.max())
    if switched:
        print('changed rows and dives', sum(other[:, -1] != z[:, -1]), len(switched),
              'real vs rotation', np.round(np.mean(switched, 0)[1:3], 7))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    definitions(root)
    train = old['cases'](root, True)
    for name, eps, inv, dis in [('primary', 0., False, False), ('narrow', -1e-9, False, False),
                                ('wide', 1e-9, False, False), ('inverse', 0., True, False),
                                ('disjoint', 0., False, True)]:
        test = external(root/'sw17_196a_data.mat', eps, inv, dis)
        apply(old['cases'](root, True, disjoint=True) if dis else train, test, name)
