"""Do two companions at depth go up and down together, minute by minute, and does one go before the other? depth_minutes.py GOC [--plan|--extra]

GOC holds accessory.csv.zip and gps.csv of doi:10.5441/001/1.rj857167."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import tracks
from catch_up import where
from tags import load

W, STEP, NEAR, REACH, LIMIT = 120, 60, 5.0, 6, .025


def bottoms(t, z, deep=200., bottom=.8):
    """whole dives below `deep`: start, first and last second at the bottom, index of the start"""
    e, out = np.flatnonzero(np.diff(np.r_[0, (z >= 10).astype(int), 0])), []
    for a, b in zip(e[::2], e[1::2]):
        if a > 60 and b < len(z) and z[a:b].max() >= deep and t[b] - t[a] < (b - a) + 5:
            k = np.flatnonzero(z[a:b] >= bottom * z[a:b].max())
            out.append((t[a], k[0], k[-1], a))
    return out


def news(Z, w=W, **kw):
    """whale -> dives -> {seconds since the start: change of depth over the next w seconds that depth, the last change and the time in the dive do not foretell}"""
    rows, D = [], {}
    for k, (t, z) in Z.items():
        D[k] = bottoms(t, z, **kw)
        for n, (_, i, j, a) in enumerate(D[k]):
            for s in range(int(np.ceil((i + w) / STEP)) * STEP, j - w, STEP):
                q = z[a + i:a + s + 1]
                rows.append((k, n, s, z[a + s + w] - z[a + s], z[a + s] - z[a + s - w], z[a + s] - z[a + s - 60], z[a + s] - q.mean(), z[a + s] - q.max(), s))
    y, X = np.array([r[3] for r in rows], float), np.array([r[4:] for r in rows], float)
    age = np.minimum(X[:, 4] // 300, 11).astype(int)
    X = np.c_[X[:, :4], np.eye(12)[age]]
    for k in Z:                                                        # each whale's own habits
        m = np.array([r[0] == k for r in rows])
        if m.sum() > 50:
            y[m] -= X[m] @ np.linalg.solve(X[m].T @ X[m] + np.eye(X.shape[1]), X[m].T @ y[m])
    N = {k: [{} for _ in d] for k, d in D.items()}
    for (k, n, s, *_), v in zip(rows, y):
        N[k][n][s] = v
    return N, D


def meets(D, N, G, near=(0, NEAR), least=300):
    """pairs of dives whose bottoms overlap by five minutes, the whales near each other"""
    out, names = [], sorted(D)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for m, (ta, i1, j1, _) in enumerate(D[a]):
                for n, (tb, i2, j2, _) in enumerate(D[b]):
                    lo, hi = max(ta + i1, tb + i2), min(ta + j1, tb + j2)
                    if hi - lo >= least and N[a][m] and N[b][n]:
                        p, q = where(G[a], (lo + hi) / 2), where(G[b], (lo + hi) / 2)
                        if p is not None and q is not None and near[0] <= np.hypot(*(p - q)) < near[1]:
                            out.append((a, m, b, n, int(round((tb - ta) / STEP)) * STEP))
    return out


def tables(M, N, lag=0):
    """for each meeting: A's true dive first, then A's other dives laid at the same time since their start. Sum of products, squares.
    lag > 0: A's change is taken that much earlier than B's."""
    T = []
    for a, m, b, n, d in M:
        cell = []
        for i in [m] + [i for i in range(max(0, m - REACH), min(len(N[a]), m + REACH + 1)) if i != m]:
            v = [(N[a][i][s + d - lag], y) for s, y in N[b][n].items() if s + d - lag in N[a][i]]
            if len(v) >= 3:
                x, y = np.array(v).T
                cell.append((x @ y, x @ x, y @ y, len(v)))
            elif i == m:
                break
        if len(cell) >= 4:
            T.append(np.array(cell))
    return T


def test(T, rng, n=1999, true=0):
    """correlation of the news; chance: each meeting gets one of A's other dives instead"""
    f = lambda k: (lambda s: s[0] / np.sqrt(s[1] * s[2]))(sum(c[i] for c, i in zip(T, k)))
    pick = lambda: [int(rng.integers(len(c))) for c in T]                 # the true dive may come up too, else the test is wrong too often
    real = f([0] * len(T)) if not true else f(true)
    null = np.array([f(pick()) for _ in range(n)])
    return real, (1 + (null >= real).sum()) / (n + 1), null.mean(), np.percentile(null, 95), int(sum(c[0][3] for c in T))


