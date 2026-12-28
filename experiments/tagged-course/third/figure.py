"""python3 figure.py DATA OUT.png        the score of each new whale with its companions when its clock is moved"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import third as T

INK, SOFT, COLOR = "#1f1f1e", "#73726c", {"sw15_061a": "#257de0", "sw15_090c": "#f47230"}
W = T.whales(sys.argv[1])
every = np.concatenate([v for pool in T.chance(W) for v in pool])
x = np.arange(-150, 151, 5)
fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
ax.axhline(every.mean(), color=SOFT, lw=1.2, ls=(0, (4, 3)))
ax.text(-148, every.mean() + 0.03, "whales of other days", color=SOFT, fontsize=9.5)
ax.axvline(0, color="#c9c8c0", lw=1)
for (new, companions), name, at in zip(T.NEW.items(), ("whale 5719, 2 March 2015", "whale 6058, 31 March 2015"), ((22, -0.42), (52, 0.60))):
    y = np.array([T.with_all(W, new, companions, m) for m in x])
    ax.plot(x, y, color=COLOR[new], lw=2)
    ax.plot(0, y[x == 0], "o", color=COLOR[new], ms=9, mec="white", mew=1.5, zorder=5)
    ax.plot([at[0] - 7, at[0] - 2], [at[1]] * 2, color=COLOR[new], lw=3, solid_capstyle="round")
    ax.text(at[0], at[1], name, color=INK, fontsize=10, va="center")
    print(new, dict(zip(x.tolist(), np.round(y, 2).tolist())))
ax.set_xlabel("Minutes by which the clock of the new whale is moved", color=INK)
ax.set_ylabel("Same way (+1) or opposite (-1)", color=INK)
ax.set_xlim(-150, 150)
ax.set_ylim(-0.8, 0.9)
ax.grid(axis="y", color="#e8e7e1", lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#c9c8c0")
ax.tick_params(colors=SOFT, length=0)
fig.tight_layout()
fig.savefig(sys.argv[2])
