"""Draws three-rows.png: three quick rows as bar codes. python3 figure.py CLALL.txt S01.csv   Needs NumPy and Pillow.
No bar is a click of one whale: each gap is the middle one of many rows at that place in the row."""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

import compare

UP, W, LEFT, RIGHT, ROW, TOP, END = 3, 1400, 330, 40, 118, 92, 2.6      # finer drawing; pixels; seconds
INK, SOFT, GRID = "#191919", "#5f5f5f", "#e2e2e2"
middle = lambda rows, k: float(np.median([g[k] for g in rows if len(g) > k]))

R = list(compare.heard())
gulf = [r["g"] for r in R if r["sea"] == "gulf" and r["n"] > 60]
hunt = [r["g"] for r in compare.hunts(sys.argv[1]) if r["n"] > 100]
calls = [1e3 * np.array(g) for _, g, _ in compare.closing.calls("dominica", pathlib.Path(sys.argv[2])) if len(g) >= 16]
long = int(np.median([len(g) for g in calls]))
rows = [("A call off Dominica", "about one pace, slow at the end", [middle(calls, k) for k in range(long - 8)] + [float(np.median([g[-8 + k] for g in calls])) for k in range(8)], "#5b5b5b", ""),
        ("A long row in the Gulf", "about one pace", [middle(gulf, k) for k in range(52)], "#d9601a", "we have not|read the end"),
        ("A hunt", "quicker and quicker", [middle(hunt, k) for k in range(92)], "#1f6fd0", "the row|goes on")]
print(f"{len(calls)} calls off Dominica of 17 clicks and more, {len(gulf)} rows of the Gulf of more than 60 clicks, {len(hunt)} hunting rows of more than 100")

H = TOP + 3 * ROW + 74
im = Image.new("RGB", (W * UP, H * UP), "white")
d = ImageDraw.Draw(im)
X = lambda s: LEFT + s / END * (W - LEFT - RIGHT)
text = lambda x, y, s, size=17, fill=INK, anchor="lm": d.text((x * UP, y * UP), s, fill=fill, font_size=size * UP, anchor=anchor)
text(20, 34, "Three ways to click fast", 26)
text(20, 66, "Each bar is a click. The gaps are the middle ones of many rows, not those of one whale", 15, SOFT)
for s in (0, .5, 1, 1.5, 2, 2.5):
    d.line([(X(s) * UP, TOP * UP), (X(s) * UP, (TOP + 3 * ROW) * UP)], fill=GRID, width=UP)
    text(X(s), TOP + 3 * ROW + 20, f"{s:g} s", 15, SOFT, "mm")
for i, (name, note, gaps, color, tail) in enumerate(rows):
    y, t = TOP + i * ROW + ROW / 2, np.r_[0, np.cumsum(gaps)] / 1e3
    t = t[t <= END - (.34 if tail else .02)]
    text(20, y - 12, name, 20)
    text(20, y + 14, note, 15, SOFT)
    for q in t:
        d.rounded_rectangle([(X(q) - 1.5) * UP, (y - 30) * UP, (X(q) + 1.5) * UP, (y + 30) * UP], radius=1.5 * UP, fill=color)
    for k, line in enumerate(tail.split("|") if tail else ()):
        text(X(t[-1]) + 14, y - 10 + 20 * k, line, 14, SOFT)
im.resize((W, H), Image.LANCZOS).save(compare.HERE / "three-rows.png", optimize=True)
