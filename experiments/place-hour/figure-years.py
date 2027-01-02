"""python3 figure-years.py    way-of-the-place.png from score-years.txt and after-years.txt. Needs matplotlib"""
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK, SOFT, GRID, BLUE, GREY = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6", "#8d8c86"
NUM = r"([+-]\d\.\d+), widened ([+-]\d\.\d+) to ([+-]\d\.\d+)"
test, after = open("score-years.txt").read(), open("after-years.txt").read()


def find(text, start):
    return [float(q) for q in re.search(re.escape(start) + r".*?" + NUM, text, re.S).groups()]


rows = [("Same recording, two whales", find(test, "whales of one recording"), BLUE)]
rows += [(name, find(after, key), BLUE) for name, key in (("Up to half an hour apart", "0.1 to 0.5 hours apart"), ("0.5 to 1.5 hours apart", "0.5 to 1.5 hours apart"), ("1.5 to 4 hours apart", "1.5 to 4 hours apart"), ("4 to 12 hours apart", "4 to 12 hours apart"))]
rows += [("Another year, same hour of the day (planned)", find(test, "these strangers"), GREY)]
rows += [("Another year, same half-day tide", find(after, "half a day, moon"), GREY), ("Another year, same daily tide", find(after, "a day, 23.9345 h"), GREY)]
fig, ax = plt.subplots(figsize=(9, 4.2), dpi=200)
for y in (0, 0.1, 0.2, 0.3):
    ax.axvline(y, color=INK if y == 0 else GRID, lw=1 if y == 0 else 0.8, zorder=0)
for k, (name, (v, lo, hi), color) in enumerate(rows):
    y = -k - (0.6 if color == GREY else 0)
    ax.plot([lo, hi], [y, y], color=color, lw=2, solid_capstyle="round")
    ax.plot(v, y, "o", ms=8, color=color, mec="white", mew=1.5)
    ax.text(-0.145, y, name, ha="right", va="center", color=INK, fontsize=10)
    ax.text(0.345, y, f"{v:+.2f}".replace("-0.00", "0.00").replace("+0.00", "0.00"), ha="left", va="center", color=INK, fontsize=10)
ax.text(-0.145, 1.0, "WHALES OF ONE STAY", ha="right", color=SOFT, fontsize=8)
ax.text(-0.145, -4.95, "WHALES OF DIFFERENT YEARS", ha="right", color=SOFT, fontsize=8)
ax.set(xlim=(-0.13, 0.34), ylim=(-8.2, 1.3), yticks=[], xticks=[0, 0.1, 0.2, 0.3])
ax.set_xticklabels(["0\nno relation", "0.1", "0.2", "0.3"], color=SOFT, fontsize=9)
ax.tick_params(length=0)
for q in ax.spines.values():
    q.set_visible(False)
ax.set_xlabel("velocity in common, m²/s² per axis", color=SOFT, fontsize=9)
fig.suptitle("Whales of one stay go one way for some hours. Whales of other years do not go that way", x=0.02, ha="left", color=INK, fontsize=12, fontweight="bold")
fig.subplots_adjust(left=0.37, right=0.93, top=0.89, bottom=0.14)
fig.savefig("way-of-the-place.png", facecolor="white")
