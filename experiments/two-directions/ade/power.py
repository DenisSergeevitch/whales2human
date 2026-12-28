"""Conditional sensitivity for an injected preference for nearer angular tracks."""

import sys
from pathlib import Path
from runpy import run_path

import numpy as np

sc = run_path(str(Path(__file__).with_name("predict.py")))


def operator(X, train, test, w):
    mu = np.average(X[train], axis=0, weights=w)
    sd = np.sqrt(np.average((X[train] - mu) ** 2, axis=0, weights=w))
    z = (X - mu) / np.where(sd < 1e-8, 1.0, sd)
    m = z[train]
    solve = np.linalg.solve(m.T @ (m * w[:, None]) + 10 * np.eye(m.shape[1]), m.T * w)
    return lambda y: (solve @ y[train], w @ y[train] / w.sum()), z


def simulate(rows):
    y, e, p, beta, cache = sc["predict"](rows)
    X = np.stack([r["x"] for r in rows])
    a, c = [np.array([r[k] for r in rows]) for k in ("xa", "xc")]
    d = a - c
    keys = np.unique(e)
    sign = np.random.default_rng(1857).choice([-1.0, 1.0], (999, len(keys)))
    sign[0] = 1.0
    for unit in ["file", "event"]:
        ids, index = np.unique([r[unit] for r in rows], return_inverse=True)
        signs = np.random.default_rng(1857).choice([-1.0, 1.0], (2000, len(ids)))[:, index].T
        for injection in (0.0, 0.1):
            Y = np.column_stack(
                [y, p[:, 2, None] + abs(y - p[:, 2])[:, None] * signs + injection * d[:, None]]
            )
            gain = []
            slopes = []
            better = []
            for tr, te, w, _ in cache:
                reg, z = operator(X, tr, te, w)
                b, i = reg(Y)
                r = Y[tr] - i - z[tr] @ b
                s = i + z[te] @ b

                def project(x):
                    return ((w * x[tr]) @ r) / (1.05 * ((w * x[tr]) @ x[tr]))

                slope = project(d)
                j = s + d[te, None] * slope
                l = s + c[te, None] * project(c)
                assert np.allclose(j[:, 0], p[te, 3]) and np.allclose(l[:, 0], p[te, 5])
                gain.append(np.mean(abs(Y[te] - s) - abs(Y[te] - j), axis=0))
                better.append(np.mean(abs(Y[te] - l) - abs(Y[te] - j), axis=0))
                slopes.append(slope)
            g = np.array(gain)[:, 1:]
            avg = g.mean(0)
            robust = (
                (avg > 0)
                & (np.mean(better, axis=0)[1:] > 0)
                & (np.min(slopes, axis=0)[1:] > 0)
                & (g.sum(0) > g.max(0))
            )
            flips = np.sum(sign @ g >= g.sum(0) - 1e-12, axis=0)
            print(
                unit,
                injection,
                "gain quantiles",
                np.quantile(avg, [0.025, 0.5, 0.975]),
                "positive",
                sum(avg > 0),
                "robust",
                sum(robust),
                "flip p<=.05",
                sum(flips <= 49),
                "both",
                sum(robust & (flips <= 49)),
            )


if __name__ == "__main__":
    rows = sc["win"]["build"](Path(sys.argv[1]), True)
    trios = [r for r in rows if r["c"] is not None and r["ok"]]
    counts = sc["Counter"](r["event"] for r in trios)
    sc["report"]("ten", [r for r in trios if counts[r["event"]] >= 10])
    simulate(trios)