def planted(a):
    """the true dive is thrown away; one of the others takes its place, and B gets a share of its news"""
    M, N, lag, share, seed = a
    rng, hit = np.random.default_rng(seed), []
    for _ in range(8):
        T = []
        for m, c in zip(M, tables(M, N, lag)):
            k = rng.permutation(np.arange(1, len(c)))
            x = c[k[0]].copy()
            r = share / np.sqrt(1 - share ** 2)                        # B' = B + r * A: products and squares follow
            x = np.array([x[0] + r * x[1], x[1], x[2] + 2 * r * x[0] + r * r * x[1], x[3]])
            T.append(np.vstack([x, c[k[1:]]]))
        hit.append(test(T, rng, 299)[1] <= LIMIT)
    return lag, share, np.mean(hit)


def both(M):
    """each meeting once with either whale as the one who goes first"""
    return M + [(b, n, a, m, -d) for a, m, b, n, d in M]


def main():
    Z, G = load(sys.argv[1]), tracks.load(sys.argv[1] + "/gps.csv")
    Z = {k: v for k, v in Z.items() if k in G}
    N, D = news(Z)
    M = meets(D, N, G)
    size = np.std([v for d in N.values() for x in d for v in x.values()])
    print(f"{len(M)} meetings of dives of {len({m[0] for m in M} | {m[2] for m in M})} whales within {NEAR:.0f} km, {sum(c[0][3] for c in tables(M, N)):.0f} minutes; the news of two minutes is {size:.0f} m")
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            f = list(ex.map(planted, [(both(M) if lag else M, N, lag, s, 100 * i + j) for lag in (0, W) for i, s in enumerate((0, .05, .1, .2)) for j in range(15)]))
        for lag in (0, W):
            for s in (0, .05, .1, .2):
                print(f"  {'same two minutes' if not lag else 'one goes two minutes before'}, correlation {s}: found in {np.mean([h for l, q, h in f if q == s and l == lag]):.0%} of 120 seas")
        return
    rng = np.random.default_rng(20270104)

    def line(name, M, N, lag=0, n=999):
        T = tables(both(M) if lag else M, N, lag)
        if len(T) < 10:
            print(f"  {name}: {len(T)} meetings, too few")
            return 1.
        r, p, mean, hi, m = test(T, rng, n)
        print(f"  {name}: correlation {r:+.3f}, with the companion's other dives {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {len(T)} meetings, {m} minutes", flush=True)
        return p

    p = line("same two minutes", M, N, 0, 9999)
    q = line("one goes two minutes before", M, N, W, 9999)
    print("  -> together:", "yes" if p <= LIMIT else "not shown", "; one after the other:", "yes" if q <= LIMIT else "not shown")
    if "--extra" not in sys.argv:
        return
    for lag in (60, 180, 240, 300):
        line(f"one goes {lag // 60} minutes before", M, N, lag)
    for lo, hi in ((0, 1), (1, 5), (5, 20), (20, 300)):
        far = meets(D, N, G, (lo, hi))
        line(f"{lo} to {hi} km apart, same two minutes", far, N)
        line(f"{lo} to {hi} km apart, one goes before", far, N, W)
    for k in sorted({m[0] for m in M} | {m[2] for m in M}):
        line(f"without {k}, same two minutes", [m for m in M if k not in m], N)
    for w in (60, 300):
        N2, D2 = news(Z, w)
        line(f"changes over {w // 60} minutes, same time", meets(D2, N2, G, least=2 * w), N2)


if __name__ == "__main__":
    main()
