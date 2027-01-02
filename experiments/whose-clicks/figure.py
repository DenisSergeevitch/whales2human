"""Rows found against rows passed at the two closed places: python3 figure.py closed.csv.gz ways.json whose.png"""

import json
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import whose

rows, ways = whose.Told(sys.argv[1]), json.loads(pathlib.Path(sys.argv[2]).read_text())
NAMES = {"HAT": "Hatteras", "BLE": "Blake Escarpment"}
DRAWN = {"network": ("#0b6e99", "-", "network"), "spectrum, fading and pulses": ("#b3541e", "--", "regression on spectrum, fading and pulses")}
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
figure, axes = plt.subplots(1, 2, figsize=(9.6, 4.7), sharey=True)
for axis, place in zip(axes, whose.VOTE, strict=True):
    use = ~rows.like & (rows.place == place)
    good, bad = use & rows.sperm, use & ~rows.sperm
    for way, (colour, style, name) in DRAWN.items():
        v, limit = rows[way], ways[way]["limit"]
        steps = np.sort(v[use])[::-1]
        finds, passes = (np.searchsorted(np.sort(-v[k]), -steps, "right") / k.sum() for k in (good, bad))
        axis.plot(100 * passes, 100 * finds, style, color=colour, lw=2, label=name if place == "HAT" else None)
        axis.plot(100 * (v[bad] > limit).mean(), 100 * (v[good] > limit).mean(), "o", color=colour, ms=9)
    clear = rows["clear"] > 0
    axis.plot(100 * clear[bad].mean(), 100 * clear[good].mean(), "s", color="#222222", ms=9, label="pulse test" if place == "HAT" else None)
    axis.set(title=NAMES[place], xlim=(-1, 41), ylim=(0, 101))
    axis.grid(color="#dddddd", lw=0.6)
axes[0].set_ylabel("finds: % of rows from where a sperm whale was")
axes[0].plot([], [], "o", color="#777777", ms=9, label="limit set at other places, before")
axes[0].legend(loc="lower right", frameon=False, fontsize=10)
figure.supxlabel("passes: % of rows from recordings with no sperm whale known for three days", fontsize=11)
figure.tight_layout()
figure.savefig(sys.argv[3], dpi=110)
