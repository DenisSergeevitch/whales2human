"""python3 figure.py      ten-km.png from clocks.csv and the numbers of after.txt, ../../discoveries/pace-of-the-hour.md and pace-hours-apart.md"""
import csv
import re
from datetime import datetime, timedelta

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.dates as mdates                                  # noqa: E402
import matplotlib.pyplot as plt                                    # noqa: E402

BLUE, GREY, INK, SOFT = "#257de0", "#b5b5b5", "#191919", "#666666"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#cccccc"})
text = open("after.txt").read()


def row(name):
    return [float(v) for v in re.search(re.escape(name) + r": ([+-][\d.]+), runs drawn again ([+-][\d.]+) to ([+-][\d.]+)", text).groups()]


rows = [("One place, at once", row("two whales at the canyon at once")), ("10 km apart, same moment", row("10 km apart, same moment")),
        ("10 km apart, same hour", row("10 km apart, same hour")), ("31 to 120 km apart, same hour", [0.01, -0.02, 0.05])]
fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={"width_ratios": [1, 1.05], "wspace": 0.42})
for k, (name, (v, lo, hi)) in enumerate(rows):
    y = len(rows) - k
    a.plot([lo, hi], [y, y], color=BLUE, lw=2, solid_capstyle="round")
    a.plot(v, y, "o", color=BLUE, ms=9, mec="white", mew=1.5)
    a.text(-0.2, y + 0.24, name, va="bottom", color=INK, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
    a.text(1.02, y, f"{v:+.2f}", va="center", color=INK)
a.axvline(0, color="#999999", lw=1, zorder=0)
a.set(xlim=(-0.2, 1.0), ylim=(0.5, len(rows) + 0.75), yticks=[], xticks=[0, 0.25, 0.5, 0.75, 1])
a.set_xticklabels(["0\nstrangers", "0.25", "0.5", "0.75", "1\nsame pace"])
a.set_title("How alike is the click pace of two whales?", loc="left", fontsize=12, color=INK, pad=12)
R = list(csv.DictReader(open("clocks.csv")))
day = [datetime(2018, 5, 22, 14, 40) + timedelta(days=float(r["day"])) for r in R]
for near, color, name in (("0", GREY, "elsewhere"), ("1", BLUE, "within 8 s of the line")):
    k = [i for i, r in enumerate(R) if r["near"] == near]
    b.plot([day[i] for i in k], [float(R[i]["delay"]) for i in k], "o", color=color, ms=6, mec="white", mew=0.8, label=f"{len(k)} {name}")
d = np.array([0, 125])
b.plot([datetime(2018, 5, 22, 14, 40) + timedelta(days=float(x)) for x in d], 45 - 0.64 * d, color=INK, lw=1, zorder=0)
b.set(ylim=(-130, 130), ylabel="canyon later than S6, seconds")
b.xaxis.set_major_locator(mdates.MonthLocator())
b.xaxis.set_major_formatter(mdates.DateFormatter("1 %b"))
b.set_title("The same clicks at both recorders tie their clocks", loc="left", fontsize=12, color=INK, pad=12)
b.legend(frameon=False, loc="lower left", labelcolor=INK, handletextpad=0.2)
for x in (a, b):
    x.spines[["top", "right"]].set_visible(False)
a.spines["left"].set_visible(False)
fig.savefig("ten-km.png", dpi=150, bbox_inches="tight", facecolor="white")
