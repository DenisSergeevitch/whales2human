"""Chosen after the map was read: attempts to break "listeners stay after a companion begins to click".

checks.py S06 clall.txt retag.csv
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import data as d
import listener_map as m

CUE = d.CUES.index("began to click, 5 min")
DAYS = sorted({t[:8] for t in d.ADD})


def under(c, k):
    """seconds since the caller last went under, at second k of its record"""
    z = np.nan_to_num(m.G["W"][c].z)
    n = np.arange(len(z))
    return (n - np.maximum.accumulate(np.where(z < 10, n, -10**9)))[k]


def cell(by, mode="plan", days=None, spread=None):
    """U, V, events and forecast after the cue, one cell; mode changes the cue or what is taken out"""
    R = []
    for x in sorted(d.ADD):
        for c in sorted(d.ADD):
            if x == c or x[:8] != c[:8] or c not in m.G["cue"] or (days and x[:8] not in days):
                continue
            q, W = m.G["L"][0][x], m.G["W"]
            k = q["t"] + W[x].t0 - W[c].t0 + (by[c] if by else 0)
            ok = (k >= 330) & (k < len(W[c].z))
            k = np.where(ok, k, 0)
            ok &= m.G["fine"][c][k] & ~np.isnan(W[c].doing[k]).any(1)
            u = under(c, k)
            cue = m.G["cue"][c][k][:, CUE]
            if mode == "dive":                                         # no sound: the companion went under 2 to 7 minutes ago
                cue = ((u > 120) & (u <= 420)).astype(float)
            N = [np.ones(len(k)), *W[c].doing[k].T]
            if mode == "minutes":                                      # take out the time since it went under, minute by minute
                N += [((u > a * 60) & (u <= a * 60 + 60)).astype(float) for a in range(0, 12)]
            if mode == "bare":
                N = N[:1]
            R.append((q["r"][ok], q["w"][ok], q["p"][ok], cue[ok], np.stack(N, 1)[ok], np.array([hash((x, c, n)) for n in q["n"][ok]])))
    r, w, p, x, N, rest = (np.concatenate(v) for v in zip(*R))
    H = (N * w[:, None]).T @ N + np.eye(N.shape[1]) * 1e-6
    e = x - N @ np.linalg.solve(H, (N * w[:, None]).T @ x)
    r2 = r - w * (N @ np.linalg.solve(H, N.T @ r))
    return e @ r2, (e * e * w).sum(), ((r + p > .5) & (x > 0)).sum(), (p * x).sum(), len(set(rest[x > 0]))


def slid(a):
    seed, mode, days, lo, hi = a
    rng = np.random.default_rng([5, seed])
    return cell({t: int(rng.choice([-1, 1]) * rng.integers(lo, hi + 1)) for t in d.ADD}, mode, days)[:2]


def main():
    a = sys.argv[1:]
    m.load(*a)
    J = [("as planned", "plan", None, 600, 2400), ("slides of 10 to 60 min", "plan", None, 600, 3600), ("slides of 20 to 60 min", "plan", None, 1200, 3600),
         ("slides of 5 to 20 min", "plan", None, 300, 1200), ("nothing of the companion's movement taken out", "bare", None, 600, 2400),
         ("also taken out: minutes since the companion went under", "minutes", None, 600, 2400),
         ("no sound: companion went under 2 to 7 min ago", "dive", None, 600, 2400)]
    J += [("without " + x, "plan", [y for y in DAYS if y != x], 600, 2400) for x in DAYS] + [("only " + x, "plan", [x], 600, 2400) for x in DAYS]
    with ProcessPoolExecutor(8, initializer=m.start, initargs=tuple(a)) as ex:
        R = list(ex.map(slid, [(s, *j[1:]) for j in J for s in range(999)], chunksize=60))
        fresh = np.array(list(ex.map(m.one, [(10**5 + s, {}) for s in range(1998)], chunksize=30)))
    for i, j in enumerate(J):
        n = np.array(R[999 * i:999 * i + 999])
        U, V, y, p, k = cell(None, j[1], j[2])
        zn = n[:, 0] / np.sqrt(n[:, 1] + 1e-9)
        z = (U / np.sqrt(V + 1e-9) - zn.mean()) / (zn.std() + 1e-9)
        print(f"{j[0]:56s} left {y} times, forecast {p:4.1f}, {k} rests of a pair   z {z:+.2f}   p {(1 + (np.abs(zn - zn.mean()) >= abs(z * zn.std())).sum()) / 1000:.3f}")
    z0 = fresh[:, :, 0] / np.sqrt(fresh[:, :, 1] + 1e-9)
    old, new = z0[:999], z0[999:]
    top = np.abs((new - old.mean(0)) / old.std(0)).reshape(999, -1).max(1)
    print(f"whole map: a fresh slid sea reaches |z| 3.53 somewhere in {np.mean(top >= 3.53):.3f}")


if __name__ == "__main__":
    main()
