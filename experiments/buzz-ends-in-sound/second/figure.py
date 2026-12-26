"""Draws ends.png: the last eight gaps of the 44 finished buzzes, and of 44 calls and 44 buzzes off Dominica planted into the same places, all as the program reads them.
Usage: python3 figure.py     (from shown.csv and last-clicks.csv, needs Pillow)"""
from collections import defaultdict

import numpy as np
from PIL import Image, ImageDraw

import reader
from four import HERE
from steps import GAPS

UP = 3                                                                  # finer drawing
W, H, LEFT, TOP, PANEL, HIGH, SPACE = 1500, 640, 90, 150, 420, 400, 55
INK, SOFT, GRID, YES, NO = "#191919", "#666666", "#dddddd", "#257de0", "#f47230"
LOW, MOST = np.log(12), np.log(300)                                     # ms


def steady(g):
    return bool((np.diff(g[-5:]) > 0).all())


def real():
    read = {r["id"]: r for name in ("again.csv", "read.csv") for r in reader.rows(HERE / name)}
    t = defaultdict(list)
    for r in reader.rows(HERE / "last-clicks.csv"):
        if not r["planted"] and read[r["id"]]["finished"] == "1":
            t[r["id"]].append(1000 * float(r["time_in_piece_s"]))
    return [np.diff(v)[-GAPS:] for v in t.values()]


def planted(kind):
    return [np.array([float(r[f"gap_{k}"]) for k in range(1 - GAPS, 1)]) for r in reader.rows(HERE / "shown.csv") if r["kind"] == kind]


if __name__ == "__main__":
    panels = [("Long calls off Dominica, planted", planted("calls")), ("Hunting buzzes off Dominica, planted", planted("buzzes")), ("Real hunting buzzes from the sea floor", real())]
    im = Image.new("RGB", (W * UP, H * UP), "white")
    d = ImageDraw.Draw(im)
    text = lambda x, y, s, size=17, fill=INK, anchor="la": d.text((x * UP, y * UP), s, fill=fill, font_size=size * UP, anchor=anchor)
    text(LEFT, 18, "How calls and hunting buzzes slow down: the last eight gaps between clicks", 24)
    for x, ink, s in ((LEFT, YES, "steady: each of the last four gaps is longer than the one before"), (LEFT + 560, NO, "not steady")):
        d.line([(x * UP, 72 * UP), ((x + 34) * UP, 72 * UP)], fill=ink, width=3 * UP)
        text(x + 44, 72, s, 17, SOFT, "lm")
    for p, (name, ends) in enumerate(panels):
        x0 = LEFT + p * (PANEL + SPACE)
        X, Y = lambda i: x0 + 14 + i * (PANEL - 28) / (GAPS - 1), lambda ms: TOP + HIGH - (np.log(ms) - LOW) / (MOST - LOW) * HIGH
        text(x0, TOP - 48, name, 19)
        text(x0, TOP - 24, f"{sum(map(steady, ends))} of {len(ends)} read as steady", 16, SOFT)
        d.rectangle([X(GAPS - 5) * UP, TOP * UP, X(GAPS - 1) * UP, (TOP + HIGH) * UP], fill="#f3f3f3")
        for ms in (15, 30, 60, 120, 240):
            d.line([(x0 * UP, Y(ms) * UP), ((x0 + PANEL) * UP, Y(ms) * UP)], fill=GRID, width=UP)
            if p == 0:
                text(x0 - 10, Y(ms), f"{ms} ms", 16, SOFT, "rm")
        for want in (False, True):
            for g in ends:
                if steady(g) == want:
                    d.line([(X(i) * UP, Y(max(v, 12)) * UP) for i, v in enumerate(g)], fill=YES if want else NO, width=int(1.3 * UP), joint="curve")
        for i in range(GAPS):
            text(X(i), TOP + HIGH + 10, "last" if i == GAPS - 1 else str(i - GAPS + 1), 15, SOFT, "ma")
        print(f"{name}: {len(ends)} ends, {sum(map(steady, ends))} steady")
    text(LEFT, H - 30, "Gap, counted from the end, on a logarithmic scale. Grey: the four steps that count. Planted ends stand in the place of the real ones. The program lost or added some clicks in all three panels.", 15, SOFT)
    im.resize((W, H), Image.LANCZOS).quantize(128).save(HERE / "ends.png", optimize=True)
