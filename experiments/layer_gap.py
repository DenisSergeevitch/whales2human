"""Absolute depth step at the next annotated buzz. Call with a private data root."""
from collections import defaultdict
from hashlib import sha256
from math import isfinite, log
from pathlib import Path
import csv
import sys

import numpy as np


def table(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def triples(data, old, adaptive=False, disjoint=False):
    name = 'data/' + ('dswp/buzz_events.csv' if old else 'ceti2024/buzz_features.csv')
    pins = table(data/'data/manifest.csv',
                 'd261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d')
    pin, = [r['sha256'] for r in pins if r['path'] == name]
    groups = defaultdict(dict)
    depth = 'avg_depth_m' if old else 'depth_mean_m'
    pre = 'pre_buzz_vertical_velocity_m_s' if old else 'pre_buzz_vertical_speed_mps'
    speed = ('pitch_adaptive_speed_3d_m_s' if adaptive else 'avg_speed_3d_m_s') if old else 'speed_3d_mps'
    for r in table(data/name, pin):
        key = r['deployment_id' if old else 'unit_id'], r['dive_id']
        j = int(r['buzz_order_in_dive'])
        assert j not in groups[key]
        groups[key][j] = r

    def values(row):
        z, v, w, d, n, m, p, h = [float(row[k] or 'nan') for k in
            (depth, pre, speed, 'buzz_duration_s', 'n_clicks', 'median_click_rate_hz',
             'max_click_rate_hz', 'ramp_up_duration_s')]
        return [z, v, w, log(d), log(n), log(m), log(p), h/d]

    result, candidates = [], 0
    for key, rows in groups.items():
        last = -1
        for j in sorted(rows):
            if j-1 not in rows or j+1 not in rows:
                continue
            candidates += 1
            if disjoint and j-1 <= last:
                continue
            a, b = values(rows[j-1]), values(rows[j])
            target = abs(float(rows[j+1][depth] or 'nan') - b[0])
            x = [abs(a[0]-b[0]), j, *a, *b]
            if not all(map(isfinite, [*x, target])):
                continue
            result.append((key, j, x, target))
            last = j+1
    # Verify membership and outcome via adjacent slices rather than lookup.
    audit = []
    for key, rows in groups.items():
        order = sorted(rows)
        last = -1
        for i, j, k in zip(order, order[1:], order[2:]):
            if k-i != 2 or (disjoint and i <= last):
                continue
            fields = (depth, pre, speed, 'buzz_duration_s', 'n_clicks', 'median_click_rate_hz',
                      'max_click_rate_hz', 'ramp_up_duration_s')
            if not all(isfinite(float(r[f] or 'nan')) for r in [rows[i], rows[j]] for f in fields):
                continue
            z = float(rows[k][depth] or 'nan')
            if isfinite(z):
                audit.append((key, j, abs(z-float(rows[j][depth]))))
                last = k
    assert audit == [(u, j, y) for u, j, _, y in result]
    print(name, 'candidate, used, dive, tag', candidates, len(result),
          len({r[0] for r in result}), len({r[0][0] for r in result}))
    return result


def score(label, train, test):
    _, _, a, b = zip(*train)
    keys, _, c, d = zip(*test)
    x, y, z, obs = map(np.asarray, (a, b, c, d))
    shifted = z.copy()
    moving = np.zeros(len(z), bool)
    for key in set(keys):
        idx = np.array([i for i, unit in enumerate(keys) if unit == key])
        shifted[idx, -1] = np.roll(z[idx, -1], 1)
        moving[idx] = len(idx) > 1
    pred = []
    for k in (x.shape[1]-1, x.shape[1]):
        a = x[:, :k]
        mean, sd = a.mean(0), a.std(0)
        u = (a-mean)/sd
        beta = np.linalg.solve(u.T @ u + np.eye(k), u.T @ (y-y.mean()))
        v = (np.vstack((z, shifted))[:, :k]-mean)/sd
        fitted = y.mean() + v @ beta
        rows = np.vstack((np.c_[np.ones(len(y)), u], np.c_[np.zeros(k), np.eye(k)]))
        alt = np.linalg.lstsq(rows, np.r_[y, np.zeros(k)], rcond=None)[0]
        np.testing.assert_allclose(fitted, alt[0]+v @ alt[1:], atol=1e-8)
        regular, rotated = np.split(np.maximum(fitted, 0), 2)
        pred.append(regular)
    residuals = abs(np.array([*pred, rotated, z[:, 0], np.zeros(len(obs))]).T-obs[:, None])
    stats, change = [], []
    for tag in sorted(set(u for u, _ in keys)):
        sel = np.array([u == tag for u, _ in keys])
        stats.append(residuals[sel].mean(0))
        if label == 'primary':
            print(tag, sel.sum(), np.round(stats[-1], 5))
        if (sel & moving).any():
            change.append(residuals[sel & moving].mean(0))
    gain = np.subtract(*np.array(stats).T[:2])
    ci = np.random.default_rng(682).choice(gain, (10000, len(stats))).mean(1)
    print(label, 'history, added, shifted, repeat, zero', np.round(np.mean(stats, 0), 6))
    print('slope, gain, interval, omission range', round(beta[-1], 6), round(gain.mean(), 6),
          np.round(np.quantile(ci, [.025, .975]), 6),
          np.round((gain.sum()-np.array([gain.max(), gain.min()]))/(len(gain)-1), 6))
    print('movable', moving.sum(), 'added vs shift', np.round(np.mean(change, 0)[1:3], 6))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    future = triples(root, False)
    score('primary', triples(root, True), future)
    score('alternate speed', triples(root, True, adaptive=True), future)
    score('disjoint', triples(root, True, disjoint=True), triples(root, False, disjoint=True))
