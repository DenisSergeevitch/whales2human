"""Outer bounds on third-path excess, in integer millimetres."""
from itertools import permutations
from math import isqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import IMAGES, delay, family, windows

BOX = (50000, 20000000, 20000, 2050000)


def gap(a, b):
    return max(0, a[0]-b[1], b[0]-a[1])


def bound(a, box):
    # All four images are farther than the direct receiver throughout BOX.
    # Excess decreases with range. It increases with depth for upper images.
    x, X, y, Y = box
    lo, hi = (y, Y) if a < 808 else (Y, y)
    def excess(r, z):
        return isqrt(r*r + (z-1000*a)**2) - isqrt(r*r + (z-808000)**2)
    return excess(X, lo)-1, excess(x, hi)+1


def hulls(pair, anchors):
    extra = [c for c in IMAGES if c not in pair]
    spans = {}
    stack = [BOX]
    while stack:
        box = stack.pop()
        d = gap(bound(pair[0], box), anchors[0])
        if d > 15000 or d*d + gap(bound(pair[1], box), anchors[1])**2 > 15000**2:
            continue
        x, X, y, Y = box
        if max(X-x, Y-y) <= 2000:
            for c in extra:
                low, high = bound(c, box)
                l, h = spans.get(c, (low, high))
                spans[c] = min(l, low), max(h, high)
        elif X-x >= Y-y:
            mid = (x+X)//2
            stack.extend([(x, mid, y, Y), (mid, X, y, Y)])
        else:
            mid = (y+Y)//2
            stack.extend([(x, X, y, mid), (x, X, mid, Y)])
    return spans


def grid_blocks():
    blocked = set()
    for line in Path(__file__).with_name("result.txt").read_text().splitlines():
        if line.startswith(" block "):
            blocked.add(tuple(map(int, line.split("(")[1].split(")")[0].split(","))))
        if line.startswith(("W1/", "W2/")):
            yield line.split()[0], blocked
            blocked = set()


def main():
    blocks = dict(grid_blocks())
    totals = {}
    for key, fits in windows().items():
        if len(set(map(family, fits))) != 2:
            continue
        first = next(iter(fits))
        t = [1475*round(delay(fits[first], a)/1.475) for a in first]
        anchors = [(v,v) for v in t]
        bounds = {p: hulls(p, anchors) for p in permutations(IMAGES, 2)}
        assert all(bounds[p] for p in fits)
        for scenario in ("listed", "all"):
            counts = [0, 0]
            for p in sorted(fits):
                side = family(p)
                rivals = [(0,0), *anchors]
                for q, spans in bounds.items():
                    if family(q) != side and (scenario == "all" or q in fits):
                        rivals.extend(spans.values())
                for c, band in bounds[p].items():
                    clearance = min(gap(band, r) for r in rivals)
                    if clearance > 30000:
                        assert p+(c,) not in blocks[key]
                        counts[side] += 1
                        print("cert", key, scenario, *p, c, *band, clearance)
            print("window", key, scenario, *counts)
            totals.setdefault((key[:2], scenario), []).append(counts)
    for k, values in sorted(totals.items()):
        print("wave", *k, "options", *map(sum, zip(*values)),
              "both", sum(all(v) for v in values), "of", len(values))


if __name__ == "__main__":
    main()
