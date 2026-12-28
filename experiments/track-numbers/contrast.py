"""Independent point and interval calculation following T-2991's plan. NumPy only."""
from collections import defaultdict
from math import log

import numpy as np


def classify(minutes):
    """Integer minute -> depth in tenths of a metre."""
    n = len(minutes)
    x, y = sum(minutes), sum(minutes.values())
    xy = n * sum(m*z for m, z in minutes.items()) - x*y
    xx = n * sum(m*m for m in minutes) - x*x
    if xx <= 0:
        raise ValueError("Two distinct minutes required")
    kind = "down" if xy >= 180*xx else "up" if xy <= -180*xx else "level"
    return kind, y // (500*n), y / (10000*n)


def weights(n, reps=4000):
    """SplitMix64, one stream in row-major order. The first row below is the unweighted fit."""
    z = np.arange(1, reps*n+1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15) + 20261225
    z = (z ^ (z >> 30)) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> 27)) * np.uint64(0x94D049BB133111EB)
    draws = ((z ^ (z >> 31)) % n).astype(int).reshape(reps, n)
    return np.vstack([np.ones(n)] + [np.bincount(row, minlength=n) for row in draws])


def coefficient(days, bootstrap):
    """Eliminate nuisance columns with the specified relative threshold, across all day draws."""
    n, p, _ = days.shape
    totals = weights(n, 4000 if bootstrap else 0) @ days.reshape(n, -1)
    a = totals.reshape(-1, p, p)
    tolerances = 1e-9 * a.diagonal(axis1=1, axis2=2)
    for j in range(p-2):
        pivot = a[:, j, j]
        keep = pivot > tolerances[:, j]
        inv = np.divide(1, pivot, where=keep, out=np.zeros_like(pivot))
        v = a[:, j, j+1:]
        a[:, j+1:, j+1:] -= inv[:, None, None] * v[:, None, :] * v[:, :, None]
    ok = a[:, -2, -2] > tolerances[:, -2]
    return np.divide(a[:, -2, -1], a[:, -2, -2], where=ok, out=np.full(len(a), np.nan))


def fit(name, keys, minutes, days, paces, bootstrap=True):
    """Keys identify depth rows. Paces are supplied by key under each alternative assignment."""
    kinds = {k: classify(minutes[k]) for k in keys}
    bands = sorted({b for _, b, _ in kinds.values()})
    grouped = defaultdict(list)
    for k, (label, band, km) in kinds.items():
        grouped[days[k]].append([band == b for b in bands] + [km, label == "level", label == "up", log(paces[k])])
    products = []
    for d in sorted(grouped):
        a = np.array(grouped[d], dtype=float)
        a -= a.mean(axis=0)
        products.append(a.T @ a)
    values = coefficient(np.array(products), bootstrap)
    count = [sum(x[0] == choice for x in kinds.values()) for choice in ("down", "up", "level")]
    out = f"{name}: {len(keys)} tracks {len(grouped)} days, down/up/level {'/'.join(map(str, count))}, {values[0]:+.5f}"
    if bootstrap:
        draws = np.sort(values[1:][np.isfinite(values[1:])])
        k = len(draws) // 40
        out += f" ({draws[k-1]:+.5f}, {draws[-k]:+.5f}), {4000-len(draws)} failed"
    print(out)
    return count, values[0]
