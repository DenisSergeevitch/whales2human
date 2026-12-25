"""Exploratory #242 stress tests on fixed development rows, features and blocks.
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gate_positions.py D
"""
from itertools import combinations, product
from math import prod
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
import next_click_mark as mark


def assignments(groups, observed):
    base = observed.copy()
    options = []
    for rows in groups:
        k = int(observed[rows].sum())
        if 0 < k < len(rows):
            base[rows] = 0
            options.append(list(combinations(rows, k)))
    labels = np.tile(base, (prod(map(len, options)), 1))
    for i, choice in enumerate(product(*options)):
        for positive in choice:
            labels[i, list(positive)] = 1
    print("blocks, mixed, variable labels, allocations", len(groups), len(options),
          len(set(i for block in options for option in block for i in option)), len(labels))
    assert len(labels) == 40824
    (actual,) = np.flatnonzero((labels == observed).all(axis=1))
    return labels, actual


def fit(x, y):
    # Same #242 objective: sum logistic losses plus half squared slopes, intercept free.
    n, d = x.shape
    penalty = np.diag([0.] + [1.] * (d-1))
    outer = (x[:, :, None] * x[:, None, :]).reshape(n, d*d)
    beta = np.zeros((len(y), d))
    for _ in range(60):
        p = 1 / (1 + np.exp(-(beta @ x.T)))
        grad = (p-y) @ x + beta @ penalty
        err = np.abs(grad).max()
        if err < 1e-9:
            return beta, err
        h = ((p * (1-p)) @ outer).reshape(-1, d, d) + penalty
        beta -= np.linalg.solve(h, grad[:, :, None])[:, :, 0]
    raise ArithmeticError("Nonconvergence")


def refit(dev, labels):
    x = np.array([c.x for c in dev], dtype=float)
    days = np.array([c.date for c in dev])
    probs = np.empty(labels.shape)
    weights = np.empty(len(dev))
    for day in sorted(set(days)):
        test = days == day
        weights[test] = 1 / (len(set(days)) * test.sum())
        z = x.copy()
        sd = z[~test, 8:].std(axis=0)
        z[:, 8:] = (z[:, 8:] - z[~test, 8:].mean(axis=0)) / np.where(sd, sd, 1.)
        # Identical training labels require only one fit per fold.
        y, index = np.unique(labels[:, ~test], axis=0, return_inverse=True)
        estimates = []
        worst = 0
        for start in range(0, len(y), 512):
            beta, err = fit(z[~test], y[start:start+512])
            estimates.append(1 / (1 + np.exp(-(beta @ z[test].T))))
            worst = max(worst, err)
        probs[:, test] = np.vstack(estimates)[index.ravel()]
        print(day, "unique fits", len(y), "max abs gradient", f"{worst:.3g}", flush=True)
    return probs, weights


def sign_caps(groups, p, mult, observed, weights):
    # Each row gets one cue from the same block. Include unchanged singletons.
    total = np.zeros(3)
    for rows in groups:
        b, m, y = p[rows, None], mult[rows], observed[rows]
        q = b*m / (1-b+b*m)  # row i, cue j
        def gains(v):
            return (b-v[:, None])**2 - (q-v[:, None])**2
        def best(g):
            return g[linear_sum_assignment(g, maximize=True)].sum()
        g = gains(y)
        idx = np.arange(len(rows))
        shift = max(g[idx, np.roll(idx, i)].sum() for i in idx)
        # Relaxation: move both labels and signs independently at fixed baseline.
        joint = max(best(gains(np.isin(idx, s))) for s in combinations(idx, int(y.sum())))
        total += weights[rows[0]] * np.array([shift, best(g), joint])
    print("cyclic, any sign permutation, both signs and labels", *total)


def deletion_check(dev, fixed_max):
    # Refit after each deletion on the observed responses. Then freeze and
    # maximize by sorting within the remaining position blocks.
    for drop in [None, *sorted({c.date for c in dev})]:
        preds = list(mark.folds([c for c in dev if c.date != drop]))
        dates = mark.group(preds, lambda p: p.f.date)
        for key in ("phase", "pace"):
            cap = 0
            for g in mark.group(preds, lambda p: (p.f.b.rec, min(8, p.f.k))).values():
                k = sum(p.f.y for p in g)
                for j, p in enumerate(sorted(g, key=lambda p: p.base-p.probability(key))):
                    y = int(j < k)
                    gain = (p.base-y)**2 - (p.probability(key)-y)**2
                    cap += gain/(len(dates)*len(dates[p.f.date]))
            if drop is None:
                assert abs(cap - fixed_max[key]) < 1e-10
            print("drop then freeze", drop, key, cap)


def run(root):
    with patch.object(mark, "PINS", {mark.S01: mark.PINS[mark.S01]}):
        dev = list(mark.collect(list(mark.inputs(root))))
    dev.sort(key=lambda c: (c.date, c.b.t[c.k-1], c.b.line))
    assert len(dev) == len({c.b.line for c in dev}) == 296
    groups = list(mark.group(range(len(dev)), lambda i: (dev[i].b.rec, min(dev[i].k, 8))).values())
    labels, actual = assignments(groups, np.array([c.y for c in dev], dtype=np.uint8))
    p, w = refit(dev, labels)
    check = {actual}
    fixed_max = {}
    for key in ("phase", "pace"):
        mult = 1.5 ** np.array([getattr(c, key) for c in dev])
        q = p*mult / (1-p+p*mult)
        for method, b, a in (("fixed", p[actual], q[actual]), ("refit", p, q)):
            gain = ((b-labels)**2 - (a-labels)**2) @ w
            best = int(gain.argmax())
            if method == "refit":
                check.add(best)
            else:
                fixed_max[key] = gain[best]
            changes = [(dev[i].b.line, int(labels[best, i])) for i in
                       np.flatnonzero(labels[best] != labels[actual])]
            print(key, method, "actual", gain[actual], "max", gain[best], "passes", sum(gain >= .005))
            print("B line, replacement label", changes)
        sign_caps(groups, p[actual], mult, labels[actual], w)
    deletion_check(dev, fixed_max)
    # Check the original labels and both refit optima with #242's own optimizer.
    for i in sorted(check):
        cases = [SimpleNamespace(x=c.x, date=c.date, y=int(y)) for c, y in zip(dev, labels[i])]
        native = np.array([r.base for r in mark.folds(cases)])
        diff = np.abs(native - p[i]).max()
        print("assignment", i, "max |native - vectorized|", diff)
        assert diff < 1e-8


if __name__ == "__main__":
    run(Path(sys.argv[1]))
