"""Read the two vector drawings in Oliveira (2014). Only for the pinned PDF."""

from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
from statistics import median

from pypdf import PdfReader

PIN = "867a0e4d11e59f46eb615aef2b4c0119301a97ecd41f29ed50b175bfca5013b4"
MIN = 60_000  # integer milliseconds
# Tag -> UTC start minutes, duration, side (0 left), II.1 and II.6
# (PDF form, interval between labelled hours, number of label intervals).
# II.1 also has unlabelled hourly ticks.
PANELS = {
    "222a": (740, 374, 1, (277, 2, 3), (296, 1, 6)),
    "222b": (756, 908, 0, (278, 4, 3), (297, 2, 4)),
    "228a": (616, 1193, 0, (279, 4, 4), (298, 5, 4)),
    "228b": (726, 870, 1, (279, 4, 4), (298, 2, 7)),
}
GREY = "0.314"
RED = "0.847 0.161 0"
BLUE = "0.0431 0.518 0.78"
ORANGE = "0.871 0.49 0"
LIGHT = "0.8"


@dataclass
class Panel:
    end: int
    x: list
    depths: list
    marks: dict
    audit: dict

    def before(self, t):
        i = bisect_left(self.x, t) - 1
        if i >= 0 and t - self.x[i] <= 4 * MIN:
            return self.depths[i]


def paths(lines):
    """Colour changes for strokes (G, RG) are independent of fills (g, rg)."""
    lines_by_color = defaultdict(list)
    circles = defaultdict(list)
    stroke = fill = None
    for line in lines:
        args = line.split()
        if not args:
            continue
        op = args.pop()
        if op in ("G", "RG"):
            stroke = " ".join(args)
        elif op in ("g", "rg"):
            fill = " ".join(args)
        elif op == "m":
            pts = [tuple(map(float, args))]
            curves = 0
        elif op in ("l", "c"):
            curves += op == "c"
            pts.extend(zip(map(float, args[::2]), map(float, args[1::2])))
        elif op in ("S", "f*"):
            if curves == 4:
                xs, ys = zip(*pts)
                center = (round((max(xs) + min(xs)) / 2, 5), round((max(ys) + min(ys)) / 2, 5))
                color = stroke if op == "S" else fill
                circles[color, op].append(center)
            elif op == "S" and not curves:
                lines_by_color[stroke].append(pts)
        elif op == "re":
            pts, curves = [], 0
    return lines_by_color, circles


def check_empty_coda_panel(lines, circles):
    """Check 228b by shape before comparing colours. The pin fixes this encoding."""
    ops = [line.split()[-1] for line in lines if line.strip()]
    closed = Counter(
        ("".join(ops[i - 4 : i]), ops[i + 1]) for i, op in enumerate(ops) if op == "h"
    )
    # The artist placed the red seafloor squares for both panels at the end.
    assert closed == {("cccc", "f*"): 239, ("cccc", "S"): 239, ("mlll", "f*"): 24}
    assert ops.count("c") == 4 * (239 + 239)
    assert not set(ops) & {"v", "y", "Do", "sh"}
    assert not any(line in (ORANGE + " rg", ORANGE + " RG") for line in lines)
    for op in ("f*", "S"):
        assert len(circles[GREY, op]) == 239


def panel(pdf, page, spec, side, duration):
    form, step, n = spec
    obj = pdf.pages[page - 1]["/Resources"]["/XObject"][f"/Meta{form}"]
    sections = obj.get_data().decode("latin1").splitlines()
    first, second = [i for i, line in enumerate(sections) if line == "1 g"]
    lines = sections[first:second] if not side else sections[second:]
    x0, y0, width, _ = map(float, lines[1].split()[:4])
    acoustic = page == 50
    # Extract axis ticks by their orientation and length at the frame edge.
    ticks, labels = [], []
    for a, b in pairwise(lines):
        if a.endswith(" m") and b.endswith(" l"):
            x, y = map(float, a.split()[:2])
            u, v = map(float, b.split()[:2])
            if y == y0 and x == u and 6 < v - y < 9:
                ticks.append(x)
            if x == x0 and y == v and 5 < u - x < 9:
                labels.append(y)
    ticks = sorted(ticks)[:: step if acoustic else 1][: n + 1]
    assert len(ticks) == n + 1 and ticks[0] == x0
    assert len(labels) == (9 if acoustic else 7)
    scale = 60 * step * n * MIN / (ticks[-1] - x0)

    def stamp(x):
        return round((x - x0) * scale)

    def depth(y):
        return (max(labels) - y) * 200 * (len(labels) - 1) / (max(labels) - min(labels))

    err = max(abs(stamp(t) - i * step * 60 * MIN) for i, t in enumerate(ticks))
    assert err <= 2 * MIN
    end = min(duration * MIN, stamp(x0 + width))
    lines_by_color, circles = paths(lines)
    empty_coda_panel = form == 279 and side == 1
    if empty_coda_panel:
        check_empty_coda_panel(lines, circles)
    line = [s for s in lines_by_color[GREY if acoustic else RED] if s]
    connected = all(a[-1] == b[0] for a, b in pairwise(line))
    heights = defaultdict(list)
    for i, segment in enumerate(line):
        # The plotter lifts its pen and repeats the endpoint between chunks.
        skip = i > 0 and line[i - 1][-1] == segment[0]
        for x, y in segment[int(skip) :]:
            heights[stamp(x)].append(depth(y))
    times = sorted(heights)
    gap = max(b - a for a, b in pairwise(times))
    ok = connected and abs(times[0]) <= 2 * MIN and gap <= 4 * MIN
    xs = [t for t in times if 0 <= t < end]
    audit = dict(
        frame_min=stamp(x0 + width) / MIN,
        end_min=end / MIN,
        tick_error_s=err / 1000,
        unit_s=scale / 1000,
        gap_s=gap / 1000,
        continuous=ok,
        depths=len(xs),
        tied_x=sum(len(heights[t]) > 1 for t in xs),
    )
    marks = {}
    colors = {"buzz": GREY, "coda": ORANGE} if acoustic else {"stroke": LIGHT}
    for key, color in colors.items():
        fills = circles[color, "f*"]
        # Each outline is displaced left and up by half a drawing unit.
        # Check the one-to-one pairing, but use only the planned fill centres.
        outlines = circles[color, "S"]
        offsets = [x - u for (x, y), (u, v) in zip(fills, outlines, strict=True)]
        assert all(
            0.49 <= x - u <= 0.52 and 0.49 <= v - y <= 0.52
            for (x, y), (u, v) in zip(fills, outlines)
        )
        assert bool(fills) == (key != "coda" or not empty_coda_panel)
        inside = [(x, y) for x, y in fills if 0 <= stamp(x) < end]
        marks[key] = sorted(stamp(x) for x, y in inside)
        audit[key] = dict(
            fills=len(fills),
            kept=len(inside),
            max_offset_s=max(offsets, default=0) * scale / 1000,
            repeats_xy=len(inside) - len(set(inside)),
            repeats_x=len(inside) - len(set(marks[key])),
        )
    if acoustic:
        marks["search"] = sorted(
            {stamp(x) for s in lines_by_color[BLUE] for x, y in s if 0 <= stamp(x) < end}
        )
        audit["search_x"] = len(marks["search"])
    return Panel(end, xs, [median(heights[t]) for t in xs], marks, audit)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Use the June 2014 PDF pinned in plan.md")
    pdf = PdfReader(path)
    return {
        name: (panel(pdf, 50, a, side, length), panel(pdf, 54, b, side, length))
        for name, (_, length, side, a, b) in PANELS.items()
    }
