"""Third look, the planned quantity in separate code; chance from whales of other dates. recount_same.py S06 [--all]"""
import sys

import numpy as np
from scipy.io import loadmat

START = {"14_119a": 0, "14_119b": 1870.17, "15_061b": 0, "15_061c": 3833.84, "15_078a": 0, "15_078b": 1224.22, "15_078c": 2466.84, "15_090a": 0,
         "15_090b": 1449.72, "15_091a": 0, "15_091b": 2011.47, "16_133a": 0, "16_133b": 109.28}
if "--all" not in sys.argv:
    del START["14_119b"], START["16_133b"]
W, course = 600, {}
for k, d in START.items():
    m = loadmat(f"{sys.argv[1]}/sw{k}prh{13 if k == '16_133b' else 10}.mat", squeeze_me=True, variable_names=["fs", "pitch", "head"])
    z = np.nan_to_num(np.cos(m["pitch"]) * np.exp(1j * m["head"]))
    t = np.arange(len(z)) / float(m["fs"])
    t = t + (11.23 * (t > 6432) if k == "15_091a" else 0) + d
    if k == "15_078c":
        z, t = z[t < 16346 + d], t[t < 16346 + d]
    s = np.r_[0, np.cumsum(z)]
    g = np.arange(0, 60000, 300)
    at = lambda q: s[np.searchsorted(t, q)]
    ok = (g - 3 * W >= t[0]) & (g + W <= t[-1])
    u = lambda q: q / np.maximum(abs(q), 1e-9)
    course[k] = np.where(ok, [u(at(g + W) - at(g)), u(at(g) - at(g - W)), u(at(g) - at(g - 3 * W))], np.nan)
Y = np.concatenate([c[:, np.isfinite(c[0])] for c in course.values()], 1)
G = np.array([[(p * q.conj()).real.sum() for q in Y[1:]] for p in Y[1:]])
b = np.linalg.solve(G, [(Y[0] * p.conj()).real.sum() for p in Y[1:]])
N = {k: c[0] - b[0] * c[1] - b[1] * c[2] for k, c in course.items()}


def score(todo):
    a = np.concatenate([N[p] for p, _, _ in todo])
    c = np.concatenate([np.roll(np.r_[N[q], np.full(200, np.nan)], r)[:200] for _, q, r in todo])
    ok = np.isfinite(a) & np.isfinite(c)
    a, c = a[ok], c[ok]
    return (a * c.conj()).real.sum() / np.sqrt((abs(a) ** 2).sum() * (abs(c) ** 2).sum()), len(a)


names, rng = list(N), np.random.default_rng(9)
real = [(p, q, 0) for i, p in enumerate(names) for q in names[i + 1:] if p[:6] == q[:6]]
r, n = score(real)
null = []
for _ in range(4999):
    s = []
    for p, q, _ in real:
        other = [x for x in names if x[:6] != p[:6]]
        s.append((p, other[rng.integers(len(other))], int(rng.integers(0, 25))))
    null.append(score(s)[0])
null = np.array(null)
print(f"{len(real)} pairs, {n} moments, weights {b.round(2)}: agreement {r:+.3f}; whales of other dates {null.mean():+.3f} (to {np.percentile(null, 95):+.3f}), p {(1 + (null >= r).sum()) / 5000:.4f}")
