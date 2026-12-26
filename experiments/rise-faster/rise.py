"""Does a whale come up faster when its companion is ahead of it on the way up? rise.py GOC [--plan|--extra]

GOC holds accessory.csv.zip and gps.csv of doi:10.5441/001/1.rj857167. One row per ascent of a whale B from a dive below 200 m."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import tracks
from catch_up import where
from tags import load

NEAR, AHEAD, FAR = 5.0, 600, (1800, 10800)


def ascents(t, z, deep=200., bottom=.8):
    """start of the dive, last second at the bottom, arrival at 10 m, depth when leaving the bottom"""
    e, out = np.flatnonzero(np.diff(np.r_[0, (z >= 10).astype(int), 0])), []
    for a, b in zip(e[::2], e[1::2]):
        if a > 60 and b < len(z) and z[a:b].max() >= deep and t[b] - t[a] < (b - a) + 5:
            k = a + np.flatnonzero(z[a:b] >= bottom * z[a:b].max())[-1]
            out.append((t[a], t[k], t[b], z[k]))
    return np.array(out)


def rows(U, G, near=(0, NEAR)):
    """for every ascent with a companion near: whale, number, companions near at that moment"""
    out = []
    for b, u in U.items():
        for j in range(3, len(u)):
            p = where(G[b], u[j, 1])
            if p is None:
                continue
            c = []
            for a in U:
                q = where(G[a], u[j, 1]) if a != b else None
                if q is not None and near[0] <= np.hypot(*(p - q)) < near[1] and U[a][0, 0] < u[j, 1] < U[a][-1, 2]:
                    c.append(a)
            if c:
                out.append((b, j, c))
    return out


def cue(U, R, shift=None, ahead=AHEAD, what=(1, 2)):
    """a companion left the bottom or arrived at the surface within the last `ahead` seconds"""
    x = np.zeros(len(R))
    for n, (b, j, c) in enumerate(R):
        T = U[b][j, 1]
        for a in c:
            s = T + (shift[a] - shift[b] if shift else 0)
            for k in what:
                v = U[a][:, k]
                i = np.searchsorted(v, s, "right") - 1
                if i >= 0 and s - v[i] <= ahead:
                    x[n] = 1
    return x


def own(U, R):
    """log seconds of the ascent beyond its depth, the whale's level, its last ascents and the length of the dive"""
    f = {b: np.log(u[:, 2] - u[:, 1]) - np.log(u[:, 3]) for b, u in U.items()}
    names = sorted({r[0] for r in R})
    y = np.array([f[b][j] for b, j, _ in R])
    X = np.array([[float(b == n) for n in names] + [np.log(U[b][j, 3]), f[b][j - 1], f[b][j - 3:j].mean(), np.log(U[b][j, 1] - U[b][j, 0])] for b, j, _ in R])
    return y, np.linalg.qr(X)[0]


def score(x, y, Q):
    x, y = x - Q @ (Q.T @ x), y - Q @ (Q.T @ y)
    return x @ y / max(x @ x, 1e-9)


def shifts(U, R, rng):
    """each whale's record against the others': any two that meet move by half an hour or more, three hours at most"""
    pairs = {tuple(sorted((b, a))) for b, _, c in R for a in c}
    while True:
        s = {w: rng.uniform(-FAR[1] / 2, FAR[1] / 2) for w in U}
        if all(abs(s[a] - s[b]) > FAR[0] for a, b in pairs):
            return s


def test(U, R, rng, n=1999, x=None, y=None, ahead=AHEAD, base=None, what=(1, 2)):
    y0, Q = own(U, R)
    y = y0 if y is None else y
    add = lambda s: {w: s[w] + (base[w] if base else 0) for w in s}
    zero = {w: 0. for w in U}
    x = cue(U, R, add(zero), ahead, what)
    real = score(x, y, Q)
    null = np.array([score(cue(U, R, add(shifts(U, R, rng)), ahead, what), y, Q) for _ in range(n)])
    return real, (1 + (null <= real).sum()) / (n + 1), null.mean(), np.percentile(null, 5), int(x.sum())


def planted(a):
    U, R, size, seed = a
    rng, hit = np.random.default_rng(seed), []
    y, _ = own(U, R)
    for _ in range(5):
        b = shifts(U, R, rng)
        hit.append(test(U, R, rng, 199, y=y + np.log(1 - size) * cue(U, R, b), base=b)[1] <= .05)
    return size, np.mean(hit)


def get(folder, deep=200., bottom=.8):
    G = tracks.load(folder + "/gps.csv")
    U = {w: ascents(t, z, deep, bottom) for w, (t, z) in load(folder).items()}
    return {w: u for w, u in U.items() if len(u) >= 8 and w in G}, G


def main():
    U, G = get(sys.argv[1])
    R = rows(U, G)
    y, Q = own(U, R)
    x = cue(U, R)
    r = y - Q @ (Q.T @ y)
    print(f"{len(R)} ascents of {len({q[0] for q in R})} whales with a companion within {NEAR:.0f} km, {int(x.sum())} of them with a companion ahead; an ascent takes {np.median([U[b][j, 2] - U[b][j, 1] for b, j, _ in R]) / 60:.1f} min, spread beyond the own forecast {r.std():.1%}")
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            f = list(ex.map(planted, [(U, R, s, 100 * i + j) for i, s in enumerate((0, .03, .05, .1)) for j in range(24)]))
        for s in (0, .03, .05, .1):
            print(f"  ascent {s:.0%} shorter with a companion ahead: found in {np.mean([h for q, h in f if q == s]):.0%} of 120 seas")
        return
    rng = np.random.default_rng(20270103)

    def line(name, U, R, n=999, **k):
        b, p, mean, lo, m = test(U, R, rng, n, **k)
        print(f"  {name}: ascent {np.exp(b) - 1:+.1%} with the cue, by chance {np.exp(mean) - 1:+.1%} (from {np.exp(lo) - 1:+.1%}), p {p:.4f}, {m} of {len(R)} ascents", flush=True)
        return p

    p = line("a companion ahead", U, R, 4999)
    print("  ->", "faster with a companion ahead" if p <= .05 else "not shown")
    if "--extra" not in sys.argv:
        return
    line("only: left the bottom in the last ten minutes", U, R, what=(1,))
    line("only: arrived at the surface in the last ten minutes", U, R, what=(2,))
    for s in (180, 300, 1200):
        line(f"within {s // 60} minutes", U, R, ahead=s)
    for lo, hi in ((0, 1), (1, 5), (5, 20)):
        line(f"companion {lo} to {hi} km away", U, rows(U, G, (lo, hi)))
    for w in sorted({q[0] for q in R}):
        line(f"without ascents of {w}", U, [q for q in R if q[0] != w])
    for deep, bottom in ((200, .6), (300, .8)):
        V, _ = get(sys.argv[1], deep, bottom)
        line(f"dives below {deep} m, bottom from {bottom}", V, rows(V, G))


if __name__ == "__main__":
    main()
