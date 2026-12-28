"""Does a whale's next dive go towards the depth at which its companion has just hunted? catch_up.py DIR [--plan|--extra]

DIR holds accessory.csv.zip and gps.csv of doi:10.5441/001/1.rj857167. One row per dive of a whale B that follows within an
hour on a dive of its own: the depth of the last dive that a companion A had finished before B went down. A is within 5 km by GPS."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import tracks
from tags import dives, load

NEAR, FRESH, REST = 5.0, 3600, 3600


def where(v, t):
    """position at t, straight between fixes at most 1.5 hours apart"""
    j = np.searchsorted(v[:, 0], t)
    if j < 1 or j >= len(v) or v[j, 0] - v[j - 1, 0] > 5400:
        return None
    return v[j - 1, 1:] + (t - v[j - 1, 0]) / (v[j, 0] - v[j - 1, 0]) * (v[j, 1:] - v[j - 1, 1:])


def rows(D, G, near=(0, NEAR), fresh=FRESH, during=False):
    """(B, dive of B, A, dive of A). during: A's dive overlaps B's new dive by half instead (the known link of T-1566)"""
    out = []
    for b, u in D.items():
        for j in range(3, len(u)):
            T = u[j, 0]
            if T - u[j - 1, 1] > REST:
                continue
            p = where(G[b], T)
            best = None
            for a, v in D.items():
                if a == b or p is None or a not in G:
                    continue
                q = where(G[a], T)
                if q is None or not near[0] <= np.hypot(*(p - q)) < near[1]:
                    continue
                if during:
                    o = np.minimum(u[j, 1], v[:, 1]) - np.maximum(T, v[:, 0])
                    i = int(o.argmax())
                    ok = o[i] >= .5 * min(u[j, 1] - T, v[i, 1] - v[i, 0])
                else:
                    i = np.searchsorted(v[:, 1], T, "right") - 1
                    ok = i >= 0 and T - v[i, 1] <= fresh
                if ok and i >= 0:
                    d = float(np.hypot(*(p - q)))
                    if best is None or d < best[0]:                    # the nearest companion only
                        best = (d, a, i)
            if best:
                out.append((b, j, best[1], best[2]))
    return out


def pull(R, z, hours=None):
    """weight of the companion's last depth in B's next one, beside B's own last, mean of three, and own level; log units"""
    names = sorted({r[0] for r in R})
    y = np.array([z[b][j] for b, j, _, _ in R])
    X = np.array([[z[b][j - 1], z[b][j - 3:j].mean()] + [float(b == n) for n in names] for b, j, _, _ in R])
    c = np.array([z[a][i] for _, _, a, i in R])
    Q = np.linalg.qr(X)[0]
    y, c = y - Q @ (Q.T @ y), c - Q @ (Q.T @ c)
    return float(c @ y / (c @ c)), float(c @ y / np.sqrt((c @ c) * (y @ y)))


def turn(z, rng):
    """every whale's depths move along its own dives by at least five places, order kept"""
    return {w: np.roll(v, rng.integers(5, len(v) - 4)) if len(v) > 12 else rng.permutation(v) for w, v in z.items()}


def test(R, z, rng, n=1999):
    """chance: only the companions' depths are moved, B keeps its own"""
    r, k = pull(R, z)
    null = []
    for _ in range(n):
        t = turn(z, rng)
        y = {**{("B", w): v for w, v in z.items()}, **{("A", w): v for w, v in t.items()}}
        null.append(pull([(("B", b), j, ("A", a), i) for b, j, a, i in R], y)[1])
    null = np.array(null)
    return r, k, (1 + (null >= k).sum()) / (n + 1), null.mean(), np.percentile(null, 95)


def planted(a):
    R, z, share, seed = a
    rng, hit = np.random.default_rng(seed), []
    order = sorted(R, key=lambda r: r[1])
    for _ in range(20):
        t = turn(z, rng)
        for b, j, c, i in order:
            t[b][j] += share * (t[c][i] - t[b][j])
        hit.append(test(R, t, rng, 199)[2] <= .05)
    return share, np.mean(hit)


def get(folder, deep=200.0, bottom=.8):
    G = tracks.load(os.path.join(folder, "gps.csv"))
    D = {w: dives(t, z, deep=deep, bottom=bottom) for w, (t, z) in load(folder).items()}
    return {w: v for w, v in D.items() if len(v) >= 8 and w in G}, G


def main():
    D, G = get(sys.argv[1])
    z = {w: np.log(v[:, 2]) for w, v in D.items()}
    R = rows(D, G)
    count = {}
    for b, _, a, _ in R:
        count["-".join(sorted((a, b)))] = count.get("-".join(sorted((a, b))), 0) + 1
    print(f"{len(R)} dives of {len({r[0] for r in R})} whales after a finished dive of a companion within {NEAR:.0f} km;", count)
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            r = list(ex.map(planted, [(R, z, s, 10 * i + j) for i, s in enumerate((0, .1, .2, .3)) for j in range(6)]))
        for s in (0, .1, .2, .3):
            print(f"  B closes {s:.0%} of the way to the companion's last depth: found in {np.mean([h for x, h in r if x == s]):.0%} of 120 seas")
        return
    rng = np.random.default_rng(20261230)

    def line(name, R, z=z):
        if len(R) < 25:
            print(f"  {name}: {len(R)} dives, too few")
            return
        r, k, p, mean, hi = test(R, z, rng)
        print(f"  {name}: closes {r:+.0%} of the way, partial r {k:+.3f}, by chance {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {len(R)} dives")
        return p

    r, k, p, mean, hi = test(R, z, rng, 9999)
    print(f"  closes {r:+.1%} of the way, partial r {k:+.3f}, by chance {mean:+.3f} (to {hi:+.3f}), one-sided p {p:.4f} -> {'they follow' if p <= .05 else 'not shown'}")
    if "--extra" not in sys.argv:
        return
    line("yardstick, the companion's dive of the same time", rows(D, G, during=True))
    for a, b in ((0, 1), (1, 5), (5, 20), (20, 300)):
        line(f"companion {a} to {b} km away", rows(D, G, near=(a, b)))
    line("finished within 20 min", rows(D, G, fresh=1200))
    line("finished 20 to 60 min before", [x for x in R if D[x[0]][x[1], 0] - D[x[2]][x[3], 1] > 1200])
    big = [x for x in R if x[3] > 0 and abs(D[x[2]][x[3], 2] - D[x[2]][x[3] - 1, 2]) > 100]
    line("after a jump of the companion by over 100 m", big)
    for w in sorted({x[0] for x in R}):
        line(f"without {w} on either side", [x for x in R if w not in (x[0], x[2])])
    for w in sorted({x[0] for x in R}):
        line(f"only {w} following", [x for x in R if x[0] == w])
    line("depth in metres", R, {w: v[:, 2] for w, v in D.items()})
    for deep, bottom in ((100, .8), (300, .8), (200, .6), (200, .9)):
        D2, _ = get(sys.argv[1], deep, bottom)
        line(f"dives below {deep} m, bottom from {bottom:.0%}", rows(D2, G), {w: np.log(v[:, 2]) for w, v in D2.items()})


if __name__ == "__main__":
    main()
