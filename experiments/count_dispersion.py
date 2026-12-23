"""Challenge a selected predictor on the complete acoustic sample."""
from collections import defaultdict
from hashlib import sha256
from itertools import groupby
from math import isfinite, log
from pathlib import Path
import csv
import sys

import numpy as np


def load(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def cases(root, old, narrow=False, disjoint=False):
    path = 'data/' + ('dswp/buzz_events.csv' if old else 'ceti2024/buzz_features.csv')
    manifest = load(root/'data/manifest.csv',
                    'd261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d')
    events = load(root/path, next(r['sha256'] for r in manifest if r['path'] == path))
    key = 'deployment_id' if old else 'unit_id'
    cols = ['buzz_duration_s', 'median_click_rate_hz', 'n_clicks', 'max_click_rate_hz']
    extra = ['avg_depth_m', 'avg_speed_3d_m_s', 'pre_buzz_vertical_velocity_m_s'] if old else [
        'depth_mean_m', 'speed_3d_mps', 'pre_buzz_vertical_speed_mps']
    groups = defaultdict(dict)
    for row in events:
        g = groups[row[key], row['dive_id']]
        i = int(row['buzz_order_in_dive'])
        assert i not in g
        g[i] = row

    def complete(a, b, c):
        if narrow:
            return all(isfinite(float(r[f] or 'nan')) for r in [a, b, c]
                       for f in cols + extra + ['ramp_up_duration_s'])
        return all(isfinite(float(r[f] or 'nan')) for r, fields in
                   [(a, cols[:3]), (b, cols), (c, cols[2:3])] for f in fields)

    result = []
    for unit, rows in sorted(groups.items()):
        stop = -1
        for j in sorted(rows):
            if j-1 not in rows or j+1 not in rows or (disjoint and j-1 <= stop):
                continue
            a, b, c = rows[j-1], rows[j], rows[j+1]
            if not complete(a, b, c):
                continue
            d, m, n = [log(float(a[f])) for f in cols[:3]]
            t, rate, count = [log(float(b[f])) for f in cols[:3]]
            cue = log(float(b[cols[3]]) / float(b[cols[1]]))
            y = abs(log(float(c['n_clicks'])) - count)
            result.append((unit, j, [j, d, m, t, rate, n, count, abs(n-count), cue], y,
                           b.get('has_kinematics') == 'False'))
            stop = j+1

    # Check keys and log-count changes by sliding over adjacent sorted rows.
    def visit(r):
        return r[key], r['dive_id']

    def order(r):
        return int(r['buzz_order_in_dive'])

    check = []
    for unit, stream in groupby(sorted(events, key=lambda r: (visit(r), order(r))), visit):
        v = list(stream)
        last = -1
        for a, b, c in zip(v, v[1:], v[2:]):
            if order(c)-order(a) != 2 or (disjoint and order(a) <= last):
                continue
            if complete(a, b, c):
                check.append((unit, order(b), abs(log(float(c['n_clicks'])/float(b['n_clicks'])))))
                last = order(c)
    assert [(k, j) for k, j, _ in check] == [(k, j) for k, j, *_ in result]
    np.testing.assert_allclose([r[2] for r in check], [r[3] for r in result], atol=1e-12)
    return result


def run(title, train, test):
    x = np.array([r[2] for r in train])
    y = np.array([r[3] for r in train])
    z = np.array([r[2] for r in test])
    obs = np.array([r[3] for r in test])
    shift = z.copy()
    dives = defaultdict(list)
    for i, r in enumerate(test):
        dives[r[0]].append(i)
    for idx in dives.values():
        shift[idx, -1] = np.roll(z[idx, -1], -(len(idx)//2))
    estimates = []
    for k in (8, 9):
        center, sd = x[:, :k].mean(0), x[:, :k].std(0)
        u = (x[:, :k]-center)/sd
        v = (np.vstack((z, shift))[:, :k]-center)/sd
        slope = np.linalg.solve(u.T @ u + np.eye(k), u.T @ (y-y.mean()))
        raw = y.mean() + v @ slope
        aug = np.vstack((np.c_[np.ones(len(y)), u], np.c_[np.zeros(k), np.eye(k)]))
        alt = np.linalg.lstsq(aug, np.r_[y, np.zeros(k)], rcond=None)[0]
        np.testing.assert_allclose(raw, alt[0]+v @ alt[1:], atol=1e-9)
        main, shifted = np.split(np.maximum(raw, 0), 2)
        estimates.append(main)
    estimates.extend([shifted, z[:, -2], np.full(len(test), np.median(y))])
    errors = abs(np.array(estimates).T-obs[:, None])
    print(title, 'train, test, slope', len(train), len(test), round(slope[-1], 7))
    flags = np.array([r[-1] for r in test])
    tags = np.array([r[0][0] for r in test])
    for name, ok in [('all', np.ones(len(obs), bool)), ('no motion', flags)]:
        if not ok.any():
            continue
        block = []
        for tag in sorted(set(tags[ok])):
            at = ok & (tags == tag)
            block.append(errors[at].mean(0))
            if name == 'all':
                print(tag, at.sum(), np.round(block[-1], 6))
        gains = np.subtract(*np.array(block).T[:2])
        boot = np.random.default_rng(744).choice(gains, (10000, len(gains))).mean(1)
        print(name, len(block), ok.sum(), 'history peak shifted repeat constant',
              np.round(np.mean(block, 0), 7), 'gain and 95% interval',
              round(gains.mean(), 7), np.round(np.quantile(boot, [.025, .975]), 7),
              'worst deletion', round((gains.sum()-gains.max())/(len(gains)-1), 7))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    for name, a, b in [('screen', True, False), ('acoustic', False, False), ('disjoint', False, True)]:
        run(name, cases(root, True, a, b), cases(root, False, a, b))
