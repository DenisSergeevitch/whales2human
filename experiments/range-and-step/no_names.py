"""After a comment by @abarsegov on #1349: the change of range without using who made the clicks.

no_names.py D
All shared stretches, named or not, and either order of arrival. Grid of clocks finer than that of the scorer.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import range_and_step as r  # noqa: E402

m = r.m
clicks = m.read(sys.argv[1] + "/clall.txt")
(ta, za), (tb, zb) = clicks[m.TEST[0]], clicks[m.TEST[1]]
tb = tb + m.TEST[2]
found = m.bouts(ta, tb)
when, delay = np.array([np.median(x, 0) for x in found]).T
deep = np.array([np.nanmedian(np.abs(np.interp(x[:, 0], ta, za) - np.interp(x.sum(1), tb, zb))) for x in found])
block = np.r_[0, np.cumsum(np.diff(when) > 600)]
middle = (when.min() + when.max()) / 2
least = [np.inf, np.inf]
clocks = 0
for o in np.arange(-1, 1.0001, .002):
    p = np.arange(-50, 50.01, .5) * 1e-6
    travel = np.abs(delay[:, None] - o - p * (when[:, None] - middle))
    fit = (travel > np.maximum(0, deep[:, None] / r.SOUND - .02)).all(0)
    if not fit.any():
        continue
    clocks += fit.sum()
    away = np.sqrt(np.maximum((travel[:, fit] * r.SOUND) ** 2 - deep[:, None] ** 2, 0))
    each = np.array([np.median(away[block == k], 0) for k in range(block[-1] + 1)])
    least[0] = min(least[0], np.ptp(each, axis=0).min())
    least[1] = min(least[1], min(np.ptp(np.delete(each, k, 0), axis=0).min() for k in range(len(each))))
print(f"{len(when)} stretches in {block[-1] + 1} blocks, no names used: {clocks} clocks fit")
print(f"range changes by at least {least[0]:.0f} m over the day, {least[1]:.0f} m without any one block")
