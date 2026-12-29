"""The picture of the page from the two outputs: python3 picture.py softer.png. Needs matplotlib"""

import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
TEXT = (HERE / "score.txt").read_text().split("SECOND READING")[0] + (HERE / "after.txt").read_text() + (HERE / "echoes.txt").read_text().split("higher")[0]
LINE = re.compile(r"^  (.+?): ([+-][\d.]+) dB \(([+-][\d.]+) to ([+-][\d.]+)\), (\d+) tracks", re.M)
FOUND = {m[1]: (float(m[2]), float(m[3]), float(m[4]), int(m[5])) for m in LINE.finditer(TEXT)}
m = re.search(r"other half minutes of the track: ([+-][\d.]+) dB, 95% of 1,000 draws ([+-][\d.]+) to ([+-][\d.]+)", TEXT)
FOUND["control"] = float(m[1]), float(m[2]), float(m[3]), None
FOUND["tags"] = *(v * 0.6931 for v in (3.5568, 1.4702, 5.8417)), None  # P1 of #2963, there for each unit of the natural logarithm
ROWS = [
    ("", [("all", "All within 10° of the horizon"), ("control", "Control: 1,000 shifts inside the tracks"), ("tags", "Tags off Norway (#2963, undecided)")]),
    ("By place", [(k, k) for k in ("Entrance of the Gulf of Maine", "Blake Escarpment", "Virginia Canyons", "Savannah Deep", "Wilmington", "Cape Hatteras", "Jacksonville")]),
    ("By size of the whale", [("large whales, pulses of 5 ms or more", "12 m or longer"), ("smaller whales, pulses under 5 ms", "smaller")]),
    ("Higher than 10° above the horizon", [("whales more than 10 degrees above the horizon", "all"), ("all places, higher, 200 m deep or more", "200 m deep or more *"), ("all places, higher, shallower", "shallower *")]),
    ("Within 10° again", [("its echo off the surface", "echo off the surface *")]),
]
LOW, HIGH = -2.6, 5
COLOUR = {"control": "#8a8a8a", "tags": "#b35c00"}

plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(9.6, 8.4))
y, ticks, names = 0, [], []
for title, rows in ROWS:
    if title:
        y += 0.5
        ax.text(LOW - 0.23, y, title, ha="right", va="center", fontweight="bold", transform=ax.transData)
        y += 1
    for key, name in rows:
        value, a, b, n = FOUND[key]
        colour = COLOUR.get(key, "#0b5c8c")
        ax.plot([max(a, LOW), min(b, HIGH)], [y, y], color=colour, lw=2.4, solid_capstyle="butt")
        for end, edge, mark in ((a, LOW, "<"), (b, HIGH, ">")):
            if not LOW <= end <= HIGH:
                ax.plot(edge, y, mark, color=colour, ms=8, clip_on=False)
        ax.plot(value, y, "o", color=colour, ms=10 if key == "all" else 7)
        ticks.append(y)
        names.append(name + (f"  ({n:,})" if n else ""))
        y += 1
ax.axvline(0, color="#444", lw=1.2, zorder=0)
ax.text(0, -0.9, "no change", ha="center", va="bottom", fontsize=11.5, color="#444")
ax.set_yticks(ticks, names)
ax.set_ylim(y - 0.4, -0.8)
ax.set_xlim(LOW - 0.15, HIGH + 0.15)
ax.tick_params(axis="y", length=0)
ax.set_xlabel("dB louder when the time between clicks doubles")
[ax.spines[s].set_visible(False) for s in ("top", "right", "left")]
fig.savefig(sys.argv[1], dpi=110, bbox_inches="tight", facecolor="white", metadata={"Software": None})
