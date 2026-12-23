"""Independent T-371 recount from rendered path boxes. Also check surface echoes."""
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

import pymupdf

pdf = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(pdf).hexdigest() != "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf":
    raise ValueError("Wrong S-T18 PDF")
doc = pymupdf.open(stream=pdf, filetype="pdf")
dots = defaultdict(list)
profiles = {}
for path in doc[5].get_drawings():
    box, parts = path["rect"], path["items"]
    x, y = (box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2
    column = int((x - 115) // 100)
    if len(parts) == 4 and 1.73 < box.width < 1.76 and parts[0][0] == "c":
        dots[column, int((y - 461) // 62)].append((x, y))
    if path["color"] == (0, 0, 0) and len(parts) > 300 and 380 < y < 440:
        profiles[column] = [parts[0][1]] + [p[-1] for p in parts]

# Top endpoints of the connecting lines for panels a–d.
links = [(183.439, 189.899), (233.818, 287.641), (327.686, 395.288), (464.182, 490.449)]
widths = [85.907, 85.908, 86.432, 86.432]
origins = [121.879, 220.881, 319.884, 418.887]
ticks = [63.120 / 100, 68.961 / 1000, 85.369 / 2000, 84.370 / 600]


def echo_error(d, x, delays):
    start, end = links[d]
    pos = start + (x - origins[d]) * (end - start) / widths[d]
    vertex = min(profiles[d], key=lambda p: abs(p.x - pos))
    depth = (vertex.y - 382.999) * 600 / 46.915
    return min(abs(lag - 2 * depth / 1500) for lag in delays)


def aligned(points, positions):
    """Sweep horizontally. A second candidate in the box cancels the join."""
    data = sorted(points)
    low = high = 0
    for x in positions:
        while low < len(data) and data[low][0] < x - .0021:
            low += 1
        while high < len(data) and data[high][0] <= x + .0021:
            high += 1
        yield data[low][1] if high == low + 1 else None


errors = []
for d in range(4):
    points = dots[d, 0]
    x, y = zip(*points)
    assert list(x) == sorted(x)
    # Page coordinates run downwards. The IPI and level cutoffs are in points.
    a = list(aligned(dots[d, 1], x))
    l = list(aligned(dots[d, 2], x))
    b = [i for i in range(len(x)) if y[i] > 499.309 and a[i] is not None
         and l[i] is not None and l[i] <= 616.44232]
    print("Dive", d + 1, "IPI", len(x), "calf-like", len(b),
          "near 2 ms", [i+1 for i, v in enumerate(y) if abs(v-499.309) < .005])
    for k in range(2, len(b)):
        i, j, n = b[k-2:k+1]
        u = (x[j] - x[i]) / ticks[d]
        v = (x[n] - x[j]) / ticks[d]
        angles = [a[i], a[j], a[n]]
        if not (.28 <= u <= .9 and .28 <= v <= .9 and .8 <= u/v <= 1.25):
            continue
        if max(angles) - min(angles) > 15 * .29219:
            continue
        # Any intervening short IPI would cancel this anchor.
        cue = n + 1
        period = (x[n] - x[i]) / 2
        if cue >= len(x) or y[cue] >= 499.309 or a[cue] is None:
            continue
        if abs(a[cue] - median(angles)) < 20 * .29219:
            continue
        if not .2 * period <= x[cue] - x[n] <= .75 * period:
            continue
        limit = x[cue] + .0021
        if limit >= x[n] + period or any(z > 499.309 for z in y[cue:bisect_right(x, limit)]):
            continue
        lags = [(x[cue] - x[p]) / ticks[d] for p in (i, j, n)]
        echo = echo_error(d, x[cue], lags)
        train = any(y[q] < 499.309 and a[q] is not None and
                    abs(a[q] - a[cue]) <= 15 * .29219 and
                    .28 <= (x[cue] - x[q]) / ticks[d] <= .90
                    for q in range(bisect_left(x, x[cue] - .90*ticks[d]), cue))
        print(" A", cue+1, "echo miss (ms)", round(1000*echo), "prior", train, end=" ")
        if k+1 == len(b) or x[b[k+1]] > x[n] + 2 * period:
            print("unscored")
            continue
        z = b[k+1]
        gap = x[z] - x[n]
        loss = [abs(gap - c * period) * 1000 / ticks[d] for c in (1, 1.2)]
        print("return", z+1, "errors", *(round(t, 2) for t in loss))
        errors.append((echo > .08, train, *loss))

for label, rows in [("all", errors), ("outside echo band", [r for r in errors if r[0]]),
                    ("prior similar", [r for r in errors if r[1]])]:
    if rows:
        print(label, len(rows), "MAE", *(round(mean(r[i] for r in rows), 2) for i in (2, 3)))
