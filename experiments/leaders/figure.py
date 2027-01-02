"""python3 figure.py leaders.png    the numbers are read from test.txt, design.txt, third.txt and third-design.txt"""
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ink, soft, blue = "#1f2328", "#59636e", "#257de0"
N = r"([+-][\d.]+)"
pace = [float(x) for x in re.search(rf"front and rear\s+{N} \({N} to {N}\)", (HERE / "test.txt").read_text()).groups()]
dive = [float(x) for x in re.search(rf"three seasons\n  rear copies front\s+{N} \({N} to {N}\)", (HERE / "third.txt").read_text()).groups()]
seen = {float(a): float(b) for a, b in re.findall(r"1 to 3 min  ([\d.]+): ([+-][\d.]+)", (HERE / "design.txt").read_text())}
half = float(re.search(rf"three seasons.*?\n  0\.5: {N}", (HERE / "third-design.txt").read_text(), re.S).group(1))
fig, axes = plt.subplots(2, 1, figsize=(8, 4.6), dpi=200)
for ax, title, v, marks, lim in ((axes[0], "Click pace, 1 to 3 minutes later", pace, ((-seen[.3], "30%"), (-seen[.15], "15%")), .3),
                                 (axes[1], "Dive, up or down, about 3 minutes later", dive, ((half, "half"),), .6)):
    ax.set_title(title, loc="left", color=ink, fontsize=11, fontweight="bold")
    ax.axvline(0, color="#c5cbd1", lw=1, zorder=1)
    ax.hlines(0, v[1], v[2], color=blue, lw=3, zorder=2)
    ax.plot(v[0], 0, "o", ms=11, mfc=blue, mec="white", mew=1.5, zorder=3)
    ax.text(v[0], .32, f"{v[0]:+.2f}".replace("-0.00", "0.00"), ha="center", color=ink, fontsize=11)
    for x, lab in marks:
        for s in (-1, 1):
            ax.plot([s * x] * 2, [-.35, .35], color=soft, lw=1.2, ls=(0, (3, 2)), zorder=1)
            ax.text(s * x, .45, lab, ha="center", color=soft, fontsize=9)
    ax.set(xlim=(-lim, lim), ylim=(-.6, .8), yticks=[], xticks=[])
    ax.text(-lim, -.55, "the whale ahead repeats the one behind", color=soft, fontsize=9, va="center")
    ax.text(lim, -.55, "the whale behind repeats the one ahead", color=soft, fontsize=9, va="center", ha="right")
    for s in ax.spines.values():
        s.set_visible(False)
fig.text(.01, .01, "Bar: 95% interval. Dashed: where the point would lie if one whale took over so much of the other.", color=soft, fontsize=8.5)
fig.tight_layout(rect=(0, .04, 1, 1), h_pad=2)
fig.savefig(sys.argv[1])
