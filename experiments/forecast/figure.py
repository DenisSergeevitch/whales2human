"""python3 figure.py forecast.png    the numbers are read from corrected/test.txt"""
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ink, soft, blue, orange = "#1f2328", "#59636e", "#257de0", "#d9730d"
N = r"\s+([+-][\d.]+)% \(([+-][\d.]+) to ([+-][\d.]+)\)"
text = (HERE / "corrected/test.txt").read_text()
part = {k: text[text.index(k):] for k in ("DEPTH", "SIDEWAYS SPEED", "CLICK PACE", "SPEED UP OR DOWN")}
name = {"DEPTH": "Depth", "SIDEWAYS SPEED": "Sideways speed", "CLICK PACE": "Click pace", "SPEED UP OR DOWN": "Speed up or down"}
fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
ax.axvline(0, color="#c5cbd1", lw=1, zorder=1)
for y, (k, t) in enumerate(part.items()):
    for dy, who, colour, mark in ((-.16, "another whale", blue, "o"), (.16, "its own", orange, "s")):
        v, lo, hi = (float(x) for x in re.search(rf"\n  {who}{N}", t).groups())
        ax.hlines(y + dy, lo, hi, color=colour, lw=2.5, zorder=2)
        ax.plot(v, y + dy, mark, ms=9, mfc=colour, mec="white", mew=1.5, zorder=3)
        ax.text(101 if who == "its own" else 101, y + dy, f"{v:+.0f}%" if abs(v) >= 10 else f"{v:+.1f}%", va="center", ha="right", color=ink, fontsize=10)
        if y == 0:
            ax.text(hi + 2 if dy < 0 else lo - 2, y + dy, "another whale's clicks" if dy < 0 else "the whale's own last two minutes", va="center", ha="left" if dy < 0 else "right", color=soft, fontsize=9.5)
ax.set(ylim=(3.6, -.6), xlim=(-10, 101), yticks=range(4), xticks=[0, 25, 50, 75])
ax.set_yticklabels(name.values(), color=ink, fontsize=10.5)
ax.set_xticklabels(["0", "25%", "50%", "75%"], color=soft)
ax.set_xlabel("Part of the forecast error that goes. 0 is naming what is usual there", color=soft, fontsize=9.5, loc="left")
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
fig.tight_layout()
fig.savefig(sys.argv[1])
