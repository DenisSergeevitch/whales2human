"""What makes the slope in seas without a link, and does it depend on the choices of the plan? Chosen after the score.   python3 after.py"""
from multiprocessing import Pool

import numpy as np

import sea as S

BEST = S.SEAS[0]
CASES = [("the closest sea", {}), ("nothing shared", dict(shared=0.0)), ("whales of a recording share 0.7", dict(shared=0.7)), ("no stray clicks", dict(stray=0.0)), ("30% of the clicks lost", dict(lost=0.3)), ("40% of the clicks lost", dict(lost=0.4)), ("whales slower than the trains found", dict(slower=0.3)),
         ("worst together: 20% stray, 20% lost, share 0.7", dict(stray=0.2, lost=0.2, shared=0.7)), ("the same and slower", dict(stray=0.2, lost=0.2, shared=0.7, slower=0.3)),
         ("20% stray, 25% lost", dict(stray=0.2, lost=0.25)), ("20% stray, 25% lost, share 0.7 and slower", dict(stray=0.2, lost=0.25, shared=0.7, slower=0.3))]
N = 12


def line(F, company, f, y):
    """slope of y on company within deployments, recordings weighing alike, %"""
    x, u, w = np.log2(1 + company)[f], F["rec"][f], 1 / np.bincount(f)[f]
    s = np.maximum(np.bincount(u, w), 1e-9)
    x, y = (v - (np.bincount(u, w * v) / s)[u] for v in (x, y))
    return 100 * np.expm1((w * x * y).sum() / (w * x * x).sum())


def one(a):
    n, o = a
    truth = []
    F, f, T = S.sea((200 + n, dict(BEST, **o)), truth)
    who, pace = np.array([i for i, _ in truth]), np.log([p for _, p in truth])
    m = (T[:, 4] < 0.045) & (T[:, 3] < 1.2) & ~F["near"][f]
    ok = ~F["near"][who] & (pace < np.log(1.2))
    put = np.zeros(len(F["hour"]))                         # whales put into the recordings around
    c = np.bincount(who, minlength=len(put))
    for u in np.unique(F["rec"]):
        k = np.flatnonzero(F["rec"] == u)
        d = abs(F["hour"][k][:, None] - F["hour"][k])
        put[k] = ((d >= S.NEAR[0]) & (d <= S.NEAR[1])) @ c[k]
    found = S.company(F, f, T)
    err = np.array([abs(T[j, 3] / np.exp(pace[a]) - 1).min() for j, a in ((j, S_[f[j]]) for S_ in [np.split(np.arange(len(who)), np.cumsum(c)[:-1])] for j in np.flatnonzero(m))])
    y, g = np.log(T[m, 3]), f[m]
    far = np.mean(abs(np.log(S.yields(F, f, T)[:, :4] / S.yields(*S.real())[:, :4])))
    return [S.slope(F, f, T), line(F, put, who[ok], pace[ok]), line(F, found, who[ok], pace[ok]), line(F, put, g, y), np.mean(err > 0.1), line(F, found, g[err <= 0.05], y[err <= 0.05]), far, S.likeness(F, f, T)]


if __name__ == "__main__":
    with Pool(S.JOBS) as P:
        V = np.array(P.map(one, [(n, o) for _, o in CASES for n in range(N)], chunksize=1)).reshape(len(CASES), N, -1)
    v, d = S.slope(*S.real(), reps=S.REPS)
    print(f"The real slope is {v:+.2f}. Its upper end passes 0 when the seas make {np.percentile(d, 97.5):+.2f} or more")
    print(f"Seas in which the pace has no link with company, mean of {N} (standard error), % for each doubling")
    for (name, _), v in zip(CASES, V):
        m, e = v.mean(0), v.std(0, ddof=1) / np.sqrt(N)
        print(f"{name}: as counted {m[0]:+.2f} ({e[0]:.2f}), distance from the real trains {m[6]:.3f}, likeness hours apart {m[7]:+.2f}")
        print(f"   true paces on whales put in {m[1]:+.2f} ({e[1]:.2f}) | true paces on trains counted {m[2]:+.2f} ({e[2]:.2f}) | paces found on whales put in {m[3]:+.2f} ({e[3]:.2f})")
        print(f"   trains off by over 10% from every whale in the recording {m[4]:.0%}; only trains within 5% of a whale, as counted {m[5]:+.2f} ({e[5]:.2f})", flush=True)
