"""One whale is already hunting when its companion goes down. Does the second choose the first one's depth? first_down.py GOC [--plan|--extra]

GOC holds accessory.csv.zip and gps.csv of doi:10.5441/001/1.rj857167. One row per dive of a whale B below 200 m that starts while
a companion A within 5 km has been at the bottom of its dive for a minute or more. Known at that second: A's depth so far."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import tracks
from catch_up import where
from tags import load

NEAR, REACH, SINCE = 5.0, 6, 60


def whole(t, z, deep=200., bottom=.8):
    """start, end, second at which the bottom begins (first deeper than 80% of the greatest depth), hunting depth, index of the start"""
    e, out = np.flatnonzero(np.diff(np.r_[0, (z >= 10).astype(int), 0])), []
    for a, b in zip(e[::2], e[1::2]):
        if a > 60 and b < len(z) and z[a:b].max() >= deep:
            k = np.flatnonzero(z[a:b] >= bottom * z[a:b].max())
            out.append((t[a], t[b - 1], t[a + k[0]], np.median(z[a:b][k]), a))
    return np.array(out)


def rows(D, Z, G, near=(0, NEAR), since=SINCE, most=np.inf):
    """B, number of its dive, A, number of A's dive, seconds since A's dive began"""
    out = []
    for b, u in D.items():
        for j in range(3, len(u)):
            T, best = u[j, 0], None
            p = where(G[b], T)
            for a, v in D.items():
                if a == b or p is None:
                    continue
                i = np.searchsorted(v[:, 0], T, "right") - 1
                if i < 0 or v[i, 1] < T or not since <= T - v[i, 2] < most:
                    continue
                q = where(G[a], T)
                if q is None or not near[0] <= np.hypot(*(p - q)) < near[1]:
                    continue
                d = float(np.hypot(*(p - q)))
                if best is None or d < best[0]:
                    best = (d, a, i, int(T - v[i, 0]))
            if best:
                out.append((b, j, *best[1:]))
    return out


def sofar(D, Z, a, i, s):
    """log of A's median depth over the last five minutes at the bottom, s seconds after its dive i began; NaN if it was not there"""
    v, z = D[a][i], Z[a][1]
    k = int(v[4]) + s
    if k >= len(z) or v[0] + s > v[1] or v[0] + s - v[2] < SINCE:
        return np.nan
    return np.log(np.median(z[max(k - 300, int(v[4] + v[2] - v[0])):k + 1]))


def table(D, Z, R):
    """B's depth, its own past, and A's depth so far: the true dive first, then A's other dives at the same time since their start"""
    y, X, C, W = [], [], [], []
    for b, j, a, i, s in R:
        h = np.log(D[b][:, 3])
        c = [sofar(D, Z, a, k, s) for k in [i] + [k for k in range(max(0, i - REACH), min(len(D[a]), i + REACH + 1)) if k != i]]
        if np.isnan(c[0]):
            continue
        c = [x for x in c if x == x]
        if len(c) >= 4:
            y.append(h[j]); X.append((h[j - 1], h[j - 3:j].mean(), h[max(0, j - 12):j].mean())); C.append(np.array(c)); W.append(b)
    return np.array(y), np.array(X), C, W


def base(X, W):
    names = sorted(set(W))
    return np.linalg.qr(np.c_[X, np.array([[float(w == n) for n in names] for w in W])])[0]


def pull(y, c, Q):
    """share of the way to A's depth that B goes, beyond its own past; partial correlation"""
    y, c = y - Q @ (Q.T @ y), c - Q @ (Q.T @ c)
    return c @ y / (c @ c), c @ y / np.sqrt((c @ c) * (y @ y))


def test(T, rng, n=1999, true=None):
    y, X, C, W = T
    Q = base(X, W)
    pick = lambda: np.array([c[rng.integers(len(c))] for c in C])
    c = np.array([c[0] for c in C]) if true is None else true
    w, r = pull(y, c, Q)
    null = np.array([pull(y, pick(), Q)[1] for _ in range(n)])
    return w, r, (1 + (null >= r).sum()) / (n + 1), null.mean(), np.percentile(null, 95)


def planted(a):
    """another dive of A stands in for the true one, and B goes `share` of the way to it"""
    T, share, seed = a
    y, X, C, W = T
    rng, hit = np.random.default_rng(seed), []
    for _ in range(10):
        c = np.array([x[rng.integers(1, len(x))] for x in C])
        hit.append(test((y + share * (c - y), X, C, W), rng, 299, c)[2] <= .05)
    return share, np.mean(hit)


def main():
    G = tracks.load(sys.argv[1] + "/gps.csv")
    Z = {k: v for k, v in load(sys.argv[1]).items() if k in G}
    D = {k: whole(*v) for k, v in Z.items()}
    D = {k: v for k, v in D.items() if len(v) >= 8}
    R = rows(D, Z, G)
    T = table(D, Z, R)
    y, X, C, W = T
    e = y - base(X, W) @ (base(X, W).T @ y)
    print(f"{len(y)} dives of {len(set(W))} whales begun while a companion within {NEAR:.0f} km was at the bottom; it had gone down {np.median([r[4] for r in R]) / 60:.0f} min before; spread of B's depth beyond its own past {np.exp(e.std()) - 1:.0%}; ",
          {k: W.count(k) for k in sorted(set(W))})
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            f = list(ex.map(planted, [(T, s, 100 * i + j) for i, s in enumerate((0, .1, .2, .3)) for j in range(24)]))
        for s in (0, .1, .2, .3):
            print(f"  B goes {s:.0%} of the way: found in {np.mean([h for q, h in f if q == s]):.0%} of 240 seas")
        return
    rng = np.random.default_rng(20270105)

    def line(name, T, n=999):
        if len(T[0]) < 30:
            print(f"  {name}: {len(T[0])} dives, too few")
            return 1.
        w, r, p, mean, hi = test(T, rng, n)
        print(f"  {name}: goes {w:+.0%} of the way, partial r {r:+.3f}, with A's other dives {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {len(T[0])} dives", flush=True)
        return p

    p = line("B's depth and the depth at which A is hunting", T, 9999)
    print("  ->", "B goes to where A is" if p <= .05 else "not shown")
    if "--extra" not in sys.argv:
        return
    for lo, hi in ((60, 300), (300, 900), (900, 7200)):
        line(f"A at the bottom for {lo // 60} to {hi // 60} min", table(D, Z, rows(D, Z, G, since=lo, most=hi)))
    for lo, hi in ((0, 1), (1, 5), (5, 20), (20, 300)):
        line(f"A {lo} to {hi} km away", table(D, Z, rows(D, Z, G, (lo, hi))))
    for k in sorted(set(W)):
        line(f"without B = {k}", table(D, Z, [q for q in R if q[0] != k]))
    for deep, bottom in ((200, .6), (300, .8)):
        E = {k: whole(*v, deep, bottom) for k, v in Z.items()}
        E = {k: v for k, v in E.items() if len(v) >= 8}
        line(f"dives below {deep} m, bottom from {bottom}", table(E, Z, rows(E, Z, G)))


if __name__ == "__main__":
    main()
