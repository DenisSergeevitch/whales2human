"""A slow click at the surface: does the caller start its next dive sooner than at the most alike surface minute of its other surfacings?

Moment columns: surfacing, row, minutes since surfacing, ln minutes of the dive before, ln max depth of the dive before,
regular clicking (>6 s, nan if unknown), ln(1 + minutes since the last buzz), minutes left until the next dive starts."""
import os
import importlib.util

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("deeprule", os.path.join(HERE, "rule.py"))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

SINCE, DUR = 3, .4            # alike: within 3 minutes since surfacing, within 0.4 in ln duration of the dive before


def moments(T):
    t, z, ago, M = T["t"], T["z"], np.log1p(R.since(T)), []
    clk = np.where(np.isnan(T["clicking"]), np.nan, (T["clicking"] > 6).astype(float))
    D = R.dives(t, z)
    for k in range(len(D) - 1):
        (a, b), (a2, _) = D[k], D[k + 1]
        rows = np.arange(b, a2)
        if np.any(abs(np.diff(t[b - 1:a2 + 1]) - 60) >= 5) or np.isnan(z[b:a2]).any() or (z[b:a2] > R.SURFACE).any():
            continue
        for i in rows:
            if T["heard"][i]:
                M.append((k, i, i - b, np.log(b - a), np.log(np.nanmax(z[a:b])), clk[i], ago[i], a2 - i))
    return np.array(M, float).reshape(-1, 8)


def surfacings(T):
    """Dives, surfacings between two dives, surfacings kept (continuous rows, all at 10 m or less)."""
    t, z, D = T["t"], T["z"], R.dives(T["t"], T["z"])
    kept = sum(1 for (a, b), (a2, _) in zip(D, D[1:]) if not (np.any(abs(np.diff(t[b - 1:a2 + 1]) - 60) >= 5)
                                                                or np.isnan(z[b:a2]).any() or (z[b:a2] > R.SURFACE).any()))
    return len(D), max(len(D) - 1, 0), kept


def expected(M, use=("since", "dur", "clicking")):
    out = np.full(len(M), np.nan)
    for k, m in enumerate(M):
        ok, far = M[:, 0] != m[0], np.zeros(len(M))
        if "since" in use:
            d = abs(M[:, 2] - m[2]) / SINCE; ok &= d <= 1; far += d
        if "dur" in use:
            d = abs(M[:, 3] - m[3]) / DUR; ok &= d <= 1; far += d
        if "depth" in use:
            d = abs(M[:, 4] - m[4]) / DUR; ok &= d <= 1; far += d
        if "clicking" in use:
            ok &= ~(M[:, 5] != m[5]) | np.isnan(M[:, 5]) | np.isnan(m[5])
        if "ago" in use:
            d = abs(M[:, 6] - m[6]) / R.AGO; ok &= d <= 1; far += d
        far = np.where(ok, far, np.inf)
        best = [j[far[j].argmin()] for j in (np.flatnonzero((M[:, 0] == o) & ok) for o in np.unique(M[ok, 0]))]
        if best:
            out[k] = M[best, 7].mean()
    return out
