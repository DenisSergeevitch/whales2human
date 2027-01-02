"""What we read off the figures of the paper, and how. Only for lag.R: the ten months that the figures lack, and the 53 points of one panel

  python3 figures.py points FOLDER    the points of points-s10.csv against the picture: is there a dot at each of them, and is any dot left over? Writes points-s10-pixels.csv
  python3 figures.py months FOLDER    which months the bars of Figures S7 and S8 stand for, by their heights. Writes figure-months.csv

FOLDER holds s007, s008 and s010 as https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0285068.s007 and so on give them (TIFF), pdo.txt
and AllSites_HourlyBinaryData.csv. inputs.sha256 has their sums. All numbers here are pixels of these files."""

import pathlib
import sys

import numpy as np
import pandas as pd
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
FOLDER = pathlib.Path(sys.argv[2])


def picture(name, mode):
    return np.asarray(Image.open(FOLDER / name).convert(mode)).astype(int)


def runs(k):
    """Middle of each run of neighbouring numbers"""
    return [(p[0] + p[-1]) / 2 for p in np.split(np.asarray(k), np.flatnonzero(np.diff(k) > 1) + 1)]


def points():
    a = picture("s010", "L")
    left, right, top, bottom = 409, 944, 81, 519  # frame of the panel "Inclusive, PDO"
    x_ticks = runs([x for x in range(left, right) if (a[bottom + 3 : bottom + 8, x] < 130).all()])
    y_ticks = runs([y for y in range(top, bottom) if (a[y, left - 8 : left - 3] < 130).all()])
    fx, fy = np.polyfit([-2, -1, 0, 1, 2], x_ticks, 1), np.polyfit([0.9, 0.6, 0.3, 0], y_ticks, 1)
    off = max(np.abs(np.polyval(fx, [-2, -1, 0, 1, 2]) - x_ticks).max(), np.abs(np.polyval(fy, [0.9, 0.6, 0.3, 0]) - y_ticks).max())
    print(
        f"axes from the marks of the scales: PDO 0 at x {fx[1]:.1f}, one unit {fx[0]:.1f} pixels; presence 0 at y {fy[1]:.1f}, one unit {-fy[0]:.1f} pixels. No mark is off by more than {off:.1f} pixels"
    )
    q = pd.read_csv(HERE / "points-s10.csv")
    q["x"], q["y"] = np.polyval(fx, q.pdo).round(1), np.polyval(fy, q.presence).round(1)
    y, x = np.mgrid[top + 2 : bottom - 1, left + 2 : right - 1]
    dark = a[top + 2 : bottom - 1, left + 2 : right - 1] < 150  # black, and grey where the band of the line lies over a dot
    # the thick line: least squares through the points, which is what it shows, from the first to the last
    s, c = np.polyfit(q.x, q.y, 1)
    line = (np.abs(y - (s * x + c)) / np.hypot(s, 1) < 5.5) & (x > q.x.min() - 3) & (x < q.x.max() + 3)
    text = (y > 112) & (y < 158) & (x > 430) & (x < 915)  # "R = -0.55, p = 2.1e-05"
    near = np.min([np.hypot(x - i, y - j) for i, j in zip(q.x, q.y)], axis=0)
    share, seen = [], []
    for i, j in zip(q.x, q.y):
        disc = np.hypot(x - i, y - j) < 4.5
        seen.append((disc & ~line).sum() / disc.sum())
        share.append(dark[disc & ~line].mean() if (disc & ~line).any() else np.nan)
    q["seen_beside_the_line"], q["dark_there"] = np.round(seen, 2), np.round(share, 2)
    q.to_csv(HERE / "points-s10-pixels.csv", index=False)
    print(f"{len(q)} points. A dot is 11 pixels wide. {(q.seen_beside_the_line == 1).sum()} stand free of the line, the others are seen beside it by {100 * q.seen_beside_the_line.min():.0f}% or more")
    print(f"the seen part of the dot that fits worst is dark to {100 * q.dark_there.min():.0f}%")
    rest = dark & (near > 6.5) & ~line & ~text
    print(f"dark pixels of the panel beside dots, line and text: {rest.sum()}. A free dot has about 90")


