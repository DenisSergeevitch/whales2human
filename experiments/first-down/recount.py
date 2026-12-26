"""Second program, no shared code. recount.py GOC   (needs depth.npz made by the first program)

|log depth of B's new dive - log depth of the dive in which A is hunting when B goes down|, less the same with the dives of A just
before and just after that one (whole dives, no regression). Below zero: B is nearer to where A is now. Chance: the sign of this
difference is dealt out by blocks of six hours. Groups: 27 March 2007 until 30 March, and 4405883-4405910 until 8 April."""
import itertools
import sys

import numpy as np

f = np.load(sys.argv[1] + "/depth.npz")


def table(w, end):
    t, z = f[w + "_t"], f[w + "_z"]
    t, z = t[t < end], z[t < end]
    up = np.flatnonzero(z < 10)
    k = np.flatnonzero(np.diff(up) > 120)
    out = []
    for a, b in zip(up[k], up[k + 1]):
        top = z[a:b].max()
        if top >= 200:
            q = np.flatnonzero(z[a:b] >= .8 * top)
            out.append((t[a], t[a + q[0]], t[a + q[-1]], np.log(np.median(z[a:b][q]))))
    return np.array(out)


rng = np.random.default_rng(2)
rows = []
for names, end in ((["4400837", "4405841", "4405843", "4405963"], 1175212800), (["4405883", "4405910"], 1175990400)):
    D = {w: table(w, end) for w in names}
    for b, a in itertools.permutations(names, 2):
        u, v = D[b], D[a]
        for T, _, _, h in u:
            i = np.searchsorted(v[:, 0], T) - 1
            if 0 < i < len(v) - 1 and v[i, 1] + 60 <= T <= v[i, 2]:
                rows.append((T // 21600 + 1e6 * names.index(a) + 1e7 * names.index(b) + 1e8 * len(names), abs(h - v[i, 3]) - (abs(h - v[i - 1, 3]) + abs(h - v[i + 1, 3])) / 2, a + "-" + b))
k, d = np.array([r[0] for r in rows]), np.array([r[1] for r in rows])
u, g = np.unique(k, return_inverse=True)
s = np.bincount(g, d)
null = (rng.choice([-1, 1], (9999, len(u))) @ s) / len(d)
print(f"{len(d)} dives, {len(u)} blocks: B is nearer to A's present dive than to A's dives before and after by {-d.mean():+.3f} (log depth; chance to {np.percentile(null, 95):+.3f}), p {(1 + (null <= d.mean()).sum()) / 10000:.3f}; in {(d < 0).mean():.0%} of dives")
