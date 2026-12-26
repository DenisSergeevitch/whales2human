"""Second program, no shared code: signed turns. python recount.py S06

Every ten minutes (or the seconds given), not overlapping: by how many degrees does a whale change its course from the ten minutes before to the ten after?
Agreement: mean cosine of the difference between the two whales' changes, and mean product of their sines. Chance: the
second whale's list of courses moved by three or more places round its own record, all combinations drawn 4,999 times."""
import sys

import numpy as np
from scipy.io import loadmat

PAIRS = [("sw15_061b", "sw15_061c", 3833.84), ("sw15_078a", "sw15_078b", 1224.22), ("sw15_078a", "sw15_078c", 2466.84),
         ("sw15_078b", "sw15_078c", 1242.62), ("sw15_090a", "sw15_090b", 1449.72), ("sw15_091a", "sw15_091b", 2011.47)]
if "--all" in sys.argv:                                                          # with the two broken compasses, as in the plan
    PAIRS = [("sw14_119a", "sw14_119b", 1870.17), *PAIRS, ("sw16_133a", "sw16_133b", 109.28)]
CELL = float(next((a for a in sys.argv if a.isdigit()), 600))


def courses(tag, begin):
    """course in each cell of ten minutes on the first whale's clock, NaN where the record does not fill it"""
    m = loadmat(f"{sys.argv[1]}/{tag}prh{'13' if tag == 'sw16_133b' else '10'}.mat", squeeze_me=True, variable_names=["fs", "pitch", "head"])
    fs, z = float(m["fs"]), np.cos(m["pitch"]) * np.exp(1j * m["head"])
    t = np.arange(len(z)) / fs
    if tag == "sw15_091a":
        t[t > 6432] += 11.23
    if tag == "sw15_078c":
        z, t = z[t < 16346], t[t < 16346]
    good = np.isfinite(z)
    k = np.floor((t[good] + begin) / CELL).astype(int)
    n, s = np.bincount(k, minlength=400), np.bincount(k, z[good].real, 400) + 1j * np.bincount(k, z[good].imag, 400)
    return np.where(n > .98 * CELL * fs, np.angle(s), np.nan)


rng, real, null, cells = np.random.default_rng(5), [], [], []
for a, b, d in PAIRS:
    x, y = np.diff(courses(a, 0)), np.diff(courses(b, d))
    keep = np.flatnonzero(np.isfinite(y))
    y = y[keep]
    hit = [(i, j) for j, i in enumerate(keep) if np.isfinite(x[i])]
    i, j = np.array(hit).T
    f = lambda q: np.r_[np.cos(x[i] - y[(j + q) % len(y)]).sum(), (np.sin(x[i]) * np.sin(y[(j + q) % len(y)])).sum()]
    real.append(f(0)); cells.append(len(i))
    moved = np.array([f(q) for q in range(3, len(y) - 2)])
    null.append(moved[rng.integers(0, len(moved), 4999)])
    print(f"{a}-{b[-1]}: {len(i)} cells, cosine {f(0)[0] / len(i):+.2f} against {moved[:, 0].mean() / len(i):+.2f}, sines {f(0)[1] / len(i):+.2f} against {moved[:, 1].mean() / len(i):+.2f}")
r, n = sum(real) / sum(cells), sum(null) / sum(cells)
for k, name in enumerate(("cosine of the difference", "product of the sines")):
    print(f"all: {sum(cells)} cells, {name} {r[k]:+.3f}, by chance {n[:, k].mean():+.3f} (to {np.percentile(n[:, k], 95):+.3f}), p {(1 + (n[:, k] >= r[k]).sum()) / 5000:.4f}")
