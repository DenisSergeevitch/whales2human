#!/usr/bin/env python3
"""python3 draw.py OUT.png DominicaCodas.csv"""
import sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from tables import groups
from turn import turn
G = groups(sys.argv[2]); INK, SOFT, BLUE = "#0b0b0b", "#52514e", "#2a78d6"
fig, ax = plt.subplots(figsize=(9, 5.6), dpi=200); T = []
for y, k in enumerate(("Gulf of Mexico", "Ladd Seamount", "Pacific Islands", "Dominica, clan EC1", "Blake Escarpment", "Dominica, clan EC2")):
    V = np.array([x[5] for x in G[k] if x[4] == 6]); g = np.median(V / np.median(V, 1)[:, None], 0); t = np.r_[0, np.cumsum(g)]
    ax.plot(t, [-y] * 6, "-", color="#c9c8c2", lw=1.5, zorder=1); ax.scatter(t, [-y] * 6, s=60, color=BLUE, zorder=2)
    for a, b in zip((t[1:] + t[:-1]) / 2, g): ax.text(a, .14 - y, f"{100 * b:.0f}", ha="center", fontsize=9, color=SOFT)
    T.append(f"{k}\n{len(V)} codas"); ax.text(6.2, -y, f"{100 * np.mean([turn(v) for v in V]):.0f} of 100", va="center", fontsize=11.5, color=INK)
ax.text(6.2, .62, "quicken, then slow", fontsize=9, va="center", color=SOFT); ax.set_yticks(-np.arange(6), T, fontsize=9); ax.set_xticks([]); ax.set_xlim(-.2, 7.4); ax.set_ylim(-5.4, .85); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("A typical coda of six clicks at each place. Numbers: each gap in percent of the middle gap of its coda", fontsize=10, loc="left"); fig.tight_layout(); fig.savefig(sys.argv[1])
