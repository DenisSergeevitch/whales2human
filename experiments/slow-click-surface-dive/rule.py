"""A slow click while the whale is still deep and not yet climbing: does its dive end sooner? Rule, expected value and score.

Reuses the dive rule and minute tables of T-2258 (../slow-click-hunt-over/rule.py, tables.py)."""
from itertools import product

import numpy as np

SURFACE, DEEP, RISE = 10, 100, 18          # m; m; a moment rose less than 18 m in the minute before
NEAR, FLOOR, ALIKE, INTO, AGO = .2, 10, 18, 10, .7
CASES, WHALES = 10, 5


def dives(t, z):
    """Runs of rows deeper than 10 m, one row a minute, with a row at 10 m or less right before and right after (T-2258 rule 1)."""
    out, start = [], None
    for i in range(1, len(z)):
        if abs(t[i] - t[i - 1] - 60) >= 5 or np.isnan(z[i]):
            start = None
        elif z[i] > SURFACE:
            start = i if z[i - 1] <= SURFACE else start
        elif start is not None:
            out += [(start, i)] if i - start >= 2 else []
            start = None
    return out


def since(T):
    """Rows since the last row with a buzz, at most 60 (T-2258)."""
    k = np.arange(len(T["t"]))
    return k - np.maximum.accumulate(np.where(T["buzz"] > 0, k, -60)).clip(k - 60)


def moments(T, deep=DEEP):
    """Columns: dive, row, depth, rise in the minute before, minutes into the dive, regular clicking (>6 s, nan if unknown),
    ln(1 + minutes since the last buzz), minutes left until the first row at 10 m or less."""
    t, z = T["t"], T["z"]
    rise, ago, M = np.r_[0, z[:-1] - z[1:]], np.log1p(since(T)), []
    clk = np.where(np.isnan(T["clicking"]), np.nan, (T["clicking"] > 6).astype(float))
    for n, (a, b) in enumerate(dives(t, z)):
        for i in range(a + 1, b):
            if z[i] >= deep and rise[i] < RISE and T["heard"][i:b].all():
                M.append((n, i, z[i], rise[i], i - a, clk[i], ago[i], b - i))
    return np.array(M, float).reshape(-1, 8)


def expected(M, use=("depth", "rise", "into", "clicking", "ago")):
    """For each moment the mean minutes left at the most alike moment of each other dive of the same whale."""
    out = np.full(len(M), np.nan)
    for k, m in enumerate(M):
        ok, far = M[:, 0] != m[0], np.zeros(len(M))
        if "depth" in use:
            d = abs(M[:, 2] - m[2]) / max(FLOOR, NEAR * m[2]); ok &= d <= 1; far += d
        if "rise" in use:
            d = abs(M[:, 3] - m[3]) / ALIKE; ok &= d <= 1; far += d
        if "into" in use:
            d = abs(M[:, 4] - m[4]) / INTO; ok &= d <= 1; far += d
        if "clicking" in use:
            ok &= ~(M[:, 5] != m[5]) | np.isnan(M[:, 5]) | np.isnan(m[5])     # a missing value is no obstacle
        if "ago" in use:
            d = abs(M[:, 6] - m[6]) / AGO; ok &= d <= 1; far += d
        far = np.where(ok, far, np.inf)
        best = [j[far[j].argmin()] for j in (np.flatnonzero((M[:, 0] == o) & ok) for o in np.unique(M[ok, 0]))]
        if best:
            out[k] = M[best, 7].mean()
    return out


def marked(T, M):
    """Moments whose minute holds a slow click of this tag (from the second of the row to 60 s later)."""
    i = np.searchsorted(T["t"], T["slow"], side="right") - 1
    return np.isin(M[:, 1], [k for k, s in zip(i, T["slow"]) if k >= 0 and s - T["t"][k] < 60])


def count(M, base, on):
    """Cases (first marked moment of each dive with an expected value), minutes seen, minutes expected."""
    j = np.flatnonzero(on)
    j = j[np.unique(M[j, 0], return_index=True)[1]]
    j = j[~np.isnan(base[j])]
    return len(j), M[j, 7].sum(), base[j].sum()


def flips(g):
    """Chance of a sum this high if each whale's mean difference could as well have the other sign. Exact up to 16 whales."""
    g = g[abs(g) > 1e-9]
    s = np.array(list(product((-1, 1), repeat=len(g)))) if len(g) <= 16 else np.random.default_rng(1).choice([-1, 1], (200000, len(g)))
    return float(((s * g).sum(1) >= g.sum() - 1e-12).mean()) if len(g) else 1.


def score(S, draws=200000, seed=1):
    """S: whale -> (moments, expected, marks). Score: expected minus seen minutes left. Chance rolls marks along each whale's list."""
    rng, total, each = np.random.default_rng(seed), np.zeros(draws), {}
    for w, (M, base, on) in S.items():
        if on.any() and count(M, base, on)[0]:
            each[w] = count(M, base, on)
            less = np.array([(lambda c: c[2] - c[1])(count(M, base, np.roll(on, k))) for k in range(len(M))])
            total += less[rng.integers(0, len(M), draws)]
    n, seen, exp = np.sum(list(each.values()), 0) if each else (0, 0, 0)
    g = np.array([c[2] - c[1] for c in each.values()])
    return dict(cases=int(n), whales=len(each), seen=float(seen), expected=float(exp), p=float((1 + (total >= exp - seen - 1e-9).sum()) / (1 + draws)),
                each=each, sooner=int((g > 1e-9).sum()), later=int((g < -1e-9).sum()), flips=flips(g / [c[0] for c in each.values()]) if each else 1.,
                without=float((g.sum() - g).min()) if len(g) > 1 else 0.)


def verdict(s):
    if s["cases"] < CASES or s["whales"] < WHALES:
        return "NO DECISION"
    ok = s["p"] < .05 and s["expected"] > s["seen"] and s["without"] > 0 and s["flips"] < .05
    return "HELD" if ok else "NOT HELD"


def line(name, s, out):
    out.append(f"{name:<52}{s['cases']:>5}{s['whales']:>7}{s['seen']:>8.0f}{s['expected']:>10.1f}{s['p']:>9.4f}{s['sooner']:>5} to {s['later']}{s['flips']:>8.4f}")


HEAD = f"{'':<52}{'cases':>5}{'whales':>7}{'seen':>8}{'expected':>10}{'chance':>9}{'whales':>10}{'signs':>8}"
