"""Blocked forecast of pace change. All fits on other encounters."""

import sys
from collections import Counter
from pathlib import Path
from runpy import run_path

import numpy as np

win = run_path(str(Path(__file__).with_name("windows.py")))


def fit(X, y, w):
    mu = np.average(X, axis=0, weights=w)
    sd = np.sqrt(np.average((X - mu) ** 2, axis=0, weights=w))
    sd[sd < 1e-8] = 1
    x = (X - mu) / sd
    b = np.linalg.solve(x.T @ (w[:, None] * x) + 10 * np.eye(X.shape[1]), x.T @ (w * y))
    return b / sd, np.average(y, weights=w) - mu @ (b / sd)


def offset(a, res, w):
    d = 1.05 * (w * a) @ a
    return ((w * a) @ res / d) if d > 0 else 0.0


def arrays(rows, missing=False):
    y = np.asarray([float(not r["ok"]) if missing else r["target"] for r in rows])
    events = np.array([r["event"] for r in rows])
    X = np.stack([r["x"] for r in rows])
    a, c = [np.array([r[k] for r in rows]) for k in ("xa", "xc")]
    return y, events, X, a, c


def weights(e):
    n = Counter(e)
    return np.array([len(e) / (n[x] * len(n)) for x in e])


def folds(ev, rows, chrono):
    if chrono:
        first = np.array([r["day"] < "20190101" for r in rows])
        both = set(ev[first]) & set(ev[~first])
        keep = ~np.isin(ev, list(both))
        if (first & keep).any() and (~first & keep).any():
            yield np.flatnonzero(first & keep), np.flatnonzero(~first & keep)
    else:
        for key in sorted(set(ev)):
            yield np.flatnonzero(ev != key), np.flatnonzero(ev == key)


def predict(rows, missing=False, chrono=False, delay=False):
    y, events, X, a, c = arrays(rows, missing)
    pair = X.shape[1] == 26
    if pair:
        X = X[:, :25]
    d = a if pair else a - c
    if delay:
        d = np.array([r["delayed"] for r in rows]) - c
    preds = np.full((len(y), 4 if pair else 6), np.nan)
    slopes = np.zeros(len(y))
    cache = []
    for tr, te in folds(events, rows, chrono):
        w = weights(events[tr])
        preds[te, 0] = 0
        for col, M in enumerate([X[:, :16], X], 1):
            b, i = fit(M[tr], y[tr], w)
            preds[te, col] = M[te] @ b + i
        r = y[tr] - X[tr] @ b - i
        cache.append((tr, te, w, r))
        for j, g in enumerate([d] if pair else [d, a, c], 3):
            beta = offset(g[tr], r, w)
            preds[te, j] = preds[te, 2] + beta * g[te]
            if j == 3:
                slopes[te] = beta
    return y, events, preds, slopes, cache


def randomize(rows, y, e, p, cache, unit):
    v = np.array([r[unit] for r in rows])
    ids, groups = np.unique(v, return_inverse=True)
    d = np.array([r["xa"] - r["xc"] for r in rows])
    signs = np.random.default_rng(1857).choice([-1.0, 1.0], size=(999, len(ids)))
    wtest = weights(e) / len(e)
    scores = np.zeros(len(signs))
    res = y - p[:, 2]
    for tr, te, w, r in cache:
        numer = np.bincount(groups[tr], weights=w * d[tr] * r, minlength=len(ids))
        den = 1.05 * (w * d[tr]) @ d[tr]
        beta = signs @ numer / den if den else np.zeros(len(signs))
        t = beta[:, None] * signs[:, groups[te]] * d[te]
        scores += (abs(res[te]) - abs(res[te] - t)) @ wtest[te]
    observed = wtest @ (abs(res) - abs(y - p[:, 3]))
    print(
        unit,
        "exchanges beaten",
        sum(scores < observed - 1e-14),
        np.quantile(scores, [0.025, 0.5, 0.975]),
    )


def report(name, rows, full=False, **kwargs):
    if len(set(r["event"] for r in rows)) < 2:
        print(name, "insufficient", len(rows))
        return
    y, e, p, beta, cache = predict(rows, **kwargs)
    ok = np.isfinite(p[:, 3])
    if not ok.any():
        print(name, "no split")
        return
    errors = p - y[:, None]
    loss = abs(errors)
    diff = loss[:, 2] - loss[:, 3]

    def view(m):
        w = weights(e[m]) / m.sum()
        print(
            name,
            m.sum(),
            len(set(e[m])),
            "mae",
            (w @ loss[m]).round(9),
            "gain",
            round(w @ diff[m], 10),
            "rms",
            np.sqrt(w @ (errors[m] ** 2)).round(8),
            "beta",
            round(beta[m].min(), 6),
            round(beta[m].max(), 6),
        )

    view(ok)
    if not full:
        return
    for unit in ["event", "rec", "day"]:
        for key in sorted({r[unit] for r in rows}):
            m = np.array([r[unit] == key for r in rows])
            print(unit, key, m.sum(), np.round(loss[m].mean(0), 7), round(beta[m].mean(), 6))
    for site in sorted({r["rec"][:3] for r in rows}):
        print(site)
        view(np.array([x.startswith(site) for x in e]))
    d = np.array([np.mean(diff[e == k]) for k in sorted(set(e))])
    boot = np.random.default_rng(1857).choice(d, size=(9999, len(d))).mean(1)
    drops = (d.sum() - d) / (len(d) - 1)
    print(
        "events up",
        sum(d > 0),
        "bootstrap",
        np.quantile(boot, [0.025, 0.975]),
        "drop",
        min(drops),
        max(drops),
    )
    print("pooled", loss.mean(0))
    for unit in ["file", "event"]:
        randomize(rows, y, e, p, cache, unit)


def suite(rows):
    pairs = [r for r in rows if r["c"] is None and r["ok"]]
    all3 = [r for r in rows if r["c"] is not None]
    trios = [r for r in all3 if r["ok"]]
    largest = Counter(r["event"] for r in trios).most_common(1)[0][0]
    report("main", trios, True)
    report("pairs", pairs)
    report("missing", all3, missing=True)
    report("chronological", trios, chrono=True)
    for k in ("strong", "isolated", "risky"):
        report(k, [r for r in trios if r[k] != (k == "risky")])
    report("stable tilt", [r for r in trios if r["rec"] != "BLE3"])
    report("drop " + largest, [r for r in trios if r["event"] != largest])
    sub = [r for r in trios if np.isfinite(r["delayed"])]
    report("shared", sub)
    report("earlier", sub, delay=True)


if __name__ == "__main__":
    rows = win["build"](Path(sys.argv[1]), True)
    suite(rows)
