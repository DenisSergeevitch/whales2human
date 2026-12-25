"""figure.py TABLE.csv EXAMPLE.csv OUT.png

Above, the clearest minute: the pulses of two whales at the near and at the far hydrophones. Below, all cases of questions 1 and 2, close voices included."""
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = np.genfromtxt(sys.argv[1], delimiter=",", names=True, dtype=None, encoding=None)
clear = {f: (R["quality" + f] >= 2) & (R["voice" + f] > 5.75) for f in ("", "A", "B", "C")}
turn = lambda i, j: abs((R["way"][i] - R["way"][j] + 180) % 360 - 180)
heard = defaultdict(list)
for i in np.flatnonzero(R["share"] < .3):
    heard[R["site"][i], round(float(R["time"][i]))].append(i)
far, later = {"same": [], "other": []}, {"same": [], "other": []}
for (s, t), k in heard.items():
    for i in k:
        for j in k:
            if i == j:
                continue
            a, b = R["voice" + s][i], R["voice" + s][j]
            if clear[s][i] and clear[s][j] and turn(i, j) >= 3:
                for f in ("C", "AB".replace(s, "")):
                    if clear[f][i]:
                        far["same"].append((a, R["voice" + f][i]))
                        far["other"].append((b, R["voice" + f][i]))
            if clear[""][i] and clear[""][j] and turn(i, j) >= 5:
                for m in (m for d in (60, 120, 180) for m in heard.get((s, t + d), []) if clear[""][m] and turn(m, i) <= 2 and turn(m, j) >= 3):
                    later["same"].append((R["voice"][i], R["voice"][m]))
                    later["other"].append((R["voice"][j], R["voice"][m]))

ink, faint, line, grid, blue, grey, whales = "#191919", "#666666", "#d9d9d9", "#ececec", "#257de0", "#b5b5b5", ("#f47230", "#00b894")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": ink, "axes.edgecolor": line, "axes.labelcolor": faint, "xtick.color": faint, "ytick.color": faint})
fig, axes = plt.subplots(2, 2, figsize=(9.6, 8), dpi=130, height_ratios=(2.2, 5))

names, E = open(sys.argv[2]).readline().strip().split(","), np.genfromtxt(sys.argv[2], delimiter=",", skip_header=1).T
show = (E[0] >= 5.5) & (E[0] <= 9)
for ax, k, title in ((axes[0, 0], 1, "One minute, two whales, at the near hydrophones"), (axes[0, 1], 3, "The same clicks at the far hydrophones")):
    x, first = E[0][show], E[k][show].argmax() < E[k + 1][show].argmax()
    for c, color, left in zip((k, k + 1), whales, (first, not first)):
        y = E[c][show] / E[c][show].max()
        ax.plot(x, y, color=color, linewidth=2)
        ax.annotate(f"whale at {names[c].split()[1]}°\n{x[y.argmax()]:.2f} ms", (x[y.argmax()], 1), (-12 if left else 12, -2), textcoords="offset points", ha="right" if left else "left", va="top", fontsize=9, color=ink)
    ax.set(xlim=(5.5, 9), ylim=(0, 1.1), yticks=[], xlabel="time between pulses, ms")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.set_title(title, loc="left", fontsize=11, color=ink)

low, high = 5.65, 8.15
for ax, d, title, x, y in ((axes[1, 0], far, "All cases: near and far", "voice at the near hydrophones, ms", "voice at the far hydrophones, ms"),
                           (axes[1, 1], later, "All cases: one to three minutes later", "voice at first, ms", "voice later, from the same direction, ms")):
    ax.plot([low, high], [low, high], color=line, linewidth=1, zorder=1)
    for name, c, z, label in (("other", grey, 2, "against the other whale of that minute"), ("same", blue, 3, "against the whale it came from")):
        ax.scatter(*np.array(d[name]).reshape(-1, 2).T, s=13, color=c, alpha=.4, linewidth=0, zorder=z, label=label)
    beyond = np.sum(np.array(d["same"]).reshape(-1, 2).max(1) > high)
    ax.annotate(f"{len(d['same'])} cases, {beyond} beyond the edge", (0, 1), (6, -6), xycoords="axes fraction", textcoords="offset points", va="top", fontsize=8.5, color=faint, zorder=4)
    ax.set(xlim=(low, high), ylim=(low, high), aspect="equal", xlabel=x, ylabel=y)
    ax.set_title(title, loc="left", fontsize=11, color=ink)
    ax.grid(color=grid, linewidth=.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
h, l = axes[1, 0].get_legend_handles_labels()
for mark in fig.legend(h[::-1], l[::-1], loc="lower center", ncol=2, frameon=False, markerscale=2).legend_handles:
    mark.set_alpha(1)
fig.tight_layout(rect=(0, .04, 1, 1))
fig.savefig(sys.argv[3])
print(len(far["same"]), "cases near and far,", len(later["same"]), "cases later")
