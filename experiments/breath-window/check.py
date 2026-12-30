"""Independent direct count in the pinned PDF, including the UTC drawing."""
from hashlib import sha256
from pathlib import Path
import re
import sys
import zlib


def panel(pdf, number, index):
    # Object numbers and streams are specific to this edition.
    obj = re.search(rb"/Meta%d (\d+) 0 R" % number, pdf)[1]
    header = re.search(rb"\b" + obj + rb" 0 obj.*?stream\r?\n", pdf, re.S)
    form = zlib.decompress(pdf[header.end():]).decode("latin1")
    return re.split(r"(?m)^1 g\r?$", form)[index].strip().splitlines()


def paths(lines):
    stroke = fill = None
    for line in lines:
        if not line.strip():
            continue
        *args, op = line.split()
        if op == "G" or op == "RG":
            stroke = " ".join(args)
        elif op in ("g", "rg"):
            fill = " ".join(args)
        elif op in ("m", "re"):
            points = [tuple(map(float, args))] if op == "m" else []
            curves = 0
        elif op in ("l", "c"):
            curves += op == "c"
            points.extend(zip(map(float, args[::2]), map(float, args[1::2])))
        elif op in ("S", "f*") and points:
            yield op, stroke if op == "S" else fill, curves, points


def axes(lines, hours):
    x, y = map(float, lines[0].split()[:2])
    ticks, labels = [], []
    for first, last in zip(lines, lines[1:]):
        if first.endswith(" m") and last.endswith(" l"):
            a, b = map(float, first.split()[:2])
            c, d = map(float, last.split()[:2])
            if b == y and a == c and 6 < d-b < 9:
                ticks.append(a)
            if a == x and b == d and 5 < c-a < 9:
                labels.append(b)
    assert min(ticks) == x and len(labels) == 9
    return x, 3600*hours/(sorted(ticks)[hours]-x), max(labels), 1600/(max(labels)-min(labels))


def count(pdf, utc):
    b = panel(pdf, 277 if utc else 336, 2)
    a = panel(pdf, 278 if utc else 336, 1 if utc else 3)
    bx, bw, top, dz = axes(b, 6) if utc else (92.83, 3600/56.324, 605.76, 1000/67.20)
    ax, aw = axes(a, 12)[:2] if utc else (bx, bw)
    marks = []
    for op, color, curves, pts in paths(a):
        if op == ("f*" if utc else "S") and color == "0.871 0.49 0" and curves == 4:
            xs = [x for x, _ in pts]
            center = (max(xs)+min(xs))/2
            t = ((center if utc else int(center))-ax)*aw
            if 0 <= t <= 908*60:
                marks.append(t+960)
    windows = []
    diving = False
    last = start = None
    for op, color, curves, pts in paths(b):
        if op != "S" or color != "0.314" or curves or len(pts) < 2:
            continue
        for x, y in pts:
            t = ((x if utc else int(x))-bx)*bw
            if t < 0:
                continue
            depth = (top-y)*dz
            if depth >= 200 and not diving:
                if start is not None:
                    windows.append((start, last))
                diving = True
                start = None
            if depth <= 22.5:
                if diving:
                    start = t
                    diving = False
                last = t
    if start is not None:
        windows.append((start, t))
    print("II.1" if utc else "III.2", len(marks), len(set(marks)), "periods", len(windows),
          "combined unit seconds", round(aw+bw, 2))
    for j, (s, finish) in enumerate(windows, 1):
        e = min(finish, s+540, 22440)
        margins = [min(t-s, e-t) for t in set(marks) if s <= t <= e]
        # Post hoc: how much margin is left if the short record ends at 19018?
        if j == 6:
            for t in sorted(set(marks)):
                if s <= t <= e:
                    core = min(t-s, e-t) - 60 - aw - bw
                    exact = min(core, 19018-t-60-aw)
                    print("time, full slack, early fixed end, early uncertain end",
                          *(round(v, 1) for v in (t, core, exact, min(core, 19018-t-60-aw-bw))))
        controls = [int(any(s <= t+d <= e for t in marks)) for d in (-1200, 1200)]
        print(j, round(s, 1), round(e, 1), "distinct times", len(margins),
              "secure 60/300", [sum(m >= r+aw+bw for m in margins) for r in (60, 300)],
              "controls", controls)


if __name__ == "__main__":
    data = Path(sys.argv[1]).read_bytes()
    if sha256(data).hexdigest() != "867a0e4d11e59f46eb615aef2b4c0119301a97ecd41f29ed50b175bfca5013b4":
        raise ValueError("Wrong thesis")
    count(data, False)
    count(data, True)
