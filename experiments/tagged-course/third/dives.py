"""Made after the score, to check three remarks of @solucas1 on #2868. python3 dives.py DATA

1. chance when the day of the stranger is drawn first and then the tag, since the pool has up to three tags of one day
2. each new whale alone against its own strangers
3. the common minutes of each dive: where the two whales point, and how alike they are"""
import sys
from itertools import permutations

import numpy as np

import third as T
from third import C, NEW

W, rng = T.whales(sys.argv[1]), np.random.default_rng(3)
real = {n: T.with_all(W, n, c, 0) for n, c in NEW.items()}
pools = []                                                   # for each new whale: day -> the scores of each of its tags at every shift
for new, companions in NEW.items():
    names, days = {W[c]["name"] for c in companions}, {}
    for k, w in W.items():
        if w["date"] != W[new]["date"] and w["name"] not in names:
            v = np.array([T.with_all(W, k, companions, m) for m in range(-700, 701)])
            if np.isfinite(v).any():
                days.setdefault(w["date"], []).append(v[np.isfinite(v)])
    pools.append(days)
pick = lambda x: x[rng.integers(len(x))]


def draw(pools, n=20000):
    keys = [list(p) for p in pools]
    return np.array([[pick(pick(p[pick(k)])) for p, k in zip(pools, keys)] for _ in range(n)])


D, both = draw(pools), np.mean(list(real.values()))
null = D.mean(1)
print(f"days in the two pools {[len(p) for p in pools]}, tags {[sum(map(len, p.values())) for p in pools]}")
print(f"day drawn first: score {both:+.3f}, chance {null.mean():+.3f}, 95% below {np.quantile(null, .95):+.3f}, p {np.mean(null >= both):.4f}")
p = []
for d in sorted(set(pools[0]) | set(pools[1])):
    x = draw([{k: v for k, v in q.items() if k != d} for q in pools]).mean(1)
    p.append(np.mean(x >= both))
print(f"without any one day: p {min(p):.4f} to {max(p):.4f}")
for (n, r), column, q in zip(real.items(), D.T, pools):
    tags = [v for d in q.values() for v in d]
    print(f"{n} alone: score {r:+.3f}, strangers as high in {np.mean(column >= r):.1%} (day first), {np.mean([pick(pick(tags)) >= r for _ in range(20000)]):.1%} (tag first)")

angle = lambda v: np.degrees(np.arctan2(*v.sum(0)[::-1]))
for n, companions in NEW.items():
    for c, s in companions.items():
        x, y = C.aligned(dict(W[n], start=0), dict(W[c], start=s))
        deep = np.isfinite(x[:, 0])
        dive = np.cumsum(np.r_[deep[0], deep[1:] & ~deep[:-1]])         # number of the dive of the new whale
        ok, M = deep & np.isfinite(y[:, 0]), []
        print(f"{n} with {c}: dives of {n} with minutes in common")
        for k in np.unique(dive[ok]):
            m = ok & (dive == k)
            part = (x[m] * y[m]).sum() / (np.hypot(*x[m].T) * np.hypot(*y[m].T)).sum()
            M.append((x[m].sum(0), y[m].sum(0)))
            print(f"   dive {k}: {m.sum():3d} minutes, {angle(x[m]):+5.0f} and {angle(y[m]):+5.0f} degrees, {part:+.2f}")
        # the courses of whole dives, the companion's dives in every other order
        f = lambda o: np.mean([np.cos(np.radians(angle(M[i][0][None]) - angle(M[j][1][None]))) for i, j in enumerate(o)])
        a = np.array([f(o) for o in permutations(range(len(M)))]) if len(M) < 9 else np.array([f(range(len(M)))] + [f(rng.permutation(len(M))) for _ in range(5000)])
        print(f"   whole dives {a[0]:+.2f}, the companion's dives in another order {a.mean():+.2f}, as high in {np.sum(a >= a[0] - 1e-9)} of {len(a)} orders")
