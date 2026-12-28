"""Exact empirical group resampling for portable fits on fixed test days."""

import sys
from itertools import islice
from math import comb, factorial
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "pacific"))
from test import gather, online, reduce, sc


def compositions(n, g):
    if g == 1:
        yield (n,)
        return
    for first in range(n + 1):
        for rest in compositions(n - first, g - 1):
            yield (first, *rest)


def fit(means, covariances, m, n, X, d):
    weights = m / m.shape[1]
    mu = weights @ means
    delta = means[None, :, :] - mu[:, None, :]
    cov = np.einsum("bg,gij->bij", weights, covariances)
    cov += np.einsum("bg,bgi,bgj->bij", weights, delta, delta)

    def regress(p):
        sd = np.sqrt(np.maximum(cov.diagonal(axis1=1, axis2=2)[:, :p], 0))
        sd[sd < 1e-8] = 1
        # In raw units a ridge on standardized slopes is ridge times variance.
        a = cov[:, :p, :p].copy()
        i = np.arange(p)
        a[:, i, i] += 10 / n * sd**2
        coef = np.linalg.solve(a, cov[:, :p, 13, None])[:, :, 0]
        intercept = mu[:, 13] - (mu[:, :p] * coef).sum(1)
        return intercept[:, None] + coef @ X[:, :p].T, coef

    own, _ = regress(8)
    scene, b = regress(13)
    # No intercept in this update; use uncentred contrast second moment.
    top = cov[:, 13, 14] - (cov[:, :13, 14] * b).sum(1)
    bottom = 1.05 * (cov[:, 14, 14] + mu[:, 14] ** 2)
    slope = np.divide(top, bottom, where=bottom > 0, out=np.zeros_like(top))
    return own, scene, slope, scene + slope[:, None] * d


def direct(x, y, z, w, X, d):
    def solve(k):
        t = x[:, :k]
        mu = np.average(t, weights=w, axis=0)
        sd = np.sqrt(np.average((t - mu) ** 2, weights=w, axis=0))
        sd[sd < 1e-8] = 1
        t = (t - mu) / sd
        h = np.sqrt(w)
        offset = np.average(y, weights=w)
        b = np.linalg.lstsq(
            np.vstack([t * h[:, None], np.sqrt(10) * np.eye(k)]),
            np.r_[(y - offset) * h, np.zeros(k)],
            rcond=None,
        )[0]
        return offset + t @ b, offset + (X[:, :k] - mu) / sd @ b

    _, own = solve(8)
    estim, scene = solve(13)
    den = (w * z) @ z
    slope = ((y - estim) * w) @ z / (1.05 * den) if den > 0 else 0
    return own, scene, slope, scene + d * slope


def quantiles(x, prob):
    i = np.argsort(x)
    c = np.cumsum(prob[i])
    return x[i[np.searchsorted(c, c[-1] * np.array([0.025, 0.5, 0.975]))]]


def evaluate(tag, train, test):
    y, groups, x, a, c = sc.arrays(train)
    future, dates, X, u, v = sc.arrays(test)
    z = a - c
    d = u - v
    ids, ix, counts = np.unique(groups, return_inverse=True, return_counts=True)
    g, n = len(ids), len(y)
    small = counts.argmin()
    print(
        tag, "training rows", n, "groups", g, "smallest", ids[small], counts[small], flush=True
    )
    daily = np.array([(dates == t) / (dates == t).sum() for t in sorted(set(dates))])
    hold = (daily @ abs(future)).mean()
    data = np.column_stack([x, y, z])
    means = np.array([data[ix == j].mean(0) for j in range(g)])
    deviations = data - means[ix]
    cov = np.array([deviations[ix == j].T @ deviations[ix == j] / counts[j] for j in range(g)])
    cases = [np.ones(g, int), *np.eye(g, dtype=int) * g]
    for j in range(g):
        w = np.ones(g, int)
        w[j] = 0
        w[(j + 1) % g] += 1
        cases.append(w)
    ref = fit(means, cov, np.array(cases), n, X, d)
    errors = []
    for j, m in enumerate(cases):
        weights = n * m[ix] / (g * counts[ix])
        alt = direct(x, y, z, weights, X, d)
        errors.extend([np.max(abs(p[j] - q)) for p, q in zip(ref, alt, strict=True)])
    print("least squares checks", len(cases), "max difference", max(errors))
    assert max(errors) < 1e-8
    print(
        "original slope and gain",
        ref[2][0],
        np.mean(daily @ (abs(ref[1][0] - future) - abs(ref[3][0] - future))),
    )
    outcomes = []
    prob = []
    factorials = np.array([factorial(i) for i in range(g + 1)], dtype=np.int64)
    iterator = compositions(g, g)
    while chunk := list(islice(iterator, 2048)):
        m = np.array(chunk)
        own, s, b, j = fit(means, cov, m, n, X, d)
        day = (abs(s - future) - abs(j - future)) @ daily.T
        err = (abs(j - future) @ daily.T).mean(1)
        gain = day.mean(1)
        own_gain = (abs(own - future) @ daily.T).mean(1) - err
        joint = (b > 1e-12) & (day.min(1) > 1e-12) & (hold - err > 1e-12) & (own_gain > 1e-12)
        outcomes.append(np.column_stack([b, gain, day.min(1), joint, m[:, small]]))
        prob.append(factorials[g] // factorials[m].prod(1))
    mult = np.concatenate(prob)
    assert len(mult) == comb(2 * g - 1, g - 1) and mult.sum() == g**g
    print("compositions / ordered draws", len(mult), mult.sum())
    out = np.vstack(outcomes)
    for key, mask in [
        ("all", out[:, 4] >= 0),
        ("absent", out[:, 4] == 0),
        ("present", out[:, 4] > 0),
    ]:
        a = out[mask, :4]
        prob = mult[mask] / mult[mask].sum()
        print(
            tag,
            key,
            "mass",
            mult[mask].sum() / mult.sum(),
            "slope",
            quantiles(a[:, 0], prob).round(8),
            "gain",
            quantiles(a[:, 1], prob).round(8),
            "positive slope, gain, all days, joint",
            (prob @ (a > 1e-12)).round(7),
            flush=True,
        )


if __name__ == "__main__":
    repo, data = map(Path, sys.argv[1:3])
    cases = gather.gather(repo, data / "S08K", True)
    test = [r for r in cases if "/" not in r["file"]]
    assert len(test) == 137
    evaluate("standard", reduce(sc.win["build"](data / "ade", True)), test)
    evaluate("past", reduce(online.build(data / "ade")), test)
