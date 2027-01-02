"""python3 figure.py daylight.png"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import daylight as D

ink, soft, x = "#1f2328", "#59636e", np.arange(1.5, 24, 3)
fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
ax.axvspan(6, 18, color="#fff4d6", lw=0, zorder=0)
ax.axhline(0, color="#c5cbd1", lw=1, zorder=1)
for name, label, col, dx in (("Northeast Channel 2023 to 2025", "Entrance of the Gulf of Maine", "#257de0", -.12), ("Off Virginia to Florida", "Off Virginia to Florida", "#f47230", .12)):
    d = D.load(name)
    y = D.usual(d)
    ok = np.isfinite(y)
    _, g = np.unique([f"{u} {int(t // 168)}" for u, t in zip(d["unit"], d["t"])], return_inverse=True)
    b = (d["solar"] // 3).astype(int)
    N, M = np.zeros((g.max() + 1, 8)), np.zeros((g.max() + 1, 8))
    np.add.at(N, (g[ok], b[ok]), y[ok])
    np.add.at(M, (g[ok], b[ok]), 1)
    r = np.random.default_rng(0).integers(len(N), size=(4000, len(N)))
    v, ci = N.sum(0) / M.sum(0), np.percentile(N[r].sum(1) / M[r].sum(1), [2.5, 97.5], 0)
    v, ci = 100 * (np.exp(v) - 1), 100 * (np.exp(ci) - 1)
    print(name, " ".join(f"{h:.0f}h {a:+.1f}% ({l:+.1f} to {u:+.1f})" for h, a, l, u in zip(x - 1.5, v, *ci)))
    ax.vlines(x + dx, *ci, color=col, lw=1.5, alpha=.55, zorder=2)
    ax.plot(x + dx, v, color=col, lw=2, marker="o", ms=8, mec="white", mew=1.5, label=label, zorder=3)
ax.set_xticks([0, 6, 12, 18, 24], ["midnight", "6 h", "noon", "18 h", "midnight"], color=soft, fontsize=9.5)
ax.set_yticks([-10, -5, 0, 5, 10], ["-10%\nfaster clicks", "-5%", "usual", "+5%", "+10%\nslower clicks"], color=soft, fontsize=9)
ax.set_xlim(0, 24)
ax.set_xlabel("Solar time", color=soft, fontsize=9)
ax.set_ylabel("Interval between clicks\nagainst the usual at that recorder", color=soft, fontsize=9)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.legend(frameon=False, fontsize=9.5, labelcolor=ink, loc="upper center", ncols=2)
ax.set_ylim(-13, 13)
fig.tight_layout()
fig.savefig(sys.argv[1])
