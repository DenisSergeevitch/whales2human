"""Separate grouping, radians conversion, augmented least squares and loss calculation."""
import csv
import hashlib
import math
import sys
from itertools import groupby
from pathlib import Path
from statistics import mean

import numpy as np

root = Path(sys.argv[1])


def samples(name, pin, unit, keys, scale):
    path = root/'data'/name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == pin
    with path.open() as f:
        rows = list(csv.DictReader(f))
    def id(r):
        return r[unit], r['dive_id'], int(r['buzz_order_in_dive'])
    def features(r):
        u, v, a, b, c, d, e, h, g = [float(r[k] or 'nan') for k in
            ['buzz_duration_s', 'n_clicks', 'median_click_rate_hz', 'max_click_rate_hz',
             'ramp_up_duration_s'] + keys]
        if min(u, v, a, b) <= 0:
            return [float('nan')]*9
        return [math.log(u), math.log(v), math.log(a), c/u, d, e, h, scale*abs(g), math.log(b)-math.log(a)]
    rows.sort(key=id)
    for u, v, w in zip(rows, rows[1:], rows[2:]):
        t, d, i = id(v)
        if id(u) != (t, d, i-1) or id(w) != (t, d, i+1):
            continue
        line = [scale*abs(float(w[keys[-1]] or 'nan')), i]+features(u)+features(v)
        if all(map(math.isfinite, line)):
            yield (t, d, i), line


old = dict(samples('dswp/buzz_events.csv', '69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a',
    'deployment_id', ['avg_depth_m', 'avg_speed_3d_m_s', 'pre_buzz_vertical_velocity_m_s', 'avg_roll_speed_deg_s'],
    math.pi/180))
new = dict(samples('ceti2024/buzz_features.csv', '1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27',
    'unit_id', ['depth_mean_m', 'speed_3d_mps', 'pre_buzz_vertical_speed_mps', 'roll_speed_radps'], 1))
cases = [s.split() for s in Path(sys.argv[2]).read_text().splitlines() if s.startswith('case ')]
assert [(v[1], v[2], int(v[3])) for v in cases] == list(new)
obs = np.array([v[4:8] for v in cases], float)
tr, te = np.array(list(old.values())), np.array(list(new.values()))
print('triples', len(tr), len(te))
assert np.allclose(obs[:, 0], te[:, 0]) and np.allclose(obs[:, 1], te[:, -2])
for j in (0, 1):
    x = tr[:, 1:19+j]
    z = te[:, 1:19+j]
    mu, std = x.mean(0), x.std(0)
    X = np.column_stack([np.ones(len(x)), (x-mu)/std])
    Z = np.column_stack([np.ones(len(z)), (z-mu)/std])
    # Penalize the slopes by 10 in squared loss. Leave the intercept free.
    A = np.vstack([X, math.sqrt(10)*np.eye(X.shape[1])[1:]])
    beta = np.linalg.lstsq(A, np.r_[tr[:, 0], np.zeros(len(mu))], rcond=None)[0]
    pred = np.maximum(Z@beta, 0)
    assert max(abs(pred-obs[:, 2+j])) < 1e-10
    mistakes = dict(zip(new, abs(te[:, 0]-pred)))
    tags = []
    for _, within in groupby(new, key=lambda a: a[0]):
        tags.append(mean(mean(mistakes[k] for k in g) for _, g in groupby(within, key=lambda a: a[1])))
    print('cue', j, 'MAE', mean(tags), 'max discrepancy', max(abs(pred-obs[:, 2+j])))
