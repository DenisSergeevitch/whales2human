"""codas_figure.py TABLES FOLDER OUT.png        TABLES and FOLDER as for codas_after.py

Left, every case of the test: the coda against the earlier call of its own whale and against the other whale's. Right, how often each sign is right."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import codas  # noqa: E402
import codas_after  # noqa: E402

cases = codas_after.cases_of(codas_after.clear_runs(Path(sys.argv[1]), Path(sys.argv[2]), codas.TEST))
where = np.array([m["field"] for *_, m in cases])
far = {"spacing": lambda a, m: abs(a["v"] - m["v"]), "time": lambda a, m: m["t"] - a["t"], "spectrum": lambda a, m: np.linalg.norm(a["bands"] - m["bands"]),
       "tempo": lambda a, m: abs(a["tempo"] - m["tempo"]), "loudness": lambda a, m: abs(a["db"] - m["db"])}
right = {n: np.array([np.sign(round(f(j, m) - f(i, m), 6)) for i, j, m in cases]) for n, f in far.items()}

ink, faint, line, grid, blue, grey = "#191919", "#666666", "#d9d9d9", "#ececec", "#257de0", "#8f8f8f"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": ink, "axes.edgecolor": line, "axes.labelcolor": faint, "xtick.color": faint, "ytick.color": faint})
fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 4.9), dpi=130)
a.plot([2, 6.5], [2, 6.5], color=line, linewidth=1, zorder=1)
for k, mark, color, z, label in ((1, "s", grey, 2, "earlier call of the other whale"), (0, "o", blue, 3, "earlier call from its own direction")):
    a.scatter([c[k]["v"] for c in cases], [c[2]["v"] for c in cases], s=34, marker=mark, color=color, alpha=.85, edgecolor="white", linewidth=.8, zorder=z, label=label)
a.set(xlim=(2, 6.5), ylim=(2, 6.5), aspect="equal", xlabel="spacing in the earlier call, ms", ylabel="spacing in the coda, ms")
a.set_title(f"Codas off Hawaii, {len(cases)} cases on {len(set(where))} encounters", loc="left", fontsize=11, color=ink)
h, l = a.get_legend_handles_labels()
a.legend(h[::-1], l[::-1], loc="upper left", frameon=False, fontsize=9, handletextpad=.2)
a.grid(color=grid, linewidth=.8)

names = {"spacing": "spacing of the pulses", "time": "last readable caller", "spectrum": "spectrum of the click", "tempo": "tempo", "loudness": "loudness"}
for y, (n, label) in enumerate(names.items()):
    x = right[n]
    low, high = codas.limits(x > 0, x != 0, where, np.random.default_rng(1))
    share, color = (x > 0).sum() / (x != 0).sum(), blue if n == "spacing" else grey
    b.plot([100 * low, 100 * high], [y, y], color=color, linewidth=2, solid_capstyle="round")
    b.plot(100 * share, y, "o", color=color, markersize=9, markeredgecolor="white")
    b.annotate(f"{label}  {(x > 0).sum()} of {(x != 0).sum()}", (100 * share, y), (0, 9), textcoords="offset points", ha="center", fontsize=9, color=ink)
b.axvline(50, color=line, linewidth=1, zorder=0)
b.annotate("chance", (50, 4.45), (4, 0), textcoords="offset points", fontsize=8.5, color=faint)
b.set(xlim=(0, 105), ylim=(4.7, -.6), yticks=[], xlabel="names the right whale, % (lines: 95% limits)")
b.set_title("Who made the coda? Five signs", loc="left", fontsize=11, color=ink)
for ax in (a, b):
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
b.spines["left"].set_visible(False)
fig.tight_layout(w_pad=3)
fig.savefig(sys.argv[3])
