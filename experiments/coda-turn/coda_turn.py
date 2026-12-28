"""Do companions change course together after codas? coda_turn.py S06 retag.csv [--plan|--extra]

Outcome: the common part of what two companions' courses of the next ten minutes hold that their own last half hour did not.
Cue: a coda listed on any tag of the date in the ten minutes before."""
import csv
import hashlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import heading_turn as h

RETAG = "17b37605"
LIMIT = .02
W, BROKEN, FAR = 600, ("sw14_119b", "sw16_133b"), 1800


def codas(path, names):
    out, full = {}, {"sw" + k[5:]: k for k in h.ADD}                             # the table leaves the year out
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest().startswith(RETAG), "a different coda table"
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        k = full.get(r["Tag"])
        if k and k not in BROKEN:
            t = float(r["TsTo"])
            at, gap = h.SKIP.get(k, (np.inf, 0))
            out.setdefault(k[:8], []).append(t + (gap if t > at else 0) + h.ADD[k])
    return {k: np.sort(v) for k, v in out.items()}


def rows(R, N, C):
    """pair, date, time, common part, length of the date, mean depth of both in the last ten minutes"""
    out = []
    for a, b, _ in h.mates(R):
        d = a[:8]
        lo, hi = min(R[k][0] for k in R if k[:8] == d), max(R[k][0] + len(R[k][2]) for k in R if k[:8] == d)
        for t in sorted(set(N[a]) & set(N[b])):
            z = [R[k][2][t - W - R[k][0]:t - R[k][0]].mean() for k in (a, b)]
            out.append((a + b[-1], d, t, float(N[a][t] @ N[b][t]), lo, hi, max(z), min(z)))
    return out


def heard(c, t, lo, hi, w, shift=0.):
    """a coda in the w seconds before t; the listing of the date moved round itself by `shift`"""
    c = np.sort((c - lo + shift) % (hi - lo) + lo)
    return np.searchsorted(c, t) > np.searchsorted(c, t - w)


def cue(T, C, w, shift):
    x = np.zeros(len(T))
    d = np.array([r[1] for r in T])
    for k in np.unique(d):
        i = np.flatnonzero(d == k)
        r = T[i[0]]
        x[i] = heard(C.get(k, np.zeros(0)), np.array([T[j][2] for j in i]), r[4], r[5], w, shift.get(k, 0.))
    return x


def score(y, x, g):
    """common part with a coda before, less without, inside each pair"""
    n = d = 0.
    for k in np.unique(g):
        i = g == k
        u = x[i] - x[i].mean()
        n, d = n + (u * y[i]).sum(), d + (u * u).sum()
    return n / d if d > 0 else 0.


def test(T, C, rng, w=W, y=None, n=1999, base=None):
    y = np.array([r[3] for r in T]) if y is None else y
    g, D = np.array([r[0] for r in T]), {r[1]: r[5] - r[4] for r in T}
    base = base or {}
    f = lambda s: score(y, cue(T, C, w, {k: base.get(k, 0.) + s.get(k, 0.) for k in D}), g)
    real = f({})
    null = np.array([f({k: rng.uniform(FAR, v - FAR) for k, v in D.items()}) for _ in range(n)])
    return real, null.mean(), np.percentile(null, 95), (1 + (null >= real).sum()) / (n + 1)


def planted(a):
    """the listing is first moved to a random place, so the true fit is never used; then `size` is added after codas of that place"""
    T, C, size, seed = a
    rng, hit = np.random.default_rng(seed), []
    y, D = np.array([r[3] for r in T]), {r[1]: r[5] - r[4] for r in T}
    for _ in range(6):
        base = {k: rng.uniform(FAR, v - FAR) for k, v in D.items()}
        hit.append(test(T, C, rng, y=y + size * cue(T, C, W, base), n=299, base=base)[3])
    return size, hit


def main():
    R = h.load(sys.argv[1])
    for k in BROKEN:
        del R[k]
    C = codas(sys.argv[2], R)
    N, _ = h.news(R, W)
    T = rows(R, N, C)
    assert all(len(C.get(r[1], [])) for r in T), 'a date without codas'
    x, y, g = cue(T, C, W, {}), np.array([r[3] for r in T]), np.array([r[0] for r in T])
    print(f"{len(T)} moments; pair, moments, of them with a coda in the ten minutes before: " + ", ".join(f"{k[2:]} {(g == k).sum()} {int(x[g == k].sum())}" for k in np.unique(g)))
    if "--plan" in sys.argv:
        print(f"  spread of the common part {y.std():.2f}, mean {y.mean():+.3f}")
        with ProcessPoolExecutor(6) as ex:
            r = list(ex.map(planted, [(T, C, s, 200 * i + j) for i, s in enumerate((0, .1, .15, .2)) for j in range(100 if s == 0 else 25)]))
        for s in (0, .1, .15, .2):
            p = np.concatenate([v for q, v in r if q == s])
            print(f"  common part larger by {s} after codas: p <= .05 in {(p <= .05).mean():.0%}, p <= {LIMIT} in {(p <= LIMIT).mean():.0%} of {len(p)} seas")
        return
    rng = np.random.default_rng(20270102)

    def line(name, T, C=C, w=W, n=1999, y=None):
        r, mean, hi, p = test(T, C, rng, w, y, n)
        k = cue(T, C, w, {})
        print(f"  {name}: {r:+.3f}, listing moved {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {int(k.sum())} of {len(T)} moments after codas")
        return p

    p = line("common part, after codas less without", T, n=9999)
    print("  ->", "more together after codas" if p <= LIMIT else "not shown")
    if "--extra" not in sys.argv:
        return
    for d in np.unique([r[1] for r in T]):
        line(f"without {d}", [r for r in T if r[1] != d])
    for w in (300, 1200):
        line(f"coda in the last {w // 60} minutes", T, w=w)
    late = {k: v - W for k, v in C.items()}
    line("coda in the same ten minutes as the turn (yardstick)", T, late)
    line("coda in the ten minutes after the turn", T, {k: v - 2 * W for k, v in C.items()})
    line("both deeper than 200 m on average before", [r for r in T if r[7] > 200])
    line("one of them shallower than 200 m before", [r for r in T if r[7] <= 200])
    size = np.array([np.hypot(*N[a][t]) * np.hypot(*N[b][t]) for a, b, _ in h.mates(R) for t in sorted(set(N[a]) & set(N[b]))])
    line("size of the two turns, whatever their direction", T, y=size)
    for k in (0, 1):
        x = cue(T, C, W, {}) == k
        print(f"  mean common part {'after codas' if k else 'without'}: {y[x].mean():+.3f}, as agreement {y[x].sum() / size[x].sum():+.2f}, {x.sum()} moments")

if __name__ == "__main__":
    main()
