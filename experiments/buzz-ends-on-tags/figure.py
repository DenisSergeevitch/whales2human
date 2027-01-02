"""Draws whales.png: how many of its buzzes each whale ends steadily, against the long calls. From counts.csv and dots.csv, needs Pillow.
Usage: python3 figure.py"""
import csv
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent.absolute()
UP, W, LEFT, RIGHT, ROW = 3, 1500, 330, 60, 34                          # finer drawing; pixels
INK, SOFT, GRID, BUZZ, CALL, OLD, BAND = "#191919", "#5f5f5f", "#e2e2e2", "#1f6fd0", "#d9601a", "#9a9a9a", "#fbeadf"
MEAN, LOW, HIGH = 81, 67, 94                                            # the long calls of the plan: mean and range

rows = lambda name: list(csv.DictReader(open(HERE / name)))
new = [r for r in rows("counts.csv") if r["vote"] == "yes"]
dots = rows("dots.csv")
share = lambda r, what: 100 * int(r[what]) / int(r["finished"])
SEAS = ["Norway 2019", "New Zealand 2013", "Azores 2021", "Mediterranean 2003"]

lines = [("head", "Long calls"), ("strip", "one dot for each of 15 dates", "calls", CALL), ("space",)]
lines += [("head", "Hunting buzzes of the 13 new whales")]
for sea in SEAS:
    for i, r in enumerate(sorted((r for r in new if r["place"] == sea), key=lambda r: share(r, "steady"))):
        lines.append(("whale", r, sea if i == 0 else ""))
lines += [("space",), ("head", "Hunting buzzes read before, one dot for each whale"), ("strip", "9 whales off Norway, 2005 to 2017", "Norway 2005 to 2017", OLD), ("strip", "19 whales off Dominica", "Dominica", OLD), ("strip", "1 whale off the Azores, list checked", "Azores 2017", OLD)]

top = 128
tall = {"head": ROW, "strip": 50, "whale": 27, "space": 14}
H = top + sum(tall[x[0]] for x in lines) + 122
im = Image.new("RGB", (W * UP, H * UP), "white")
d = ImageDraw.Draw(im)
text = lambda x, y, s, size=17, fill=INK, anchor="lm": d.text((x * UP, y * UP), s, fill=fill, font_size=size * UP, anchor=anchor)
X = lambda v: LEFT + v / 100 * (W - LEFT - RIGHT)


def dot(x, y, r, fill, line=None):
    d.ellipse([(x - r) * UP, (y - r) * UP, (x + r) * UP, (y + r) * UP], fill=fill, outline=line, width=2 * UP if line else 0)


text(20, 30, "How often does a whale end a long call or a hunting buzz steadily?", 26)
y = 72
dot(28, y, 6, BUZZ)
text(42, y, "steady ends, as the list stands", 17, SOFT)
dot(318, y, 6, "white", BUZZ)
text(332, y, "with one mistake of the list forgiven", 17, SOFT)
d.rectangle([660 * UP, (y - 9) * UP, 684 * UP, (y + 9) * UP], fill=BAND)
d.line([(672 * UP, (y - 9) * UP), (672 * UP, (y + 9) * UP)], fill=CALL, width=2 * UP)
text(694, y, "mean of the long calls, 81%, and its range, 67% to 94%", 17, SOFT)
bottom = H - 102
d.rectangle([X(LOW) * UP, top * UP, X(HIGH) * UP, bottom * UP], fill=BAND)
for v in range(0, 101, 20):
    d.line([(X(v) * UP, top * UP), (X(v) * UP, bottom * UP)], fill=GRID, width=UP)
    text(X(v), bottom + 16, f"{v}%", 16, SOFT, "mm")
d.line([(X(MEAN) * UP, top * UP), (X(MEAN) * UP, bottom * UP)], fill=CALL, width=2 * UP)
y = top
for x in lines:
    h = tall[x[0]]
    m = y + h / 2
    if x[0] == "head":
        text(20, m + 2, x[1], 18)
    if x[0] == "strip":
        text(20, m, x[1], 16, SOFT)
        seen = []
        for r in dots:
            if r["group"] == x[2]:
                v = share(r, "steady")
                near = sum(abs(v - q) < 1.2 for q in seen)               # dots that would hide each other stand one above the other
                seen.append(v)
                dot(X(v), m + (0, -11, 11, -22, 22)[min(near, 4)], 6, x[3], "white")
    if x[0] == "whale":
        r, a, b = x[1], share(x[1], "steady"), share(x[1], "forgiven")
        text(20, m, x[2], 16, SOFT)
        text(LEFT - 16, m, r["whale"], 16, INK, "rm")
        d.line([(X(a) * UP, m * UP), (X(b) * UP, m * UP)], fill=BUZZ, width=2 * UP)
        dot(X(b), m, 6, "white", BUZZ)
        dot(X(a), m, 6, BUZZ)
    y += h
text(20, H - 48, "Steady: each of the last four gaps between clicks is longer than the one before. All 13 new whales lie below the mean of the calls, and 12 still do with one mistake forgiven.", 16, SOFT)
text(20, H - 22, "But two kinds of mistakes in the click lists are not ruled out as the reason.", 16)
im.resize((W, H), Image.LANCZOS).quantize(128).save(HERE / "whales.png", optimize=True)
print("drawn:", len(new), "new whales,", len(dots), "other dots,", W, "x", H)
