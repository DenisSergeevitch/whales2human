"""Audit training cutoffs with a separate weighted softmax fit (BFGS)."""
import csv
import math
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from id_many import read


def features(x):
    first, second = x[:, :, 0], x[:, :, 1]
    return np.concatenate(((first + second) / 2, np.abs(first - second)), axis=2)


def estimate(train, test):
    data = {k: np.concatenate([d[k] for d in train]) for k in ('x', 'y', 'k')}
    y, k = data['y'], data['k']
    n = len(y)
    weight = np.concatenate([np.full(len(d['y']), n / (len(train) * len(d['y'])))
                             for d in train])
    missing = y == 6
    weight[missing] *= 1 + weight[(~missing) & (k >= 3)].sum() / weight[missing].sum()
    valid = np.arange(6) < k[:, None]
    x = features(data['x'])
    mean, scale = x[valid].mean(0), x[valid].std(0)
    scale[scale < 1e-9] = 1
    z = (x - mean) / scale
    labels = np.eye(7)[y]

    def objective(w):
        logits = np.zeros((n, 7))
        logits[:, :6] = np.where(valid, z @ w[1:] + w[0], -np.inf)
        p = softmax(logits, axis=1)
        loss = -np.log(p[np.arange(n), y]) @ weight + .5 * w[1:] @ w[1:]
        error = (p - labels)[:, :6] * weight[:, None]
        grad = np.einsum('ij,ijk->k', error, z) + w[1:]
        return loss, np.r_[error.sum(), grad]

    fit = minimize(objective, np.zeros(41), method='BFGS', jac=True,
                   options={'gtol': 1e-5, 'maxiter': 500})
    assert np.max(np.abs(fit.jac)) < 1e-3, fit.message
    keep = (test['k'] == 2) & (test['y'] == 6)
    u = (features(test['x'][keep])[:, :2] - mean) / scale
    scores = u @ fit.x[1:] + fit.x[0]
    return softmax(np.c_[scores, np.zeros(len(scores))], axis=1)[:, :2].max(axis=1)


with Path(__file__).with_name('id-daygate-calibration.csv').open() as f:
    reference = {row['training']: row for row in csv.DictReader(f) if row['held'] == 'all'}
data = read(Path(sys.argv[2]) / 'many')
for site in ('BLE', 'SAV'):
    days = data[site]
    pool = np.concatenate([estimate([d for key, d in days.items() if key != held], test)
                           for held, test in days.items()])
    budget = len(pool) // 50
    threshold = sorted(pool, reverse=True)[budget] if len(pool) else math.inf
    row = reference[site]
    assert len(pool) == int(row['absent'])
    assert abs(threshold - float(row['cutoff'])) < 1e-6
    assert (pool > threshold).sum() == int(row['above'])
    print(site, len(pool), budget, format(threshold, '.9f'), int((pool > threshold).sum()))
