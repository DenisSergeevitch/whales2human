"""After the score, no vote. python3 after.py table.csv.gz > after.txt

Where does AMAR384 stand as seen from AMAR705, which kept still, before and from 5 November? And how far can whales be for S to be known?"""
import sys

import numpy as np

import scale as A

T = A.Table(sys.argv[1])


def seen(f):
    """AMAR384 from AMAR705 in metres, along the zero of the bearings of AMAR705 and across it"""
    q = np.arctan2(-f.x[1], -f.x[0]) - np.radians(f.x[3])
    b = np.hypot(*f.x[:2])
    return np.array([b * np.cos(q), b * np.sin(q)])


def both(how):
    out = []
    for keep in (~T.late, T.late):
        P = A.some(T, keep)
        f = A.fit(P, P.w, how)
        rng, n, d = np.random.default_rng(0), P.pair.max() + 1, []
        for _ in range(300):
            g = A.fit(P, P.w * np.bincount(rng.integers(n, size=n), minlength=n)[P.pair], how, f.x)
            d.append(seen(g))
        out.append((seen(f), np.array(d), f))
    return out


a, b = both("bearings and far")
for name, (x, d, f) in zip(("until 4 November", "from 5 November"), (a, b)):
    print(f"{name:18s} AMAR384 lies {np.hypot(*x):.0f} m from AMAR705 at bearing {np.degrees(np.arctan2(x[1], x[0])) % 360:.0f} in the frame of AMAR705, S {f.x[4]:.2f}")
m, d = b[0] - a[0], b[1] - a[1]
print(f"moved by {np.hypot(*m):.0f} m, pairs of recordings drawn again: {np.percentile(np.hypot(*d.T), 2.5):.0f} to {np.percentile(np.hypot(*d.T), 97.5):.0f}; along {m[0]:+.0f} ({np.percentile(d[:, 0], 2.5):+.0f} to {np.percentile(d[:, 0], 97.5):+.0f}), across {m[1]:+.0f} ({np.percentile(d[:, 1], 2.5):+.0f} to {np.percentile(d[:, 1], 97.5):+.0f})")


def pulled(p, W):
    """how much the two bearings of a window differ because of the whale's distance: seen, and expected if the echoes are right. One fit for all distances"""
    far = p.copy()
    far[4] = 1e6                                                                      # a whale so far away has none
    near = p.copy()
    near[4] = 1.0
    zero, one = A.model(far, T)[0], A.model(near, T)[0]
    return A.turn(T.a2 - zero), A.turn(one - zero)


BINS = ((0, 1600), (1600, 2400), (2400, 3200), (3200, 4000), (4000, 5000), (5000, np.inf))       # the last had ended at 9,999 m by mistake and missed five windows
f, rng, n = A.fit(T, T.w, A.HOW), np.random.default_rng(2), T.pair.max() + 1
kept = []
for k in range(301):
    W = T.w if not k else T.w * np.bincount(rng.integers(n, size=n), minlength=n)[T.pair]
    p = f.x if not k else A.fit(T, W, A.HOW, f.x).x
    y, x = pulled(p, W)
    kept.append([(W * x * y)[c].sum() / max((W * x * x)[c].sum(), 1e-9) for c in ((T.r1 >= lo) & (T.r1 < hi) for lo, hi in BINS)])
y, x = pulled(f.x, T.w)
print("one fit for all, then by distance: parallax seen over parallax expected, 1 if the echoes are right, less if the whales are farther")
for (lo, hi), g in zip(BINS, np.array(kept).T):
    c = (T.r1 >= lo) & (T.r1 < hi)
    print(f"{lo} m and more" if hi == np.inf else f"{lo} to {hi} m", end="")
    print(f": {c.sum()} windows of {len(set(T.whale[c]))} tracks, expected {np.median(abs(x[c])):.1f} degrees in the middle, seen over expected {g[0]:.2f} ({np.percentile(g[1:], 2.5):.2f} to {np.percentile(g[1:], 97.5):.2f})")
