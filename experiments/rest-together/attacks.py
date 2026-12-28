"""Attempts to undo the score, all chosen after it. python attacks.py DIR"""
import sys

import numpy as np

import rest_together as r

D, G = r.tags.load(sys.argv[1]), r.tracks.load(sys.argv[1] + "/gps.csv")
R, P = r.company(sys.argv[1])
rng = np.random.default_rng(9)
N = sum(len(p["x"]) + len(p["y"]) for p in P)
BREAK = 3600                                                        # a series of rests ends when the next begins more than this after the last one's end


def series(v):
    cut = np.flatnonzero(v[1:, 0] - v[:-1, 1] > BREAK) + 1
    return np.split(v, cut)


def reorder(v, rng):
    """the start of every series stays; its rests and the pauses between them each come in another order"""
    out = []
    for s in series(v):
        size, gap = rng.permutation(s[:, 1] - s[:, 0]), rng.permutation(s[1:, 0] - s[:-1, 1])
        out.append(s[0, 0] + np.r_[0, np.cumsum(size[:-1] + gap)])
    return np.concatenate(out)


print("series of rests, starts in hours UTC since 27 March 2007 00:00")
for k in sorted({p[c] for p in P for c in "ab"}):
    print(f"  {k}:", " | ".join(" ".join(f"{(a - 1174953600) / 3600:.2f}" for a in s[:, 0]) for s in series(R[k]) if s[0, 0] < 1175212800))
WIN = (30, 60, 120)
real = {w: sum(r.hits(p, 0, w) for p in P) for w in WIN}
null = {w: [] for w in WIN}
for _ in range(9999):
    n = dict.fromkeys(WIN, 0)
    for p in P:
        a, b = R[p["a"]], R[p["b"]]
        y, inside = reorder(b, rng), np.isin(b[:, 0], p["y"])      # the same places in the row of rests count as company
        u, v = np.abs(p["x"][:, None] - y).min(1), np.abs(y[inside][:, None] - a[:, 0]).min(1)
        for w in WIN:
            n[w] += (u <= w).sum() + (v <= w).sum()
    for w in WIN:
        null[w].append(n[w])
for w in WIN:
    q = np.array(null[w])
    print(f"starts of the series kept, rests and pauses within them reordered, {w} s: {real[w]} against {q.mean():.1f} (95% to {np.percentile(q, 95):.0f}), p {(1 + (q >= real[w]).sum()) / 10000:.4f}")
real = real[r.MAIN]
first = lambda v: np.array([s[0, 0] for s in series(v)])
Q = [{**p, "x": p["x"][~np.isin(p["x"], first(R[p["a"]]))], "y": p["y"][~np.isin(p["y"], first(R[p["b"]]))]} for p in P]
v = r.test(Q, rng)
print(f"without the first rest of each series: {v[0]} of {sum(len(p['x']) + len(p['y']) for p in Q)}, chance {v[1].mean():.1f}, p {v[2]:.4f}")
for lo, hi in ((180, 1200), (1200, 3600), (3600, 7200)):
    r.SLIDE = (lo, hi)
    v = r.test(P, rng)
    print(f"chance moves of {lo // 60} to {hi // 60} min: {v[0]} against {v[1].mean():.1f}, p {v[2]:.4f}")
r.SLIDE = (600, 2400)
for name, val in (("TOP", 3), ("TOP", 6), ("DEEP", 40), ("DEEP", 100), ("LEAST", 360), ("LEAST", 600), ("NEAR", 2), ("NEAR", 20)):
    old = getattr(r, name)
    setattr(r, name, val)
    _, q = r.company(sys.argv[1])
    v = r.test(q, rng)
    print(f"{name} {val} for {old}: {v[0]} of {sum(len(p['x']) + len(p['y']) for p in q)} in {len(q)} pairs, chance {v[1].mean():.1f}, p {v[2]:.4f}")
    setattr(r, name, old)

print("strangers: a series of a whale of another date is laid on a series of one of these, both beginning within 5 minutes")
trio = {k: [s for s in series(R[k]) if len(s) >= 4] for k in sorted({p[c] for p in P for c in "ab"})}
other = [s for k in R if k not in trio for s in series(R[k]) if len(s) >= 4]
hit, share, close = 0, [], []
for _ in range(1000):
    q = []
    for k in trio:                                                  # three pairs, as in the real group
        s = trio[k][rng.integers(len(trio[k]))]
        o = other[rng.integers(len(other))]
        y = o[:, 0] - o[0, 0] + s[0, 0] + rng.uniform(-300, 300)
        x = s[:, 0]
        end = min(x[-1], y[-1]) + 600
        q.append({"x": x[x <= end], "y": y[y <= end], "allx": x, "ally": y})
    v = r.test(q, rng, 199)
    hit += v[2] <= .05
    m = sum(len(p["x"]) + len(p["y"]) for p in q)
    share.append(v[0] / m)
    close.append(sum(r.hits(p, 0, 30) for p in q) / m)
print(f"  they pass .05 in {hit / 1000:.0%} of 1000 made-up groups; {np.mean(share):.0%} of rests within 2 min, companions {real / N:.0%}; as many or more in {np.mean(np.array(share) >= real / N):.1%}")
k = sum(r.hits(p, 0, 30) for p in P) / N
print(f"  within 30 s: strangers {np.mean(close):.0%}, companions {k:.0%}; as many or more in {np.mean(np.array(close) >= k):.1%}")

print("the same score for dives below 200 m of the same pairs, same hours")
deep = {k: r.tags.dives(*D[k])[:, 0] for k in trio}
q = []
for p in P:
    lo, hi = max(D[p["a"]][0][0], D[p["b"]][0][0]) + 2400, min(D[p["a"]][0][-1], D[p["b"]][0][-1]) - 2400
    x, y = (deep[p[c]][(deep[p[c]] >= lo) & (deep[p[c]] <= hi)] for c in "ab")
    x, y = x[r.apart(G[p["a"]], G[p["b"]], x) <= 5], y[r.apart(G[p["a"]], G[p["b"]], y) <= 5]
    q.append({"x": x, "y": y, "allx": deep[p["a"]], "ally": deep[p["b"]]})
v = r.test(q, rng)
n = sum(len(p["x"]) + len(p["y"]) for p in q)
print(f"  {v[0]} of {n} ({v[0] / n:.0%}), chance {v[1].mean():.1f}, p {v[2]:.4f}")

print("ends: of rests that begin within 2 min of each other, how far apart do they end?")
d = []
for p in P:
    A, B = R[p["a"]], R[p["b"]]
    for a in A[np.isin(A[:, 0], p["x"])]:
        j = np.abs(B[:, 0] - a[0]).argmin()
        if abs(B[j, 0] - a[0]) <= r.MAIN:
            d.append((round(B[j, 0] - a[0]), round(B[j, 1] - a[1]), round(a[1] - a[0]), round(B[j, 1] - B[j, 0])))
for x in d:
    print("   start %+d s, end %+d s, under %d and %d s" % x)
