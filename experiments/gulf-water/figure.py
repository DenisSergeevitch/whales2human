"""python3 figure.py gulf-water.png    from north-predict.txt, north-score.txt and both.txt, needs matplotlib"""
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, SOFT, GRID, BLUE, ORANGE = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6", "#eb6834"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID})

fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.5), gridspec_kw=dict(width_ratios=(1, 1.25), wspace=0.28))

part = open("north-predict.txt").read().split("GoMOFS, 100 to 200 m, sense the other one")[1]
said = re.findall(r"(20\d\d) \w+: NORTH AT ([+-]\d+) .*?within (\d+) degrees", part)[:3]
ships = re.findall(r"(20\d\d): .*?ships ([+-]\d+)", open("north-score.txt").read())[:3]
for i, ((year, north, wide), (same, ship)) in enumerate(zip(said, ships)):
    assert year == same
    m, w, s = int(north) % 360, int(wide), int(ship) % 360
    a.plot([m - w, m + w], [i, i], color=BLUE, lw=2, solid_capstyle="round", zorder=2)
    a.plot(m, i, "o", ms=9, color=BLUE, mec="white", mew=2, zorder=3, label="foretold from the whales, 95%" if i == 0 else None)
    a.plot(s, i, "D", ms=8, color=ORANGE, mec="white", mew=1.5, zorder=4, label="heard from ships later" if i == 0 else None)
a.set(yticks=range(3), yticklabels=[x[0] for x in said], ylim=(2.6, -0.9), xlim=(0, 360), xticks=range(0, 361, 90), xlabel="bearing at which true north lies, degrees")
a.set_title("At the entrance: whales told where north is", loc="left", fontsize=11, color=INK)
a.legend(loc="upper left", frameon=False, fontsize=9)

text = open("both.txt").read()
real = {k: float(v) for k, v in re.findall(r"(entrance|inside) ([+-][\d.]+), \d+ pairs", text)}
part = text.split("mean of 100 to 200 m")[1].split("water of the model")[0]
speed = [float(x) for x in re.findall(r"whales swim ([\d.]+) m/s", part)]
for k, colour in (("entrance", ORANGE), ("inside", BLUE)):
    v = np.array([[float(y) for y in x] for x in re.findall(k + r" .*?alike ([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\)", part)])
    assert len(v) == len(speed)
    b.fill_between(speed, v[:, 1], v[:, 2], color=colour, alpha=0.13, lw=0)
    b.plot(speed, v[:, 0], color=colour, lw=2, label=f"{k}, water alone")
    b.axhline(real[k], color=colour, lw=1.5, ls=(0, (5, 3)))
    b.text(1.5, real[k] + 0.012, f"{k}, real whales {real[k] + 1e-9:+.2f}", ha="right", va="bottom", color=INK, fontsize=9)
b.set(xlim=(0.3, 1.5), ylim=(-0.17, 0.62), xlabel="speed of the whales through the water, m/s (assumed)", ylabel="likeness of two whales heard together")
b.set_title("Water that explains the entrance leaves the inside unexplained", loc="left", fontsize=11, color=INK)
b.legend(loc="upper right", frameon=False, fontsize=9)
for x in (a, b):
    x.grid(axis="x" if x is a else "y", color=GRID, lw=0.8)
    x.set_axisbelow(True)
    x.tick_params(length=0)
    for s in ("top", "right", "left"):
        x.spines[s].set_visible(False)
fig.savefig(sys.argv[1], dpi=170, bbox_inches="tight", facecolor="white")
