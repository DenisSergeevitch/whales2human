"""A search for a witness. Final verification does not depend on the optimizer."""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

DIGEST = "cc1addf52e2f923170e28766e5803ed8874e925723aecad4df59be928b7c2c41"


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check double.tsv")
    with path.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))

    def vals(key):
        return np.array([int(r[key]) for r in rows]).reshape(3, 6, 1)

    t = np.concatenate([vals("early"), vals("late")], axis=2) / 72000
    return t, vals("h_cm") / 100, vals("z_cm") / 100


def metric(inputs, x, c, v):
    t, h, z = inputs
    # Inverse distance scaled to avoid extreme curvature conditioning.
    z0, z31, inv, proj, depth = x
    R, b, Z = 100 / inv, proj / inv, depth / inv
    s = (z31 - z0) / 31.10
    a = h - v * (t - 9.7)
    pred = z0 + s * a
    d2 = R**2 + a**2 - 2 * b * a + np.array([0.0, 4.0]) * Z * pred
    clocks = t - np.sqrt(d2) / c
    lo = np.min(clocks, axis=(1, 2))
    hi = np.max(clocks, axis=(1, 2))
    E = (lo + hi) / 2
    width = (hi - lo) * 500000 / (1 - v / c)
    return width, E, pred - z, [z0, s, R, b, Z]


def optimize(inputs, c=1500, v=5, cap=4990):
    def feasible(x):
        w, _e, p, vals = metric(inputs, x[:5], c, v)
        z0, s, R, b, Z = vals
        k = np.sqrt(1 - s * s)
        xp = (b - s * (Z - z0)) / k
        xq = xp - 2 * Z * s / k
        y2 = R * R - (Z - z0) ** 2 - xp * xp
        q2 = R * R + 4 * Z * z0 - (Z - z0) ** 2 - xq * xq
        sep = np.hypot(xq - xp, np.sqrt(max(q2, 0)) - np.sqrt(max(y2, 0)))
        return np.r_[
            x[5] - w,
            (1.999 - abs(p)).ravel() * 100,
            Z - 1,
            3000 - Z,
            y2 / R,
            q2 / R,
            sep - 10.01,
            (4999.99**2 - R * R - 4 * Z * z0) / 10000,
        ]

    fits = []
    for r in sorted({min(q, cap) for q in [500, 1500, 300, 1000, 2500, 100, 4800]}):
        initial = [23.4, 27.5, 100 / r, 1500 / r - 5.8, 10.5, 500]
        ans = minimize(
            lambda x: x[-1],
            initial,
            method="SLSQP",
            bounds=[(19, 25), (25, 31), (100 / cap, 3.333), (-60, 60), (0.05, 70), (0, 20000)],
            constraints={"type": "ineq", "fun": feasible},
            options={"ftol": 1e-8, "maxiter": 300},
        )
        w, e, p, vals = metric(inputs, ans.x[:5], c, v)
        if min(feasible(ans.x)[3:]) >= -1e-5:
            fits.append((max(w), list(e), max(abs(p.ravel())), vals))
    if not fits:
        raise RuntimeError("No verified starting solution")
    return min(fits)


if __name__ == "__main__":
    data = load(Path(sys.argv[1]) / "double.tsv")
    for cap, c, v in [
        (500, 1500, 5),
        (1000, 1500, 5),
        (2000, 1500, 5),
        (4990, 1500, 5),
        (4990, 1500, 0),
        (4990, 1485, 5),
        (4990, 1515, 5),
    ]:
        w, e, p, vals = optimize(data, c, v, cap)
        print(
            c,
            v,
            round(float(w), 6),
            round(float(p), 6),
            *(f"{x:.12f}" for x in vals + e),
            flush=True,
        )
