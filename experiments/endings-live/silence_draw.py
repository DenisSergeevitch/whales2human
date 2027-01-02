"""The picture of the page, from words.csv. python3 silence_draw.py OUT.png"""
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from silence_count import HERE, SEAS, read

W = [r for r in read(HERE / "words.csv") if r["kind"] == "table"]; S = (100, 125, 150, 175, 200, 250, 300); INK, SOFT, BLUE, ORANGE, AQUA = "#191919", "#666666", "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.edgecolor": "#cccccc", "xtick.color": SOFT, "ytick.color": SOFT}); fig, A = plt.subplots(1, 2, figsize=(11, 4.9), sharey=True)
for ax, (sea, name) in zip(A, SEAS.items()):
    Q = [r for r in W if r["sea"] == sea]; L = {s: np.array([int(r[f"left_{s}"]) for r in Q]) for s in S}; w = np.array([int(r["w01_left"]) for r in Q if r["w01_left"] != ""]); right = [100 * np.mean(L[s] <= 2) for s in S]; over = [100 * np.mean(L[s] == 0) for s in S]; v = 100 * np.mean(w <= 2)
    ax.plot(S, right, color=BLUE, lw=2, marker="o", ms=8, mec="white"); ax.plot(S, over, color=AQUA, lw=2, marker="s", ms=8, mec="white"); ax.axhline(v, color=ORANGE, lw=2)
    ax.annotate(f"{right[4]:.0f}", (200, right[4]), (0, 9), textcoords="offset points", ha="center", weight="bold"); ax.annotate(f"{int(over[4] + .5)}", (200, over[4]), (0, -19), textcoords="offset points", ha="center", weight="bold"); ax.text(312, v - 1, f"{v:.0f}", va="top", ha="right", weight="bold")
    ax.set_title(f"{name}\nW01 speaks in {len(w):,} of {len(Q):,} rows, silence in all", loc="left", fontsize=11, color=INK); ax.set_xlabel("Silence waited for after the last click, ms", color=SOFT); ax.set_xticks(S[::2] + (250,)); ax.set_ylim(30, 100); ax.set_xlim(90, 315); ax.grid(axis="y", color="#eeeeee"); ax.set_axisbelow(True)
    for e in ("top", "right", "left"): ax.spines[e].set_visible(False)
A[0].set_ylabel("Of 100 words", color=SOFT)
H = [plt.Line2D([], [], color=BLUE, marker="o", lw=2, ms=8), plt.Line2D([], [], color=AQUA, marker="s", lw=2, ms=8), plt.Line2D([], [], color=ORANGE, lw=2)]
fig.legend(H, ["silence: right, at most two more clicks came", "silence: the row was over already", "W01 as published: right, in the rows where it speaks"], loc="lower center", ncol=3, frameon=False, fontsize=10); fig.tight_layout(rect=(0, .07, 1, 1)); fig.savefig(sys.argv[1], dpi=150)
