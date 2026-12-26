"""Do companions of the Gulf of California begin their long shallow rests together, as two pairs off Dominica did (T-1621)?
python rest_together.py DIR [--plan]     DIR holds accessory.csv.zip and gps.csv. --plan never compares the true starts of two whales."""
import sys
from itertools import combinations

import numpy as np

import tags
import tracks

TOP, DEEP, LEAST = 4, 60, 480                               # m, m, s: under water below TOP for LEAST or longer, never below DEEP
NEAR, FIX = 5, 7200                                         # km between the whales, s to the nearest fix
WINDOWS, MAIN = (30, 120, 600), 120                         # s between two starts
SLIDE = (600, 2400)                                         # s, chance: how far one record moves, either way


def level(z, w=1800):
    """depth less the surface reading of the sensor: the second percentile of each half hour, joined by lines"""
    q = np.array([np.percentile(z[i:i + w], 2) for i in range(0, len(z) - 60, w)])
    return z - np.interp(np.arange(len(z)), np.arange(len(q)) * w + w / 2, q)


def rests(t, z):
    """start and end of every long shallow rest"""
    z = level(z)
    e = np.flatnonzero(np.diff(np.r_[0, (z >= TOP).astype(int), 0]))
    return np.array([(t[a], t[b - 1] + 1) for a, b in zip(e[::2], e[1::2]) if a and b < len(z) and b - a >= LEAST and z[a:b].max() <= DEEP]).reshape(-1, 2)


def apart(u, v, when):
    """km between two whales at each time, by the nearest fixes; infinite without a fix of both within FIX"""
    at = lambda w: np.abs(w[:, 0][:, None] - when).argmin(0)
    i, j = at(u), at(v)
    d = np.hypot(u[i, 1] - v[j, 1], u[i, 2] - v[j, 2])
    return np.where((abs(u[i, 0] - when) <= FIX) & (abs(v[j, 0] - when) <= FIX), d, np.inf)


def company(folder):
    """pairs of whales: starts of the rests of each while the other's tag ran within NEAR km, all starts of the other, its span"""
    D, G = tags.load(folder), tracks.load(folder + "/gps.csv")
    R = {k: rests(*v) for k, v in D.items()}
    out = []
    for a, b in combinations(sorted(R), 2):
        if a not in G or b not in G:
            continue
        lo, hi = max(D[a][0][0], D[b][0][0]) + SLIDE[1], min(D[a][0][-1], D[b][0][-1]) - SLIDE[1]
        x, y = (r[(r[:, 0] >= lo) & (r[:, 0] <= hi), 0] for r in (R[a], R[b]))
        x, y = x[apart(G[a], G[b], x) <= NEAR], y[apart(G[a], G[b], y) <= NEAR]
        if len(x) and len(y):
            out.append({"a": a, "b": b, "x": x, "y": y, "allx": R[a][:, 0], "ally": R[b][:, 0]})
    return R, out


def hits(p, move=0, w=MAIN):
    """rests of either whale that have a rest of the other beginning within w seconds, b's record moved"""
    f = lambda s, o: (np.abs(s[:, None] - o).min(1) <= w).sum()
    return f(p["x"], p["ally"] + move) + f(p["y"] + move, p["allx"])


def moves(rng, n):
    return rng.uniform(*SLIDE, n) * rng.choice([-1, 1], n)


def test(P, rng, n=9999, w=MAIN):
    real = sum(hits(p, 0, w) for p in P)
    null = sum(np.array([hits(p, m, w) for m in moves(rng, n)]) for p in P)
    return real, null, (1 + (null >= real).sum()) / (n + 1)


def planted(P, share, rng, spread=30):
    """first every pair is put out of step, then in `share` of a's rests b's nearest rest within half an hour begins with it"""
    out = []
    for p in P:
        m = moves(rng, 1)[0]
        q = {**p, "y": p["y"] + m, "ally": p["ally"] + m}
        for s in p["x"]:
            i = np.abs(q["ally"] - s).argmin()
            if rng.random() < share and abs(q["ally"][i] - s) <= 1800:
                old, q["ally"] = q["ally"][i], q["ally"].copy()
                q["ally"][i] = s + rng.normal(0, spread)
                q["y"] = np.where(q["y"] == old, q["ally"][i], q["y"])
        out.append(q)
    return out


def main():
    R, P = company(sys.argv[1])
    rng = np.random.default_rng(20261223)
    print("rests by whale", {k: len(v) for k, v in R.items()})
    for p in P:
        print(f"  {p['a']} and {p['b']}: {len(p['x'])} and {len(p['y'])} rests while within {NEAR} km")
    if "--plan" in sys.argv:
        for share in (0, .25, .5, .75):
            r = [test(planted(P, share, rng), rng, 199) for _ in range(300)]
            print(f"  {share:.0%} of rests begun with the partner's: found in {np.mean([v[2] <= .05 for v in r]):.0%} of 300, mean count {np.mean([v[0] for v in r]):.1f} against {np.mean([v[1].mean() for v in r]):.1f}")
        return
    n = sum(len(p["x"]) + len(p["y"]) for p in P)
    for w in WINDOWS:
        real, null, p = test(P, rng, w=w)
        print(f"{'main ' if w == MAIN else '     '}within {w:3d} s: {real} of {n}, chance {null.mean():.1f} (95% to {np.percentile(null, 95):.0f}), p {p:.4f}")


if __name__ == "__main__":
    main()
