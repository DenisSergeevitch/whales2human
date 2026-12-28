"""Both tests with every day alike, in the two ways used on the page. Asked for in review, after the score, no vote.   python3 alike.py"""
import numpy as np

import lead as L
import newcomer as N

LAGS = L.BANDS["1 to 3 min"]


def both(label, n, m, day, less=(0.0, 0.0), reps=4000):
    g = np.unique(day, return_inverse=True)[1]
    k = np.bincount(g)
    n, m = np.bincount(g, n) / k, np.bincount(g, m) / k                        # mean of the two sums for each day
    ok = m > 0
    n, m = n[ok], m[ok]
    b = np.random.default_rng(0).integers(len(n), size=(reps, len(n)))
    for less, (name, v, d) in zip(less, (("days added up, then divided", n.sum() / m.sum(), n[b].sum(1) / m[b].sum(1)), ("index of each day, then the mean", (n / m).mean(), (n / m)[b].mean(1)))):
        lo, hi = np.percentile(d, [2.5, 97.5])
        print(f"  {label:18s} {name:34s} {v - less:+.3f} ({lo - less:+.3f} to {hi - less:+.3f}), {len(n)} days")


def front(names, share=0.0, rng=None):
    R = []
    for name in names:
        d = L.load(name)
        p, ahead = L.pairs(d)
        k = abs(ahead) > L.AHEAD
        s = np.sign(ahead[k])
        if share:                                                              # as in the power of the plan: labels drawn, one in seven wrong
            s = rng.choice([-1.0, 1.0], len(s))
        n, m, use = L.terms(d["z"], p[k], np.where(rng.random(len(s)) < 1 / 7, -s, s) if share else s, LAGS, share, s)
        R.append((n, m, d["station_day"][p[k][:, 0]][use]))
    return map(np.concatenate, zip(*R))


names = L.SETS["test"]
print("Every day alike, 1 to 3 minutes")
both("front and rear", *front(names))
C = [N.cases(n) for n in names]
rng = np.random.default_rng(0)
R = []
for d, q in C:
    n, m, use = L.terms(d["z"], q, np.ones(len(q)), LAGS)
    R.append((n, m, d["station_day"][q[use, 0]]))
n, m, day = map(np.concatenate, zip(*R))


def chances():
    out = []
    for _ in range(N.DRAWS):
        a, b, k = N.index(C, LAGS, rng)
        g = np.unique(k, return_inverse=True)[1]
        c = np.bincount(g)
        a, b = np.bincount(g, a) / c, np.bincount(g, b) / c
        ok = b > 0
        out.append((a[ok].sum() / b[ok].sum(), (a[ok] / b[ok]).mean()))
    return np.mean(out, 0)


c = chances()
print(f"  partners of other days give the newcomer {c[0]:+.3f} and {c[1]:+.3f} in the two ways, taken off below:")
both("newcomer", n, m, day, c)
rng = np.random.default_rng(1)
for share in (0.10, 0.15):
    v = []
    for _ in range(100):
        a, b, k = front(names, share, rng)
        g = np.unique(k, return_inverse=True)[1]
        q = np.bincount(g)
        a, b = np.bincount(g, a) / q, np.bincount(g, b) / q
        ok = b > 0
        v.append((a[ok].sum() / b[ok].sum(), (a[ok] / b[ok]).mean()))
    print(f"  {share:.0%} taken over by the whale ahead, planted: {np.mean(v, 0)[0]:+.3f} and {np.mean(v, 0)[1]:+.3f}")
