"""How far the planned score can be trusted. Asked by reviewers and written after the score was known, no vote.

    python3 doubts.py"""
from multiprocessing import Pool

import numpy as np

import water as w

W, D = w.water(), w.Data()
A6, MEAN = W["a6_mean"], np.mean(list(W["a6_mean"].values()))
WEST = -0.50                                                                    # the usual way of the real whales, after.txt
SCORE, CHANGES, EXPLAINED = -0.272, -0.184, 0.04                                # of the real whales: score.txt, looks.txt, after.txt
F = np.linalg.pinv(np.c_[D.side.real, D.side.imag] * np.sqrt(D.w)[:, None]) * np.sqrt(D.w)


def alike(a, b, earlier):
    """agreement of a, read `earlier` hours before, with b: whole and changes"""
    t = [x for x in b if x - earlier in a]
    A, B = np.array([a[x - earlier] for x in t]), np.array([b[x] for x in t])
    return [abs((p * q.conj()).mean()) / np.sqrt((abs(p) ** 2).mean() * (abs(q) ** 2).mean()) for p, q in ((A, B), (A - A.mean(), B - B.mean()))]


def lag():
    print("Water at A6 read some hours earlier: how it agrees with A5OE, 10 km from the recorder (whole, changes), and the score of the whales with it")
    for h in (0, 3, 6, 9, 12, 13, 14, 15, 18, 24):
        a, b = alike(W["a6_200"], W["a5oe_200"], h), alike(W["a6_50"], W["a5oe_50"], h)
        w.show(f"  {h:2d} h  200 m {a[0]:.2f} {a[1]:.2f}  50 m {b[0]:.2f} {b[1]:.2f}", w.score(D, D.z, D.of(A6, -h), np.random.default_rng(3), 40000))


def seasons():
    print("Deployments joined")
    early = lambda x: x["deployment"] in ("HAT2017-509", "HAT2018-381")  # noqa: E731
    for name, keep in (("  2017-12 to 2018-10", early), ("  2018-11 to 2020-11", lambda x: not early(x))):
        E = w.Data(keep)
        w.show(name, w.score(E, E.z, E.of(A6), np.random.default_rng(3), 40000))


def made(share, own, far, west, rng):
    """as water.world, moved by A5OE at 200 m at random hours, but every whale also swims `west` m/s to the west"""
    truth, n = W["a5oe_200"], len(D.h)
    both = np.array(sorted(set(truth) & set(A6)))
    U, S = np.zeros(n, complex), np.zeros(n, complex)
    for u in range(D.unit.max() + 1):
        m = np.flatnonzero(D.unit == u)
        t = both[np.minimum(np.searchsorted(both, both[rng.integers(len(both) - 1)] + (D.h[m] - D.h[m[0]]) % 240), len(both) - 1)]
        U[m], S[m] = [truth[x] for x in t.tolist()], [A6[x] for x in t.tolist()]
    axis = np.sqrt((abs(U) ** 2).mean() / 2)
    draw = lambda k: rng.normal(size=k) + 1j * rng.normal(size=k)  # noqa: E731
    block = np.unique(np.floor(D.h / 3) + 1e6 * D.unit, return_inverse=True)[1]
    other = axis * np.sqrt(0.5) * (draw(D.unit.max() + 1)[D.unit] + draw(block.max() + 1)[block])
    V = np.sqrt(share) * U + np.sqrt(1 - share) * other + own * draw(n) - west
    s = np.degrees(D.across(V) * 0.06 / np.exp(rng.uniform(*np.log(far), n))) + D.e * rng.normal(size=n)
    return np.clip(s / D.e, -w.CUT, w.CUT), S


def explained(z, p):
    """the share of the likeness of two whales that goes away with the water, as in after.py"""
    b = (D.w * z * p).sum() / (D.w * p * p).sum()
    c, i, j = D.c, D.i, D.j
    return (c * (b * (z[i] * p[j] + z[j] * p[i]) - b * b * p[i] * p[j])).sum() / (c * z[i] * z[j]).sum()


def widths(z, S):
    """how much the plan widens the interval, for the whole water and for its changes"""
    return [w.widening(a[a > 0]) for a in (D.one.T @ (D.w * abs(z * D.across(x))) for x in (S, S - MEAN))]


def case(job):
    share, own, far, n = job
    lean = lambda west: np.mean([F[0] @ made(share, own, far, west, np.random.default_rng([7, k]))[0] for k in range(25)])  # noqa: E731
    lo, hi, out = 0.0, 3.0, []
    for _ in range(7):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if lean(mid) > WEST else (lo, mid)
    for name, west in (("none", 0.0), ("as real", hi)):
        L, wide = [], np.median([widths(*made(share, own, far, west, np.random.default_rng([11, k]))) for k in range(10)], 0)
        for k in range(n):
            rng = np.random.default_rng([11, k])
            z, S = made(share, own, far, west, rng)
            L.append(w.score(D, z, S, rng, 400, wide[0])[:2] + w.score(D, z, S - MEAN, rng, 400, wide[1])[:2] + (explained(z, D.across(S)),))
        v, low, c, clow, e = np.array(L).T
        out.append(f"  {share:4.2f}  {own:3.1f}  {far[0]:3.1f}-{far[1]:3.1f}  {name:8s} {west:17.2f} {v.mean():+7.2f} {(low > 0).mean():8.0%} {(v <= SCORE).sum():15d} "
                   f"{c.mean():+14.2f} {(clow > 0).mean():8.0%} {(c <= CHANGES).sum():15d} {np.median(e):+11.0%} {(e <= EXPLAINED).mean():13.0%}")
    return "\n".join(out)


def habit(n=200):
    print(f"Made whales with a usual way to the west, {n} worlds in each line. as real: so strong that they lean west as much as the real ones, {WEST:+.2f}. "
          "Columns `or lower`: number of worlds as low as the real whales, for the explained part their share")
    print("water's share, own m/s, km, usual way     west m/s   score  above 0  -0.27 or lower   changes only  above 0  -0.18 or lower   explained  +4% or lower", flush=True)
    with Pool(4) as pool:
        for text in pool.imap(case, [(share, own, far, n) for share in (0, 0.1, 0.25, 0.5) for own in (0.3, 0.7) for far in ((0.7, 4.0), (2.0, 8.0))]):
            print(text, flush=True)


if __name__ == "__main__":
    lag()
    seasons()
    habit()
