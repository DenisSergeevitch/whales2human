#!/usr/bin/env python3
"""The judge: the way of the whale of 30 March 2002 as four teams published it, read off Figure 1 of Adam and others 2006 by its pixels.

    python3 published.py OVERVIEW.pdf        writes published.csv: every 5 s and for each team east, north and depth in m, empty where the team has no mark within 8 s

OVERVIEW.pdf is Overview_of_the_2005_workshop_….pdf of the archive (SHA-256 in recordings.csv). Needs pdfimages of poppler.
A pixel is 1.9 s, 11 m to the north, 5 m to the east, 1.4 m of depth. The marks of the teams lie over each other: White and others (red) lie on top.
"""
import csv, pathlib, subprocess, sys, tempfile
import numpy as np

LEFT, RIGHT = 122.5, 929.                                   # pixels of minute 0 and 25
PANELS = dict(east=(318, 590, (352.5, 389.5, 426.5, 463.5, 537.5, 574.5), (10800, 10600, 10400, 10200, 9800, 9600)),       # rows of the panel; rows of its ticks; what they stand for, m
              north=(3, 275, (.5, 47, 93.5, 140.5, 186.5, 232.5, 278.5), (14500, 15000, 15500, 16000, 16500, 17000, 17500)), depth=(631, 901, (627, 695.5, 765.5, 835.5, 904.5), (500, 600, 700, 800, 900)))
LEGEND = (slice(470, 575), slice(560, 790)); NEAR, FEW = 8., 8        # s; pixels


def teams(im):
    r, g, b = (im[..., i].astype(int) for i in range(3)); m = dict(white=(r > 150) & (g < 110) & (b < 110) & (r - g > 90), giraudet=(g > 130) & (r < 130) & (b < 130) & (g - r > 60), morrissey=(b > 100) & (r < 130) & (g < 130) & (b - r > 40) & (b - g > 40), nosal=(r < 70) & (g < 70) & (b < 70))
    m["nosal"][:, :136] = m["nosal"][:, 916:] = False        # the ticks of the axes are black, too
    for v in m.values(): v[LEGEND] = False
    return m


def read(mask, panel, t):
    a, b, rows, values = PANELS[panel]; x = [LEFT + (t + d) / 1500 * (RIGHT - LEFT) for d in (-NEAR, NEAR)]; y = np.nonzero(mask[a:b, int(np.ceil(x[0])):int(x[1]) + 1])[0] + a
    return round(float(np.polyval(np.polyfit(rows, values, 1), np.median(y)))) if len(y) >= FEW else ""


if __name__ == "__main__":
    from PIL import Image
    with tempfile.TemporaryDirectory() as d: subprocess.run(["pdfimages", "-f", "7", "-l", "7", "-png", sys.argv[1], d + "/f"], check=True); im = np.array(Image.open(next(pathlib.Path(d).glob("*.png"))).convert("RGB"))
    assert im.shape == (967, 940, 3); M = teams(im)
    with open("published.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n"); o.writerow(["s"] + [f"{k}_{p}" for k in M for p in PANELS])
        for t in range(5, 1500, 5): o.writerow([t] + [read(M[k], p, t) for k in M for p in PANELS])
