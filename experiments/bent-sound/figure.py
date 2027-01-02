"""python3 figure.py escarpment.csv bent-sound.png          the depth of one whale against the depth and against the echo error of the others in its recording"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                                                  # noqa: E402
import numpy as np                                                                               # noqa: E402

from after import residual                                                                       # noqa: E402
from bent import WATER, Bent, load, paths                                                        # noqa: E402

INK, SOFT, GRID, BLUE = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6"
W = Bent(load(sys.argv[1]), dict(ble=paths(WATER["ble"])))
a, x, c = np.radians(W.a), W.r / 1e3, (W.z - np.median(W.z)) / 100
A = np.column_stack([*[(W.dep == q) * 1.0 for q in dict.fromkeys(W.dep)], x, x ** 2, np.cos(a), np.sin(a)])
z, m = residual(W.z, A), residual(W.m, np.column_stack([A, c, c * x, c * x ** 2, c ** 2]))
near = np.zeros((len(z), 3))                                                   # sums over the others at least 15 degrees away: depth, misfit, number
for i, j in ((W.i, W.j), (W.j, W.i)):
    np.add.at(near, i, np.column_stack([z[j], m[j], np.ones(len(j))]))
k = near[:, 2] > 0
others, day, z = near[k, :2] / near[k, 2:], np.unique(W.day[k], return_inverse=True)[1], z[k]
rng = np.random.default_rng(0)
draws = [np.concatenate([np.flatnonzero(day == q) for q in rng.integers(day.max() + 1, size=day.max() + 1)]) for _ in range(500)]
fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.4), sharey=True, dpi=200)
for ax, v, label, title in ((axes[0], others[:, 0], "Mean depth of the other whales, m from the usual, deeper \u2192", "Where the others hunt deep, a whale hunts deep"),
                            (axes[1], others[:, 1], "Echo error of the others, degrees from the usual, more bend \u2192", "Where the water bends the sound more, little changes")):
    cut = np.quantile(v, np.linspace(0, 1, 9))
    part = np.clip(np.searchsorted(cut, v, side="right") - 1, 0, 7)
    mean = lambda d: np.bincount(part[d], z[d], 8) / np.maximum(np.bincount(part[d], minlength=8), 1)          # noqa: E731, B023
    lo, hi = np.percentile([mean(d) for d in draws], [2.5, 97.5], axis=0)
    at = np.bincount(part, v, 8) / np.bincount(part, minlength=8)
    ax.axhline(0, color=GRID, lw=1, zorder=0)
    ax.vlines(at, lo, hi, color=BLUE, lw=2, alpha=0.45)
    ax.plot(at, mean(np.arange(len(z))), "o", color=BLUE, ms=8, mec="white", mew=1.5)
    ax.set_xlabel(label, color=SOFT)
    ax.set_title(title, loc="left", fontsize=11, color=INK)
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(colors=SOFT, length=0)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].set_ylabel("Depth of one whale, m from the usual, deeper \u2192", color=SOFT)
fig.text(0.01, 0.01, f"Blake Escarpment, {len(z):,} whales on {day.max() + 1} days in eight groups of equal size, 95% from days drawn again. Depths and errors less what is usual at the distance.", fontsize=8, color=SOFT)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(sys.argv[2])
