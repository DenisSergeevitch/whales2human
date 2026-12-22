"""Transport a fixed roll-speed forecast from DSWP to CETI, using released summaries."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

MANIFEST = 'd261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d'
RIDGE = 10.0  # Frozen penalty on standardized slopes, free intercept.
TRAIN = 'data/dswp/buzz_events.csv'
TEST = 'data/ceti2024/buzz_features.csv'


def read(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path)
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def triples(source, name, adaptive=False, separate=False):
    old = name == TRAIN
    roll = 'avg_roll_speed_deg_s' if old else 'roll_speed_radps'
    depth = 'avg_depth_m' if old else 'depth_mean_m'
    speed = 'avg_speed_3d_m_s' if old else 'speed_3d_mps'
    if old and adaptive:
        speed = 'pitch_adaptive_speed_3d_m_s'
    vertical = 'pre_buzz_vertical_velocity_m_s' if old else 'pre_buzz_vertical_speed_mps'
    tag = 'deployment_id' if old else 'unit_id'

    def angular(r):
        value = abs(float(r[roll] or 'nan'))
        return math.radians(value) if old else value

    def history(r):
        d, n, m, peak, h, p, v, u = [float(r[k] or 'nan') for k in
            ('buzz_duration_s', 'n_clicks', 'median_click_rate_hz', 'max_click_rate_hz',
             'ramp_up_duration_s', depth, speed, vertical)]
        if not min(d, n, m, peak) > 0:
            return
        return [math.log(d), math.log(n), math.log(m), h/d, p, v, u, angular(r), math.log(peak/m)]

    groups = defaultdict(dict)
    for r in source:
        key = (r[tag], r['dive_id'])
        k = int(r['buzz_order_in_dive'])
        if k in groups[key]:
            raise ValueError(key, k)
        groups[key][k] = r
    out, flow = [], Counter()
    for key, data in sorted(groups.items()):
        last = -100
        for k in sorted(data):
            if k-1 not in data or k+1 not in data:
                flow['no_predecessor' if k-1 not in data else 'no_next'] += 1
                continue
            a, b, y = history(data[k-1]), history(data[k]), angular(data[k+1])
            if a is None or b is None or not np.isfinite(a+b+[y]).all():
                flow['missing'] += 1
                continue
            if separate and k < last+3:
                flow['overlap'] += 1
                continue
            last = k
            out.append((key, k, y, [k]+a+b))
    print('sample', name, len(source), 'triples', len(out),
          'tags', len({key[0] for key, *_ in out}), 'dives', len({x[0] for x in out}), dict(flow))
    return out


def run(train, test, label):
    x, z = [np.array([r[3] for r in items]) for items in [train, test]]
    a, y = [np.array([r[2] for r in items]) for items in [train, test]]
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1.
    X, Z = (x-mu)/sd, (z-mu)/sd
    dives = defaultdict(list)
    for i, (key, k, _, _) in enumerate(test):
        dives[key].append(i)
    shifted, movable = Z.copy(), np.zeros(len(y), bool)
    for idx in dives.values():
        if len(idx) > 1:
            shifted[idx, -1] = np.roll(Z[idx, -1], 1)
            movable[idx] = True

    def solve(features):
        return np.linalg.solve(features.T@features + RIDGE*np.eye(features.shape[1]), features.T@(a-a.mean()))

    beta = solve(X)
    predictions = np.maximum(0, np.column_stack([z[:, -2], a.mean()+Z[:, :-1]@solve(X[:, :-1]),
                                                 a.mean()+Z@beta, a.mean()+shifted@beta]))

    def losses(mask):
        tags = defaultdict(list)
        for key, idx in dives.items():
            if mask[idx[0]]:
                tags[key[0]].append(abs(predictions[idx]-y[idx, None]).mean(0))
        return {tag: np.mean(v, axis=0) for tag, v in tags.items()}

    scores = losses(np.ones(len(y), bool))
    table = np.array(list(scores.values()))
    print(label, 'coefficient', beta[-1], 'repeat history added shifted', *table.mean(0))
    if label != 'primary':
        return
    print('post hoc target medians', np.median(a), np.median(y),
          'predictions above observed', (predictions > y[:, None]).sum(0),
          'changed by shift', np.sum(abs(predictions[:, 2]-predictions[:, 3]) > 1e-12))
    for i, ((unit, dive), k, answer, _) in enumerate(test):
        print('case', unit, dive, k, answer, *predictions[i])
    for tag, values in scores.items():
        print('tag', tag, *values)
    gains = table[:, 1]-table[:, 2]
    rng = np.random.default_rng(3234)
    draws = rng.choice(gains, (10000, len(gains))).mean(1)
    omitted = (gains.sum()-gains)/(len(gains)-1)
    for tag, value in zip(scores, omitted):
        print('omit', tag, 'gain', value)
    print('gain', gains.mean(), 'tag bootstrap', np.quantile(draws, [.025, .975]),
          'tag omissions', min(omitted), max(omitted))
    print('movable', sum(movable), 'repeat history added shifted', *np.mean(list(losses(movable).values()), axis=0))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    pins = {r['path']: r['sha256'] for r in read(root/'data/manifest.csv', MANIFEST)}
    old, new = read(root/TRAIN, pins[TRAIN]), read(root/TEST, pins[TEST])
    for label in ('primary', 'adaptive', 'disjoint'):
        run(triples(old, TRAIN, label == 'adaptive', label == 'disjoint'),
            triples(new, TEST, separate=label == 'disjoint'), label)
