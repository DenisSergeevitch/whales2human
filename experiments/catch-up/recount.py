"""Second program, no shared code: does B step towards the depth of A's last finished dive? recount.py DIR

Only the four companions of 27 March 2007 and the pair 4405883-4405910. For each step of B from dive to dive: the share of steps
that go to A's side, given where B's own mean lies; and rank correlation of step and way. Chance: A's dive replaced by one of
A's other dives of the same six hours, or of any time."""
import sys
import zipfile

import numpy as np
from scipy.stats import rankdata

f = np.load(sys.argv[1] + "/depth.npz")
GROUPS = [["4400837", "4405841", "4405843", "4405963"], ["4405883", "4405910"]]
LIMIT = {0: (1175021400, 1175212800), 1: (1175472000, 1176076800)}               # hours in which the groups were near each other


def table(w):
    t, z = f[w + "_t"], f[w + "_z"]
    down = z > 10
    a = np.flatnonzero(down[1:] & ~down[:-1]) + 1
    b = np.flatnonzero(~down[1:] & down[:-1]) + 1
    b = b[b > a[0]]
    out = []
    for i, j in zip(a, b):
        s = z[i:j]
        if s.max() > 200:
            out.append((t[i], t[j - 1], np.log(np.median(s[s > .8 * s.max()]))))
    return np.array(out)


rng, way, step, own, other, six = np.random.default_rng(3), [], [], [], [], []
for g, names in enumerate(GROUPS):
    D = {w: table(w) for w in names}
    lo, hi = LIMIT[g]
    for b in names:
        u = D[b]
        for j in range(3, len(u)):
            if not lo <= u[j, 0] <= hi or u[j, 0] - u[j - 1, 1] > 3600:
                continue
            c = [(D[a][D[a][:, 1] <= u[j, 0]][-1], a) for a in names if a != b and (D[a][:, 1] <= u[j, 0]).any()]
            c = [(v, a) for v, a in c if u[j, 0] - v[1] <= 3600]
            if not c:
                continue
            v, a = max(c, key=lambda x: x[0][1])                              # the companion that finished last
            way.append(v[2] - u[j - 1, 2]); step.append(u[j, 2] - u[j - 1, 2]); own.append(u[j - 3:j, 2].mean() - u[j - 1, 2])
            q = D[a][(abs(D[a][:, 1] - v[1]) <= 3 * 3600) & (D[a][:, 1] != v[1])]
            six.append(q[:, 2] - u[j - 1, 2] if len(q) else np.array([way[-1]]))
way, step, own = map(np.array, (way, step, own))


def partial(x):
    r = [rankdata(q) - (len(q) + 1) / 2 for q in (x, step, own)]
    a, b = (q - r[2] * (q @ r[2]) / (r[2] @ r[2]) for q in r[:2])
    return a @ b / np.sqrt((a @ a) * (b @ b))


r = partial(way)
null = np.array([partial(np.array([q[rng.integers(len(q))] for q in six])) for _ in range(1999)])
print(f"{len(way)} steps, rank correlation of the step with the way to the companion's last depth {r:+.3f}; with another of its dives within three hours {null.mean():+.3f} (to {np.percentile(null, 95):+.3f}), p {(1 + (null >= r).sum()) / 2000:.3f}")