def months():
    pdo = {}
    for row in (r.split() for r in open(FOLDER / "pdo.txt")):
        if len(row) == 13 and row[0].isdigit():
            pdo |= {f"{row[0]}-{m:02d}": float(v) for m, v in enumerate(row[1:], 1)}
    h = pd.read_csv(FOLDER / "AllSites_HourlyBinaryData.csv", usecols=["Site", "Region", "tbin"])
    h["month"] = pd.to_datetime(h.tbin, format="mixed").dt.strftime("%Y-%m")
    out, lacking = [], {}
    for place, name, top, bottom, rows in (("Gulf of Alaska", "s007", 180, 580, h[h.Region == "GOA"]), ("All seven places", "s008", 180, 550, h)):
        a = picture(name, "RGB")[top:bottom]
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        red, blue = (r > 200) & (g < 60) & (b < 60), (b > 200) & (r < 60) & (g < 60)  # a positive PDO is red and stands on the line of zero, a negative one is blue and hangs from it
        columns = np.flatnonzero((red | blue).any(axis=0))
        bars = []
        for k in np.split(columns, np.flatnonzero(np.diff(columns) > 1) + 1):
            if len(k) > 10 and k[0] > 205:
                y = np.flatnonzero((red | blue)[:, k[0] : k[-1] + 1].any(axis=1)) + top
                bars.append((k.mean(), y[0], y[-1], red[:, k[0] : k[-1] + 1].any()))
        x, first, last, up = (np.array(v) for v in zip(*bars))
        zero = np.median(np.r_[last[up], first[~up]])
        height = np.where(up, zero - first, zero - last)
        full = sorted(rows.month.unique())  # a bar is a month with a recording
        v = np.array([pdo[m] for m in full])
        scale = height.max() / 2.51
        for _ in range(5):  # the choice of months, in order of time, whose PDO fits the heights best, then the scale, and again
            cost = np.full((len(x) + 1, len(full) + 1), np.inf)
            cost[0], take = 0, np.zeros((len(x) + 1, len(full) + 1), bool)
            for i in range(1, len(x) + 1):
                for j in range(i, len(full) + 1):
                    a_, b_ = cost[i - 1, j - 1] + abs(height[i - 1] / scale - v[j - 1]), cost[i, j - 1]
                    cost[i, j], take[i, j] = min(a_, b_), a_ <= b_
            i, j, got = len(x), len(full), []
            while i:
                if take[i, j]:
                    got.append(j - 1)
                    i -= 1
                j -= 1
            got = got[::-1]
            scale = (height @ height) / (height @ v[got])
        fit, named = height / scale - v[got], [full[k] for k in got]
        have = rows.month.value_counts()
        lacking[place] = sorted(set(full) - set(named))
        print(f"{place}, {name}: {len(x)} bars, one unit {scale:.1f} pixels. The PDO of the months found is off by {np.abs(fit).mean():.3f} in the mean, at most {np.abs(fit).max():.3f}")
        print(f"   {len(full)} months with a recording. No bar for {', '.join(f'{m} ({have[m]} h)' for m in lacking[place])}")
        out.append(pd.DataFrame({"place": place, "x": x.round(1), "height": height, "pdo_of_the_bar": (height / scale).round(2), "month": named, "pdo_of_the_month": v[got]}))
    pd.concat(out).to_csv(HERE / "figure-months.csv", index=False)
    used = [m.strip(' "') for m in next(r for r in open(HERE / "lag.R") if r.startswith("DROPPED")).split("(")[1].split(")")[0].split(",")]
    print("the same ten months as in lag.R:", sorted(set().union(*lacking.values())) == sorted(used))


if __name__ == "__main__":
    {"points": points, "months": months}[sys.argv[1]]()
