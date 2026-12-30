"""Fit the fixed T, D2 and local specialist models from synthetic feature arrays."""
from pathlib import Path
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB


FEATURES = dict(S=[3, 5, 6], U=[3, 4, 7, 5, 6], X=[3, 4, 7, 8, 9, 10, 11, 5, 6])


def train(work):
    a = np.load(work / 'T.npy', allow_pickle=False)
    assert a.shape == (27000, 12) and np.isfinite(a).all()
    models = {}
    for name, col in FEATURES.items():
        clf = HGB(learning_rate=0.08, max_iter=75, max_leaf_nodes=9, min_samples_leaf=65,
                  l2_regularization=1.0, early_stopping=False, random_state=20261229)
        clf.fit(a[:, col], np.arange(len(a)) % 2)
        threshold = np.quantile(abs(clf.predict_proba(a[:, col])[:, 1] - 0.5), 0.2)
        models[name] = (clf, threshold)
    return models


def load(work, tag):
    a = np.load(work / (tag + '_features.npy'), allow_pickle=False)
    b = np.load(work / (tag + '_meta.npy'), allow_pickle=False)
    assert a.shape == (2 * len(b), 74)
    return (a, b)


def fit(work):
    work = Path(work)
    legacy = train(work)
    blocks, _ = load(work, 'D2')
    y = np.arange(len(blocks)) % 2
    new = {}
    inputs = {'XR': FEATURES['X'], 'XRg': [12 + j for j in FEATURES['X']], 'R': list(range(24, 74))}
    for name, col in inputs.items():
        clf = HGB(learning_rate=0.08, max_iter=75, max_leaf_nodes=9, min_samples_leaf=65,
                  l2_regularization=1.0, early_stopping=False, random_state=20261229).fit(blocks[:, col], y)
        new[name] = (clf, col, np.quantile(abs(clf.predict_proba(blocks[:, col])[:, 1] - 0.5), 0.2))
    for k in ('S', 'U', 'X'):
        new[k] = (legacy[k][0], FEATURES[k], legacy[k][1])
        new[k + 'g'] = (legacy[k][0], [12 + j for j in FEATURES[k]], legacy[k][1])
    return new


def prob(models, block):
    return {k: clf.predict_proba(block[:, col])[:, 1] for k, (clf, col, thr) in models.items()}


def rank(p, lot):
    return np.lexsort((lot, -np.abs(p - 0.5)))


def cut(o):
    yes = np.zeros(len(o), bool)
    yes[o[:4 * len(o) // 5]] = True
    return yes


def top(o, m):
    yes = np.zeros(len(o), bool)
    for i in range(9):
        a = o[m[o] == i]
        yes[a[:len(a) * 4 // 5]] = True
    return yes


def specialist(work):
    x = np.load(work / 'fit_local.npy', allow_pickle=False)
    assert x.shape == (17000, 206)
    return HGB(learning_rate=0.08, max_iter=105, max_leaf_nodes=12, min_samples_leaf=55,
                  l2_regularization=1.0, early_stopping=False, random_state=20261229).fit(
                      x[:, 12:], np.arange(len(x)) % 2)
