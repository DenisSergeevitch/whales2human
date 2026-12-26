"""Is one whale of a pair always the first to change course? first.py gps.csv [--plan]

News of an hour, on half-hour steps. For each pair: agreement of a's news with b's half an hour later, less with b's half an hour earlier."""
import itertools
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tracks import load

HALF, GAP, NEAR = 1800., 5400., 5.0


def frame(v, t):
    """position at times t, nan where the fixes around lie more than GAP apart"""
    p = np.array([np.interp(t, v[:, 0], v[:, c]) for c in (1, 2)]).T
    j = np.clip(np.searchsorted(v[:, 0], t), 1, len(v) - 1)
    p[(v[j, 0] - v[j - 1, 0] > GAP) | (t < v[0, 0]) | (t > v[-1, 0])] = np.nan
    return p


def news(p, w=(.94, -.25)):
    """steps are half hours: the hour ahead less what the last one and three hours foretell"""
    n = np.full_like(p, np.nan)
    n[6:-2] = (p[8:] - p[6:-2]) - w[0] * (p[6:-2] - p[4:-4]) - w[1] * (p[6:-2] - p[:-8]) / 3
    return n


def one(va, vb, lag=1):
    lo, hi = max(va[0, 0], vb[0, 0]), min(va[-1, 0], vb[-1, 0])
    t = np.arange(np.ceil(lo / HALF) * HALF, hi, HALF)
    if len(t) < 16:
        return None
    a, b = frame(va, t), frame(vb, t)
    A, B = news(a), news(b)
    near = np.hypot(*(a - b).T) < NEAR
    f, l = np.zeros(len(t)), np.zeros(len(t))
    after = (A[:-lag] * B[lag:]).sum(1)
    before = (A[lag:] * B[:-lag]).sum(1)
    f[:-lag] = np.where(near[:-lag], np.nan_to_num(after), 0)
    l[lag:] = np.where(near[lag:], np.nan_to_num(before), 0)
    k = near & np.isfinite(A).all(1) & np.isfinite(B).all(1)
    if k.sum() < 15:
        return None
    g = (t // 21600).astype(int)
    u, i = np.unique(g, return_inverse=True)
    z = np.sqrt((A[k] ** 2).sum() * (B[k] ** 2).sum())
    return np.bincount(i, f - l) / z, k.sum(), (A[k] * B[k]).sum() / z, f.sum() / z, l.sum() / z


def test(V, rng, n, lag=1):
    """chance: in every block of six hours the two whales change names at random"""
    R = {f"{a}-{b}": r for a, b in itertools.combinations(V, 2) if (r := one(V[a], V[b], lag))}
    real = sum(abs(r[0].sum()) for r in R.values())
    null = sum((np.abs(rng.choice([-1., 1.], (n, len(r[0]))) @ r[0]) for r in R.values()), np.zeros(n))
    return R, real, (1 + (null >= real - 1e-12).sum()) / (n + 1), null


def planted(a):
    """answer hidden: b is made from a's own track, `late` minutes behind, seen at b's own fix times, plus a wander of its own and GPS error"""
    path, late, seed = a
    rng, T, hit = np.random.default_rng(seed), load(path), []
    names = [x for x in itertools.combinations(T, 2) if one(T[x[0]], T[x[1]])]
    for _ in range(40):
        s, null = 0, np.zeros(399)
        for x, y in names:
            va, vb = (T[x], T[y]) if rng.random() < .5 else (T[y], T[x])
            t = vb[:, 0]
            i = (t > va[0, 0] + 7200) & (t < va[-1, 0])
            t = t[i]
            own = np.cumsum(rng.normal(0, 1, (len(t), 2)) * np.sqrt(np.diff(t, prepend=t[0]) / 3600)[:, None], 0)
            for c in (0, 1):                                                # the wander stays within a few km
                own[:, c] -= np.interp(t, t[::12], own[::12, c])
            p = np.array([np.interp(t - late * 60, va[:, 0], va[:, c]) for c in (1, 2)]).T + own + rng.normal(0, .15, (len(t), 2))
            r = one(va, np.c_[t, p])
            if r:
                s += abs(r[0].sum()); null += np.abs(rng.choice([-1., 1.], (399, len(r[0]))) @ r[0])
        hit.append((1 + (null >= s - 1e-12).sum()) / 400 <= .05)
    return late, np.mean(hit)


def main():
    path = sys.argv[1]
    V = load(path)
    if "--plan" in sys.argv:
        R, *_ = test(V, np.random.default_rng(0), 9)
        print("pairs and half-hour steps within 5 km:", {k: int(r[1]) for k, r in R.items()})
        with ProcessPoolExecutor(6) as ex:
            r = list(ex.map(planted, [(path, m, 100 * m + j) for m in (0, 5, 10, 15, 20, 30) for j in range(5)]))
        for m in (0, 5, 10, 15, 20, 30):
            print(f"  one whale of each pair always {m} minutes behind: found in {np.mean([h for x, h in r if x == m]):.0%} of 200 seas")
        return
    rng = np.random.default_rng(20261227)
    for lag in (1, 2):
        R, real, p, null = test(V, rng, 9999, lag)
        print(f"steps of {30 * lag} minutes: sum of leads {real:.2f}, by chance {null.mean():.2f} (to {np.percentile(null, 95):.2f}), p {p:.4f}")
        for k, r in R.items():
            q = np.abs(rng.choice([-1., 1.], (9999, len(r[0]))) @ r[0])
            print(f"  {k}: same time {r[2]:+.2f}, second whale later {r[3]:+.2f}, earlier {r[4]:+.2f}, p {(1 + (q >= abs(r[0].sum()) - 1e-12).sum()) / 10000:.3f}, {r[1]} steps")


if __name__ == "__main__":
    main()
