"""Do companions need to be up together to change course together? meet.py gps.csv DIR [--plan]   (DIR holds accessory.csv.zip)"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import tags
from shared_turn import agree, grid, news, pairs
from tracks import load

NEAR, UP = 5.0, 10.0


def surface(d):
    """whale -> {hour: which seconds it was above 10 m}; hours with every second only"""
    out = {}
    for k, (t, z) in tags.load(d).items():
        s = np.round(t).astype(np.int64)
        h, out[k] = s // 3600, {}
        for q in np.unique(h):
            i = h == q
            if i.sum() >= 3590:
                x = np.zeros(3600, bool)
                x[s[i] % 3600] = z[i] < UP
                out[k][int(q)] = x
    return out


def table(T, up, near=NEAR):
    """pair-hours with depth: news of both, block, joint minutes up from an hour before the change to its end, share of time each was up"""
    P = grid(T)
    N, _ = news(P)
    D, A, B, g, e, who = pairs(P, N)
    i = 0
    J, U, keep = np.full(len(D), np.nan), np.full(len(D), np.nan), []
    hours = []
    names = list(P)
    for x, a in enumerate(names):
        for b in names[x + 1:]:
            hours += [(a, b, q) for q in N[a] if q in N[b] and q in P[b]]
    hours = [h for h in hours if any(lo <= h[2] < hi for lo, hi in EDGE)]
    assert len(hours) == len(D)
    for i, (a, b, q) in enumerate(hours):
        if a in up and b in up and all(o in up[k] for k in (a, b) for o in (q - 1, q)):
            x, y = (np.r_[up[k][q - 1], up[k][q]] for k in (a, b))
            J[i], U[i] = (x & y).sum() / 60, x.mean() * y.mean() * 120
    k = (D < near) & np.isfinite(J)
    return A[k], B[k], g[k], J[k], U[k], who[k], D[k]


def test(A, B, g, hi, rng, n):
    """agreement with much joint time less that with little; chance: the labels of blocks change places"""
    f = lambda m: agree(A[m], B[m]) - agree(A[~m], B[~m])
    real, u = f(hi), np.unique(g)
    of = {b: np.flatnonzero(g == b) for b in u}
    order = np.concatenate([of[b] for b in u])
    null = []
    for _ in range(n):
        lab = np.concatenate([hi[of[b]] for b in rng.permutation(u)])      # runs of labels are kept, moved along the pair-hours
        m = np.empty(len(hi), bool)
        m[order] = np.roll(lab, rng.integers(len(lab)))
        null.append(f(m))
    null = np.array(null)
    return real, (1 + (np.abs(null) >= abs(real)).sum()) / (n + 1), np.percentile(null, [2.5, 97.5])


def planted(a):
    """answer hidden: news made up, sharing one part when both were up together and another when not"""
    seed, much, little, X = a
    rng = np.random.default_rng(seed)
    A, B, g, J, U, who, D = X
    hi = J >= np.median(J)
    hit = []
    for _ in range(50):
        c = rng.normal(0, 1, A.shape)
        s = np.where(hi, much, little)[:, None]
        a_, b_ = (np.sqrt(s) * c + np.sqrt(1 - s) * rng.normal(0, 1, A.shape) for _ in range(2))
        hit.append(test(a_, b_, g, hi, rng, 199)[1] <= .05)
    return much, little, np.mean(hit)


from tracks import ENC, sec                                                  # noqa: E402
EDGE = [(sec(x) / 3600, sec(y) / 3600) for _, x, y in ENC]


def main():
    path, d = sys.argv[1:3]
    T, up = load(path), surface(d)
    X = table(T, up)
    A, B, g, J, U, who, D = X
    print(f"{len(J)} pair-hours within {NEAR:.0f} km with both depths, {len(np.unique(who))} pairs, {len(np.unique(g))} blocks; minutes up together in the two hours: quartiles", np.percentile(J, [0, 25, 50, 75, 100]).round(1), f"; under one minute {np.mean(J < 1):.0%}")
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            r = list(ex.map(planted, [(10 * i + j, m, l, X) for i, (m, l) in enumerate(((.7, .7), (.8, .5), (.8, .4), (.85, .3), (.9, 0))) for j in range(6)]))
        for m, l in dict.fromkeys((x[0], x[1]) for x in r):
            print(f"  agreement {m} when up together much, {l} when little: found in {np.mean([h for x, y, h in r if (x, y) == (m, l)]):.0%} of 300 seas")
        return
    rng = np.random.default_rng(20261226)
    hi = J >= np.median(J)
    r, p, c = test(A, B, g, hi, rng, 9999)
    print(f"  much {agree(A[hi], B[hi]):+.2f}, little {agree(A[~hi], B[~hi]):+.2f}, difference {r:+.2f} (chance {c[0]:+.2f} to {c[1]:+.2f}), two-sided p {p:.4f}")
    from shared_turn import test as turn
    for name, m in (("under one minute together", J < 1), ("under three minutes", J < 3), ("lowest quarter", J <= np.percentile(J, 25)), ("top quarter", J >= np.percentile(J, 75))):
        if m.sum() >= 10:
            print(f"  {name:28s} {agree(A[m], B[m]):+.2f}, p {turn(A[m], B[m], g[m], rng)[1]:.4f}, {m.sum()} pair-hours, {len(np.unique(g[m]))} blocks, {len(np.unique(who[m]))} pairs, median {np.median(D[m]):.1f} km")
    x = J - U
    m = x >= np.median(x)
    print("  minutes above what the two shares of time up foretell: much %+.2f, little %+.2f, p %.3f" % (agree(A[m], B[m]), agree(A[~m], B[~m]), test(A, B, g, m, rng, 1999)[1]))
    for lo, hi_ in ((0, 2), (2, 5)):
        k = (D >= lo) & (D < hi_)
        m = J[k] >= np.median(J[k])
        print(f"  {lo} to {hi_} km: much {agree(A[k][m], B[k][m]):+.2f}, little {agree(A[k][~m], B[k][~m]):+.2f}, {k.sum()} pair-hours")


if __name__ == "__main__":
    main()
