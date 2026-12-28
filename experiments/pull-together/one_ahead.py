"""Does what one whale has just done foretell the other's next hour? one_ahead.py GOM/gps.csv [--plan|--extra]

The pair of the Gulf of Mexico that stayed together for weeks. A forecast at each fix of a whale B, made only from fixes that
already exist at that moment: B's own movement of the last one, three, six and twelve hours, then also the companion's last hour."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import again

PAIR = ("2003GoM-Pma-00843", "2013GoM-Pma-00840")
FOLDS, BLOCK, NEAR, FRESH = 5, 6.0, 5.0, .75


def pick(t, lo, hi, want):
    i, j = np.searchsorted(t, lo), np.searchsorted(t, hi, "right")
    return -1 if i >= j else i + int(abs(t[i:j] - want).argmin())


def motion(v, i, h):
    """velocity over about h hours up to fix i"""
    t = v[:, 0]
    j = pick(t[:i], t[i] - 1.7 * h, t[i] - .65 * h, t[i] - h)
    return None if j < 0 else (v[i, 1:] - v[j, 1:]) / (t[i] - t[j])


def rows(T, ahead=1.0, near=NEAR, fresh=FRESH, pair=PAIR):
    """who (0, 1), time, own past (4, 2), companion's last hour less B's own, next velocity"""
    out = []
    for who, (b, a) in enumerate((pair, pair[::-1])):
        v, u = T[b], T[a]
        t = v[:, 0]
        for i in range(2, len(v)):
            k, n = pick(t, t[i] + .65 * ahead, t[i] + 1.7 * ahead, t[i] + ahead), np.searchsorted(u[:, 0], t[i], "right") - 1
            if k <= i or n < 1 or t[i] - u[n, 0] > fresh or np.hypot(*(u[n, 1:] - v[i, 1:])) >= near:
                continue
            own, c = [motion(v, i, h) for h in (1., 3., 6., 12.)], motion(u, n, 1.)
            if own[0] is None or c is None:
                continue
            own = [own[0]] + [own[0] * 0 if x is None else x for x in own[1:]]
            out.append((who, t[i], np.array(own), c, (v[k, 1:] - v[i, 1:]) / (t[k] - t[i])))
    return [np.array(x) for x in zip(*out)]


def folds(t):
    """whole blocks of six hours, in five stretches of time of the same number of blocks"""
    b = (t // BLOCK).astype(int)
    u, k = np.unique(b, return_inverse=True)
    return k, k * FOLDS // len(u)


def gain(X, C, Y, F):
    """share of the squared error that the cue removes, each stretch forecast with weights from the others; and the weight of the cue"""
    Z = np.concatenate([X, C[:, None]], 1)
    G = [(np.einsum("nkx,njx->kj", Z[F == f], Z[F == f]), np.einsum("nkx,nx->k", Z[F == f], Y[F == f])) for f in range(FOLDS)]
    A, b = sum(g[0] for g in G), sum(g[1] for g in G)
    e0 = e1 = 0
    for f in range(FOLDS):
        P, q, k = A - G[f][0], b - G[f][1], F == f
        w0, w1 = np.linalg.solve(P[:-1, :-1], q[:-1]), np.linalg.solve(P, q)
        e0 += ((Y[k] - np.einsum("nkx,k->nx", X[k], w0)) ** 2).sum()
        e1 += ((Y[k] - np.einsum("nkx,k->nx", Z[k], w1)) ** 2).sum()
    return 1 - e1 / e0, np.linalg.solve(A, b)[-1]


def rest(X, C):
    """the companion's movement that B's own past does not already hold"""
    f = X.transpose(0, 2, 1).reshape(-1, X.shape[1])
    return C - np.einsum("nkx,k->nx", X, np.linalg.lstsq(f, C.reshape(-1), rcond=None)[0])


def test(X, C, Y, t, rng, n=999):
    """chance: what is new in the companion's movement is turned by one random angle for each six hours"""
    k, F = folds(t)
    R = rest(X, C)
    r, w = gain(X, R, Y, F)
    null = []
    for _ in range(n):
        a = rng.uniform(0, 2 * np.pi, k.max() + 1)[k]
        c, s = np.cos(a), np.sin(a)
        null.append(gain(X, np.c_[c * R[:, 0] - s * R[:, 1], s * R[:, 0] + c * R[:, 1]], Y, F)[0])
    null = np.array(null)
    return r, w, (1 + (null >= r).sum()) / (n + 1), null.mean(), np.percentile(null, 95)


def planted(a):
    """answer hidden: B's news turned at random by block, then a part of the companion's news added"""
    path, size, seed = a
    rng = np.random.default_rng(seed)
    _, t, X, C, Y = rows(again.load(path))
    f = X.transpose(0, 2, 1).reshape(-1, X.shape[1])
    own = np.einsum("nkx,k->nx", X, np.linalg.lstsq(f, Y.reshape(-1), rcond=None)[0])
    k, R, hit = folds(t)[0], rest(X, C), []
    for _ in range(20):
        z = rng.uniform(0, 2 * np.pi, k.max() + 1)[k]
        c, s, e = np.cos(z), np.sin(z), Y - own
        r, w, p, *_ = test(X, C, own + np.c_[c * e[:, 0] - s * e[:, 1], s * e[:, 0] + c * e[:, 1]] + size * R, t, rng, 199)
        hit.append(p <= .05 and w > 0)
    return size, np.mean(hit)


def main():
    path = sys.argv[1]
    T = again.load(path)
    who, t, X, C, Y = rows(T)
    print(f"{len(t)} forecasts, {(who == 0).sum()} for {PAIR[0]} and {(who == 1).sum()} for {PAIR[1]}, {len(np.unique(t // BLOCK))} blocks of six hours")
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            r = list(ex.map(planted, [(path, s, 10 * i + j) for i, s in enumerate((0, .1, .2, .3)) for j in range(6)]))
        for s in (0, .1, .2, .3):
            print(f"  weight {s} of the companion's news: found in {np.mean([h for x, h in r if x == s]):.0%} of 120 seas")
        return
    rng = np.random.default_rng(20261231)

    def line(name, *D, n=999):
        r, w, p, mean, hi = test(*D, rng, n)
        print(f"  {name}: removes {r:+.1%} of the error, weight {w:+.2f}, by chance {mean:+.1%} (to {hi:+.1%}), p {p:.4f}, {len(D[-1])} forecasts")
        return p, w

    p, w = line("both whales", X, C, Y, t, n=4999)
    print("  ->", "helps" if p <= .05 and w > 0 else "not shown")
    if "--extra" not in sys.argv:
        return
    for i in (0, 1):
        k = who == i
        line(f"forecast of {PAIR[i]} from the other", X[k], C[k], Y[k], t[k])
    for h in (.5, 2., 3.):
        _, a, b, c, d = rows(T, ahead=h)
        line(f"{h:g} hours ahead", b, c, d, a)
    for h in (.25, .5):
        _, a, b, c, d = rows(T, fresh=h)
        line(f"companion's fix at most {60 * h:.0f} min old", b, c, d, a)
    for lo in (4, 6):
        _, a, b, c, d = rows(again.load(path, lo))
        line(f"{lo} satellites", b, c, d, a)


if __name__ == "__main__":
    main()
