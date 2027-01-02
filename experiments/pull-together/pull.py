"""Do two companions close the distance between them, or do they just happen to stay near? pull.py GOM/gps.csv [--plan|--extra]

At each fix of a whale B, from fixes already made: the way to its companion A. Does B's next hour go that way, beyond B's own past
and A's last hour? The way is measured from a fix of B that enters no velocity of B, so that a bad fix cannot look like an approach."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import again
import one_ahead as o

CAP, LIMIT = 5.0, .01


def rows(T, ahead=1.0, near=8.0, pair=o.PAIR):
    out = []
    for who, (b, a) in enumerate((pair, pair[::-1])):
        v, u = T[b], T[a]
        t = v[:, 0]
        for i in range(2, len(v)):
            k, n = o.pick(t, t[i] + .65 * ahead, t[i] + 1.7 * ahead, t[i] + ahead), np.searchsorted(u[:, 0], t[i], "right") - 1
            if k <= i or n < 1 or t[i] - u[n, 0] > o.FRESH:
                continue
            c = o.motion(u, n, 1.)
            used, own = {i}, []
            for h in (1., 3., 6., 12.):
                j = o.pick(t[:i], t[i] - 1.7 * h, t[i] - .65 * h, t[i] - h)
                own.append(None if j < 0 else (v[i, 1:] - v[j, 1:]) / (t[i] - t[j]))
                used.add(j)
            if own[0] is None or c is None:
                continue
            m = [q for q in range(max(0, i - 8), i) if q not in used and abs(t[q] - u[n, 0]) < .5]
            if not m:
                continue
            m = min(m, key=lambda q: abs(t[q] - u[n, 0]))
            way = u[n, 1:] - v[m, 1:] + c * (t[m] - u[n, 0])                   # A brought to the time of B's fix along its own course
            d = np.hypot(*way)
            if d >= near:
                continue
            own = [own[0]] + [own[0] * 0 if x is None else x for x in own[1:]]
            out.append((who, t[i], np.array(own + [c]), way * min(1, CAP / max(d, 1e-9)), (v[k, 1:] - v[i, 1:]) / (t[k] - t[i])))
    return [np.array(x) for x in zip(*out)]


def moved(T, seed):
    """no link: A's track of another time, 24 hours or more away, set down where A was at the start of each half day"""
    rng = np.random.default_rng(seed)
    b, a = o.PAIR
    v, u = T[b], T[a]
    lo, hi, parts = max(v[0, 0], u[0, 0]), min(v[-1, 0], u[-1, 0]), []
    for s in np.arange(lo, hi, 12.):
        r = u[(u[:, 0] >= s) & (u[:, 0] < s + 12)]
        if len(r) < 5:
            continue
        for _ in range(50):
            x = rng.uniform(u[0, 0], u[-1, 0] - 12)
            w = u[(u[:, 0] >= x) & (u[:, 0] < x + 12)].copy()
            if abs(x - s) > 24 and len(w) > 10:
                break
        else:
            continue
        w[:, 0] += s - x
        w[:, 1:] += r[0, 1:] - w[0, 1:]
        parts.append(w)
    X = [rows({b: v, a: w}) for w in parts]
    X = [x for x in X if len(x) and len(x[0])]
    return [np.concatenate(z) for z in zip(*X)]


def stranger(a):
    path, seed = a
    D = moved(again.load(path), seed)
    r, w, p, *_ = o.test(D[2], D[3], D[4], D[1], np.random.default_rng(seed), 199)
    return p if w > 0 else 1., len(D[1])


def planted(a):
    path, size, seed = a
    rng = np.random.default_rng(seed)
    _, t, X, C, Y = rows(again.load(path))
    f = X.transpose(0, 2, 1).reshape(-1, X.shape[1])
    own = np.einsum("nkx,k->nx", X, np.linalg.lstsq(f, Y.reshape(-1), rcond=None)[0])
    k, R, hit = o.folds(t)[0], o.rest(X, C), []
    for _ in range(15):
        z = rng.uniform(0, 2 * np.pi, k.max() + 1)[k]
        c, s, e = np.cos(z), np.sin(z), Y - own
        r, w, p, *_ = o.test(X, C, own + np.c_[c * e[:, 0] - s * e[:, 1], s * e[:, 0] + c * e[:, 1]] + size * R, t, rng, 199)
        hit.append(p <= LIMIT and w > 0)
    return size, np.mean(hit)


def main():
    path = sys.argv[1]
    T = again.load(path)
    who, t, X, C, Y = rows(T)
    print(f"{len(t)} forecasts, {(who == 0).sum()} and {(who == 1).sum()}, {len(np.unique(t // o.BLOCK))} blocks of six hours; way to the companion: median {np.median(np.hypot(*C.T)):.1f} km")
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            f = list(ex.map(stranger, [(path, s) for s in range(120)]))
            p = np.array([x for x, _ in f])
            print(f"  companion's track of another day: p <= .05 in {(p <= .05).mean():.0%}, p <= .01 in {(p <= .01).mean():.0%} of 120 seas, about {np.mean([n for _, n in f]):.0f} forecasts")
            r = list(ex.map(planted, [(path, s, 10 * i + j) for i, s in enumerate((0, .05, .1, .2)) for j in range(6)]))
        for s in (0, .05, .1, .2):
            print(f"  closes {s:.0%} of the distance in an hour: found in {np.mean([h for x, h in r if x == s]):.0%} of 90 seas")
        return
    rng = np.random.default_rng(20270101)

    def line(name, t, X, C, Y, n=999):
        if len(t) < 60:
            print(f"  {name}: {len(t)} forecasts, too few")
            return 1., 0.
        r, w, p, mean, hi = o.test(X, C, Y, t, rng, n)
        print(f"  {name}: closes {w:+.1%} of the distance in an hour, removes {r:+.1%} of the error, by chance {mean:+.1%} (to {hi:+.1%}), p {p:.4f}, {len(t)} forecasts")
        return p, w

    p, w = line("both whales", t, X, C, Y, 4999)
    print("  ->", "they close the distance" if p <= LIMIT and w > 0 else "not shown")
    if "--extra" not in sys.argv:
        return
    d = np.hypot(*C.T)
    for i in (0, 1):
        k = who == i
        line(f"only {o.PAIR[i]} moving to the other", t[k], X[k], C[k], Y[k])
    for lo, hi in ((0, 1), (1, 8), (2, 8)):
        k = (d >= lo) & (d < hi)
        line(f"{lo} to {hi} km apart", t[k], X[k], C[k], Y[k])
    for h in (2., 3.):
        line(f"{h:g} hours ahead", *rows(T, ahead=h)[1:])
    line("4 satellites", *rows(again.load(path, 4))[1:])
    line("without the companion's last hour in the forecast", t, X[:, :4], C, Y)


if __name__ == "__main__":
    main()
