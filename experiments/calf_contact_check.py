"""Recount T-288 with pypdf's content stream and independent window arithmetic."""

import hashlib
import sys
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

from pypdf import PdfReader


def panels(file):
    # The page draws each panel's depth first, then the overlays.
    # Coordinates here are bottom-up. The only non-translation is a photograph.
    x = y = width = 0
    ink = paint = None
    stack, groups = [], []
    for a, op in PdfReader(file).pages[3].get_contents().operations:
        if op == b"q":
            stack.append((x, y, width, ink, paint))
        elif op == b"Q":
            x, y, width, ink, paint = stack.pop()
        elif op == b"cm" and a[:4] == [1, 0, 0, 1]:
            x += a[4]
            y += a[5]
        elif op == b"w":
            width = a[0]
        elif op in (b"SC", b"SCN"):
            ink = tuple(a)
        elif op == b"sc":
            paint = tuple(a)
        elif op == b"m":
            path = [(x+a[0], y+a[1])]
        elif op in (b"l", b"c"):
            path.append((x+a[-2], y+a[-1]))
        elif op == b"S" and width == 2.292:
            if ink == (0, 0, 0):
                if len(groups) == 3:
                    break
                groups.append(defaultdict(list))
                groups[-1]["profile"] = path
            else:
                key = {(1, 0, 0): "red", (.74902, 0, .74902): "purple",
                       (.30196, .7451, .93333): "blue"}[ink]
                groups[-1][key].append((tick(path[0][0]), tick(path[-1][0])))
        elif op == b"f" and paint == (1, 1, 0):
            assert len(path) == 5
            groups[-1]["yellow"].append(tick((path[0][0]+path[2][0])/2))
    return groups


def tick(x):
    return round((x-217.895)*144000/203.866)  # tenths of a second


def grid(group, zero, scale):
    curve = [(tick(x), max(0, round((790.866-y-zero)*scale))) for x, y in group["profile"]]
    marked = {(t-1)//1200 for t in group["yellow"]}
    for b in range(1, curve[-1][0]//1200):
        if b-1 in marked:
            continue
        now = b*1200

        def flag(color):
            return int(any(lo <= now-150 and hi >= now-1199 for lo, hi in group[color]))

        def last(u):
            return next(d for t, d in reversed(curve) if t <= u)

        z = last(now)
        features = (z, z-last(now-600), z > 500, bool(marked.intersection(range(b-5,b-1))),
                    flag("red"), flag("purple"))
        yield b*120, features, flag("blue"), int(b in marked)


def distance(x, y):
    return (F(abs(x[0]-y[0]), 1000) + F(abs(x[1]-y[1]), 300)
            + sum(a != b for a, b in zip(x[2:], y[2:])))


def check(rows, ref, name):
    saved, hit, all_gains, indexes = [], [], [], []
    for t, x, alert, outcome in rows:
        order = sorted((distance(x, f), s, z) for s, f, _, z in ref)
        p = F(1+2*sum(z for _, _, z in order[:10]), 22)
        q = min(1, p+F(alert, 10))
        all_gains.append((outcome-p)**2 - (outcome-min(1, p+F(1, 10)))**2)
        saved.append((outcome-p)**2-(outcome-q)**2)
        if alert:
            indexes.append(len(saved)-1)
            hit.append((t, outcome, p, q))
    print(name, len(rows), "outcomes", sum(z for _, _, _, z in rows),
          "alerts", len(hit), "hits", sum(v[1] for v in hit))
    print("Brier", *(f"{float(mean((v[1]-v[i])**2 for v in hit)):.7f}" for i in [2, 3]),
          f"all gain {float(mean(saved)):+.7f}")
    for t, z, p, q in hit:
        print(t, z, f"{float(p):.6f}", f"{float(q):.6f}")
    return [mean(all_gains[i-k] for i in indexes) for k in range(len(rows))]


if __name__ == "__main__":
    file = Path(sys.argv[1])
    if hashlib.sha256(file.read_bytes()).hexdigest() != (
            "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf"):
        raise ValueError("Wrong PDF")
    j, r, a = panels(file)
    ref = list(grid(j, 61.794, 4000/53.794))
    print("J", len(ref), "outcomes", sum(z for _, _, _, z in ref))
    u = check(list(grid(r, 131.482, 4000/53.794)), ref, "R")
    v = check(list(grid(a, 200.497, 8000/48.415)), ref, "A")
    print("Shift tail", sum(i+j >= u[0]+v[0] for i in u for j in v), "of", len(u)*len(v))
