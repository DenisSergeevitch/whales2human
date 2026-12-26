"""Second program, no shared code; two seas. recount.py GOC S06

Minutes per 100 m of each ascent, ranked within the whale. Compared: ascents that begin while a companion has started up or come up
in the last ten minutes, against the rest. The Gulf of California: the four whales of 27 March 2007 until 30 March, and the pair
4405883-4405910 until 8 April. Dominica: pairs of the same date. Chance: the companions' events are moved by 30 to 90 minutes."""
import glob
import sys

import numpy as np
from scipy.io import loadmat
from scipy.stats import rankdata

START = {"119a": 0, "119b": 1870.17, "061b": 0, "061c": 3833.84, "078a": 0, "078b": 1224.22, "078c": 2466.84, "090a": 0, "090b": 1449.72, "091a": 0, "091b": 2011.47, "133a": 0, "133b": 109.28}


def ascents(t, z):
    out, i, n = [], 0, len(z)
    up = np.flatnonzero((z[:-1] >= 10) & (z[1:] < 10)) + 1
    for e in up:
        a = e - 1
        while a > 0 and z[a] >= 10:
            a -= 1
        if a == 0 or z[a:e].max() < 200 or t[e] - t[a] > (e - a) + 5:
            continue
        k = e - 1 - np.argmax(z[a:e][::-1] >= .8 * z[a:e].max())
        out.append((t[k], t[e], (t[e] - t[k]) / z[k]))
    return np.array(out)


sea = {"Gulf of California": [], "Dominica": []}
f = np.load(sys.argv[1] + "/depth.npz")
for names, end in ((["4400837", "4405841", "4405843", "4405963"], 1175212800), (["4405883", "4405910"], 1175990400)):
    g = {}
    for w in names:
        t, z = f[w + "_t"], f[w + "_z"]
        k = t < end
        g[w] = ascents(t[k], z[k])
    sea["Gulf of California"].append(g)
for d in ("119", "061", "078", "090", "091", "133"):
    g = {}
    for k in START:
        if k[:3] == d:
            m = loadmat(glob.glob(f"{sys.argv[2]}/*{k}prh*.mat")[0], variable_names=["p", "fs"])
            h, p = float(m["fs"].item()), m["p"].ravel()
            n = 16346 if k == "078c" else int(len(p) / h) - 1
            s = np.arange(n)
            g[k] = ascents(s + START[k] + (11.23 * (s > 6432) if k == "091a" else 0), p[(s * h).astype(int)])
    sea["Dominica"].append(g)
rng = np.random.default_rng(9)
for name, groups in sea.items():
    def run(move):
        num = cnt = m = 0
        for g in groups:
            by = {w: rng.choice([-1, 1]) * rng.uniform(1800, 5400) if move else 0. for w in g}
            for w, u in g.items():
                if len(u) < 4:
                    continue
                r = rankdata(u[:, 2]) / len(u)
                ev = np.sort(np.concatenate([np.r_[v[:, 0], v[:, 1]] + by[o] for o, v in g.items() if o != w and len(v)] or [np.zeros(0)]))
                lo = max(min(v[0, 0] for o, v in g.items() if o != w and len(v)), u[0, 0])
                hi = min(max(v[-1, 1] for o, v in g.items() if o != w and len(v)), u[-1, 1])
                ok = (u[:, 0] >= lo) & (u[:, 0] <= hi)
                x = np.searchsorted(ev, u[:, 0], "right") - np.searchsorted(ev, u[:, 0] - 600) > 0
                x, r = x[ok].astype(float), r[ok]
                if len(x) > 2:
                    num += ((x - x.mean()) * r).sum(); cnt += ((x - x.mean()) ** 2).sum(); m += len(x)
        return num / max(cnt, 1e-9), m
    real, m = run(False)
    null = np.array([run(True)[0] for _ in range(1999)])
    print(f"{name}: {m} ascents; place of the ascent among the whale's own (0 fastest, 1 slowest) with a companion ahead, less without: {real:+.3f}, by chance {null.mean():+.3f} (from {np.percentile(null, 5):+.3f} to {np.percentile(null, 95):+.3f}), p for faster {(1 + (null <= real).sum()) / 2000:.3f}")
