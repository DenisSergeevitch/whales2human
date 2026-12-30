"""Recount conditional overlaps in Oliveira (2014), Figure III.2. See plan.md."""
import hashlib
import itertools
import math
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction as F

SHA = "867a0e4d11e59f46eb615aef2b4c0119301a97ecd41f29ed50b175bfca5013b4"
W = 3600 / F("56.324")


def seconds(column):
    return (column - F("92.83")) * W


def read_figure(pdf):
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check the S300Z thesis version")
    svg = subprocess.check_output(["pdftocairo", "-svg", "-f", "68", "-l", "68", pdf, "-"])
    vertices, circles = [], []
    for path in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}path"):
        if not path.get("transform") or path.get("stroke-width") != "0.14":
            continue
        shape, color = path.get("d"), path.get("stroke", "")
        coords = list(map(float, re.findall(r"-?\d+(?:\.\d+)?", shape)))
        x, y = coords[::2], coords[1::2]
        if min(x) < 84.83:
            continue
        if color.startswith("rgb(31.3") and "C" not in shape and len(x) >= 2:
            if 517.76 <= max(y) <= 612.76:
                vertices.extend((math.floor(a), (605.76-b)*1000/67.20)
                                for a, b in zip(x, y) if a >= 93)
        if color.startswith("rgb(87.0") and "C" in shape:
            if 424.49 <= (min(y)+max(y))/2 <= 519.49:
                circles.append(math.floor((min(x)+max(x))/2))
    if not vertices or not circles:
        raise ValueError("Unsupported SVG. Check Poppler and the page.")
    return vertices, circles


def periods(vertices):
    dives = []
    for deep, group in itertools.groupby(range(len(vertices)), lambda i: vertices[i][1] > 22.5):
        run = list(group)
        if deep and max(vertices[i][1] for i in run) >= 200:
            dives.append((run[0], run[-1]+1))
    for j, (_, start) in enumerate(dives):
        if start < len(vertices):
            stop = dives[j+1][0] if j+1 < len(dives) else len(vertices)
            yield vertices[start][0], vertices[stop-1][0]


def hits(pairs, offset=0):
    return {i for i, _, lo, hi in pairs if lo <= offset <= hi}


def sweep(pairs, radius, pad):
    """Exact counts for one common offset. Also keep pair identity at both ends."""
    bands = [(i, k, lo-pad, hi+pad) for i, k, lo, hi in pairs if lo-pad <= hi+pad]
    edges = sorted({-radius, radius} |
                   {v for _, _, a, b in bands for v in (a, b) if -radius < v < radius})
    grid = edges + [F(a+b)/2 for a, b in zip(edges, edges[1:])]
    sets = [hits(bands, x) for x in grid]
    counts = list(map(len, sets))
    stable = [(i, k) for i, k, lo, hi in bands if lo <= -radius and hi >= radius]
    return min(counts), max(counts), sorted(set.union(*sets)), stable


def main(pdf):
    vertices, circles = read_figure(pdf)
    spans = list(periods(vertices))
    marks = {k: seconds(k)+960 for k in sorted(set(circles))
             if k >= 93 and seconds(k) <= 908*60}
    if (len(circles), len(marks), len(spans)) != (113, 48, 7):
        raise ValueError("Figure extraction differs from T-3643 or T-2139. Check SVG.")
    print("A circles, distinct columns, within B clock", len(circles), len(marks),
          sum(t <= 22440 for t in marks.values()))
    print("B periods (last open)", len(spans))
    for label, cap, left, right in [("capped", 540, 0, 22440), ("full", 22440, 0, 22440),
                                    ("early", 540, 0, 19018), ("late", 540, 3422, 22440)]:
        pairs = []
        print(label)
        for i, (a, b) in enumerate(spans, 1):
            s, e = max(left, seconds(a)), min(right, seconds(b), seconds(a)+cap)
            if s > e:
                print(i, "excluded")
                continue
            pairs.extend((i, k, s-t, e-t) for k, t in marks.items())
            if label in ("capped", "full"):
                near = [(k, round(float(t-s), 1)) for k, t in marks.items()
                        if s-2*W-60 <= t <= e+2*W+60]
                print(i, a, b, round(float(s), 1), round(float(e), 1), near)
        print("nominal", sorted(hits(pairs)))
        if label in ("capped", "full"):
            print("controls", sorted(hits(pairs, -1200)), sorted(hits(pairs, 1200)))
            for radius in (60, 300):
                for n in (0, 2, -2):
                    print(radius, n, sweep(pairs, radius, n*W))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
