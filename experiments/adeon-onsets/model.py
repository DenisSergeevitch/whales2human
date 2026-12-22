"""Training-only scaling and ridge likelihood. Equal weight per group at evaluation."""

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import t as student

from inventory import put, read_rows

FEATURES = ["m", "trend", "cv", "age", "since", "rate", "activity", "deep"]


def logistic(x, y):
    penalty = np.ones(x.shape[1])
    penalty[0] = 0.01

    def objective(w):
        z = x @ w
        return np.logaddexp(0, z).sum() - z @ y + 0.5 * (w * penalty) @ w, x.T @ (
            expit(z) - y
        ) + penalty * w

    opt = minimize(objective, np.zeros(x.shape[1]), jac=True, method="BFGS", tol=1e-9)
    if max(abs(opt.jac)) > 1e-5:
        raise ArithmeticError(opt.message)
    return opt.x


def design(rows):
    return (
        np.array([[float(r[k]) for k in FEATURES] for r in rows]),
        np.array([float(r["cue"]) for r in rows]),
        np.array([float(r["y"]) if r["y"] != "?" else np.nan for r in rows]),
        np.array([r["split"] == "train" for r in rows]),
        np.array([r["group"] for r in rows]),
    )


def predict(x, c, y, train):
    sel = train & np.isfinite(y)
    scale = x[sel].std(axis=0)
    scale[scale < 1e-8] = 1.0
    X = np.column_stack([np.ones(len(y)), (x - x[sel].mean(axis=0)) / scale, c])
    w0 = logistic(X[sel, :-1], y[sel])
    w1 = logistic(X[sel], y[sel])
    return expit(X[:, :-1] @ w0), expit(X @ w1), w1[-1]


def grouped(v, g):
    return np.array([v[g == k].mean() for k in sorted(set(g))])


def interval(z):
    if len(z) < 2:
        return (np.nan, np.nan)
    d = student.ppf(0.975, len(z) - 1) * z.std(ddof=1) / np.sqrt(len(z))
    return z.mean() - d, z.mean() + d


def compare(x, c, y, train, g):
    p, q, beta = predict(x, c, y, train)
    test = ~train & np.isfinite(y)
    diff = (p - y) ** 2 - (q - y) ** 2
    gain = grouped(diff[test], g[test])
    return beta, gain, p, q


def match(rows):
    # Earlier same-file same-B control. No y values enter the selection.
    for r in rows:
        r["match"] = ""
        if r["cue"] == "0":
            continue
        options = []
        for b in rows:
            if (b["file"], b["B"], b["cue"]) != (r["file"], r["B"], "0"):
                continue
            dt = float(r["t"]) - float(b["t"])
            if not 15 <= dt <= 180:
                continue
            d = np.array(
                [
                    (float(b[k]) - float(r[k])) / s
                    for k, s in zip(FEATURES, [0.18, 0.35, 0.15, 0.6, 45, 8, 1.0, 1])
                ]
            )
            if abs(d).max() <= 1:
                options.append((d @ d, dt, b["event"]))
        if options:
            r["match"] = min(options)[2]


def dataset(root):
    allrows = []
    for split in ["train", "test"]:
        f = root / (split + "-rows.csv")
        if f.exists():
            allrows.extend(read_rows(f))
    rows = [r for r in allrows if r["calibrated"] == "1"]
    match(rows)
    x, c, y, train, g = design(rows)
    beta, delta, p, q = compare(x, c, y, train, g)
    for r, u, v in zip(rows, p, q):
        r.update(p0=u, p1=v)
    put(root / "decisions.csv", rows)
    print(
        "train/test known", sum(train & np.isfinite(y)), sum(~train & np.isfinite(y)), "beta", beta
    )
    print("group gains", delta, "interval", interval(delta))
    return rows


if __name__ == "__main__":
    dataset(Path(sys.argv[1]))
