"""T-4599. How much could any monotone correction save on the fixed pressure forecasts?"""

import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import isotonic_regression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def ratio(data, day, side, start):
    name, letters = list(score.DAYS.items())[day]
    caller = 1 - side
    off = caller * score.PAIRS[name][letters] * (score.S // 100)
    t = data[name + letters[caller]][0]
    lo, hi = t.searchsorted((start + np.array([10, 20])) * score.S - off)
    g = np.diff(t[lo:hi])
    m = len(g) // 2

    def twice(v):
        a = sorted(v)
        return int(a[(m - 1) // 2] + a[m // 2])

    return Fraction(twice(g[:m]), twice(g[-m:]))


def sample(data, tags, p):
    rows = score.cases(data, tags, phase=p, verbose=False)
    day, side, t, x, h, s, y = map(np.array, zip(*rows))
    groups = score.GROUP[day]
    counts = np.bincount(2 * day + side, minlength=10)
    if min(counts) == 0 or min(counts.reshape(5, 2).sum(1)) < 40:
        raise ValueError(f"insufficient support at {p}: {counts}")
    w = 1 / (8 * np.where(groups == 4, 2, 1) * counts[2 * day + side])
    q = np.array([ratio(data, *key) for key in zip(day, side, t)], dtype=object)
    np.testing.assert_array_equal(np.sign(q - 1), s)
    np.testing.assert_allclose(np.log(q.astype(float)), s * x[:, 39], atol=1e-12)
    residuals = []
    for design in (x, x[:, :26]):
        r = y - h
        for g in (1, 2, 3, 4):
            train = groups != g
            r[~train] -= score.ridge(design, y - h, train)
        residuals.append(r)
    return q, w, *residuals, groups


def lower_hull(y, w):
    """Slopes of the greatest convex minorant of cumulative weighted sums."""
    a = np.r_[0, np.cumsum(w.astype(np.longdouble))]
    b = np.r_[0, np.cumsum((w * y).astype(np.longdouble))]
    hull = [0]
    for k in range(1, len(a)):
        while len(hull) > 1:
            i, j = hull[-2:]
            if (b[j] - b[i]) * (a[k] - a[j]) < (b[k] - b[j]) * (a[j] - a[i]):
                break
            hull.pop()
        hull.append(k)
    return np.repeat(np.diff(b[hull]) / np.diff(a[hull]), np.diff(hull))


def increasing(y, w):
    if not len(y):
        return y.copy()
    fit = isotonic_regression(y, weights=w).x
    # Weighted errors of each prefix must be nonnegative and zero at jumps and end.
    sums = np.cumsum(w * (y - fit))
    assert min(sums) >= -1e-10 and np.all(np.diff(fit) >= 0)
    assert np.max(abs(sums[np.r_[np.diff(fit) > 0, True]])) < 1e-10
    check = lower_hull(y, w)
    np.testing.assert_allclose(fit, check, rtol=0, atol=1e-9)
    assert abs(w @ ((y - fit) ** 2 - (y - check) ** 2)) < 1e-10 * (w @ (y * y) + 1)
    return fit


def curves(q, w, r):
    w = w / w.sum()
    # Pool ties first. Compute all losses back on the individual observations.
    levels, index = np.unique(q, return_inverse=True)
    weight = np.bincount(index, weights=w)
    y = np.bincount(index, weights=w * r) / weight
    anchored = np.zeros_like(y)
    for mask, direction in ((levels < 1, -1), (levels > 1, 1)):
        z = increasing(y[mask], weight[mask])
        anchored[mask] = direction * np.maximum(direction * z, 0)
        # Reflect the lower arm. Every suffix ray is feasible on a positive arm.
        arm = direction * anchored[mask][::direction]
        residual = (weight[mask] * (direction * y[mask] - direction * anchored[mask]))[::direction]
        suffix = np.cumsum(residual[::-1])[::-1]
        assert np.all(suffix <= 1e-10)
        assert np.all(abs(suffix[np.diff(arm, prepend=0) > 0]) < 1e-10)
    fits = [anchored, increasing(y, weight), -increasing(-y, weight)]
    return levels, index, weight, fits


def ceiling(q, w, r):
    _, index, weight, fits = curves(q, w, r)
    w = w / w.sum()
    loss = w @ (r * r)
    saved = np.array([loss - w @ ((r - z[index]) ** 2) for z in fits])
    np.testing.assert_allclose(saved, [weight @ (z * z) for z in fits], atol=1e-10, rtol=0)
    return loss, saved


def report(label, q, w, r):
    loss, saved = ceiling(q, w, r)
    print(label, len(q), f"{loss:.7f}", *(f"{v:.7f}" for v in 100 * saved / loss), flush=True)
    return loss, saved


def main(table, folder):
    data, tags = score.read(Path(table)), score.records(folder)
    print("origin n history_MSE best_%_anchored increasing decreasing")
    rows = []
    losses = []
    gains = []
    for p in range(40):
        obs = sample(data, tags, p)
        rows.append(obs)
        loss, gain = report(p, *obs[:3])
        losses.append(loss)
        gains.append(gain)
    q, w, r, reduced, groups = map(np.concatenate, zip(*rows))
    print("separate curves %", 100 * np.sum(gains, axis=0) / sum(losses))
    loss, saved = report("shared", q, w, r)
    assert np.isclose(loss, np.mean(losses))
    assert np.all(saved <= np.mean(gains, axis=0) + 1e-10)
    for group in range(1, 5):
        keep = groups != group
        report(f"omit {group}", q[keep], w[keep], r[keep])
    report("reduced", q, w, reduced)


if __name__ == "__main__":
    main(*sys.argv[1:])
