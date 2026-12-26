"""Checks made after the score. python3 after.py"""
import numpy as np

import together as T

d, kind_of = T.load(T.ENTRANCE)
p, q = T.sets(d)
kp, kq = T.kinds(p, kind_of), T.kinds(q, kind_of)
z = T.taken_out(d, p, np.log([(d["recording"] == r).sum() for r in d["recording"]]))
g = np.unique(T.A.weeks(d["station_day"]), return_inverse=True)[1]
G = g.max() + 1


def like(m, x, k):
    s = T.sums(d, z, x[m], k[m], g, G).sum(1)
    return s[0] / s[1]


print("Likeness of pairs within 1.5 h, 12 degrees apart, by their spacing")
for name, m in (("one spacing", kq == 1), ("surely two whales", kq == -1), ("in between", kq == 0), ("not both clear", np.isnan(kq))):
    print(f"  {name:20s} {like(m, q, kq):+.3f}  {m.sum()} pairs")
print("Likeness in one recording")
for name, m in (("both clear", np.isfinite(kp)), ("not both clear", np.isnan(kp))):
    print(f"  {name:20s} {like(m, p, kp):+.3f}  {m.sum()} pairs")
print("Pairs within the hour, by the time between")
lag = abs(d["hour"][q[:, 0]] - d["hour"][q[:, 1]])
for lo, hi in ((0, .5), (.5, .9), (.9, 1.51)):
    m = (lag > lo) & (lag <= hi)
    e = T.estimate(d, z, p, q[m], kp, kq[m])
    T.show(f"  {lo} to {hi:.1f} h, {m.sum()} pairs", e)
print("Whales heard twice counted in each season by itself, then one value")


def by_season(keep):
    season = np.array([min(int(x[-8:-4]), 2024) for x in d["station_day"]])
    S = [T.sums(d, z, p[season[p[:, 0]] == y], kp[season[p[:, 0]] == y], g, G)[:, keep].sum(1) for y in (2022, 2023, 2024)]
    H = [T.sums(d, z, q[season[q[:, 0]] == y], kq[season[q[:, 0]] == y], g, G)[:, keep].sum(1) for y in (2022, 2023, 2024)]
    f = [np.clip((h[2] / h[3] - s[2] / s[3]) / (1 - s[2] / s[3]), 0, .9) for s, h in zip(S, H)]
    n = sum(h[0] - x * T.OWN * h[1] for h, x in zip(H, f)) / sum(h[1] * (1 - x) for h, x in zip(H, f))
    return sum(s[0] for s in S) / sum(s[1] for s in S) - n


a = by_season(np.ones(G, bool))
L = np.array([by_season(np.arange(G) != k) for k in range(G)])
e = T.estimate(d, z, p, q, kp, kq)
h = T.student.ppf(.975, e[4] - 1) * np.sqrt((G - 1) / G * ((L - L.mean()) ** 2).sum())
print(f"  {a:+.3f} ({a - h:+.3f} to {a + h:+.3f})")
print("Weeks drawn at random instead of left out, 20,000 draws, four seeds")
S, H = T.sums(d, z, p, kp, g, G), T.sums(d, z, q, kq, g, G)
for seed in range(4):
    r = np.random.default_rng(seed).integers(G, size=(20000, G))
    s, t = S[:, r].sum(2), H[:, r].sum(2)
    c, b = s[2] / s[3], t[2] / t[3]
    f = np.clip((b - c) / (1 - c), 0, .9)
    v = s[0] / s[1] - (t[0] / t[1] - f * T.OWN) / (1 - f)
    print(f"  seed {seed}: {np.percentile(v, 2.5):+.3f} to {np.percentile(v, 97.5):+.3f}, above 0.12 in {np.mean(v > .12):.1%}")
