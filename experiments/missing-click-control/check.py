"""Separate walk. Use CSV, ordinary lists, squared distances and exact fractions.

Shares input pins, tag names, the deployment table reader and SciPy MAT decoding.
Does not import score.py or windows.py. The two hashes cover control identities and
all integer counts in case order, respectively.
"""
import csv
from collections import defaultdict, namedtuple
from fractions import Fraction
import hashlib
from itertools import product
from pathlib import Path
from statistics import mean, median
import sys

from math import floor, isfinite
import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import DEPLOYMENTS, bounds, verify

Gap = namedtuple("Gap", "number time index depth pace length")


def intervals(tag, t, p, a, first, last):
    d, n, h = [], [], []
    gaps = [b - a0 for a0, b in zip(t, t[1:])]
    # Bad samples once, so the scalar membership test need not slice a for each window.
    bad = np.flatnonzero(~np.isfinite(a).all(axis=1))
    jumps = {"sw15_091a": 6432, "sw15_078c": 16346}
    for size in (1, 2):
        for j in range(3, len(gaps) - size - 2):
            end = j + size
            ref = gaps[j-3:j] + gaps[end:end+3]
            pace = median(ref)
            if not .4 <= pace <= 1 or max(abs(x - pace) for x in ref) > pace * .1:
                continue
            width = t[end] - t[j]
            if 1.9 <= width / pace <= 2.1:
                target = d if size == 1 else h
            elif size == 1 and .95 <= width / pace <= 1.05:
                target = n
            else:
                continue
            if size == 2 and any(not .9*pace <= x <= 1.1*pace for x in gaps[j:end]):
                continue
            left, right = t[j-3], t[end+3]
            adjust = 0.
            if tag == "sw15_091a":
                if left <= 6432 <= right:
                    continue
                if left > 6432:
                    adjust = 11.23
            mid = (t[j] + t[end]) * .5 - adjust
            k = floor(mid * 10)
            start, stop = min(left - adjust, (k-42)/10), max(right - adjust, (k+11)/10)
            if start < first or stop >= last:
                continue
            if tag in jumps and start - 30 <= jumps[tag] <= stop + 30:
                continue
            if not isfinite(p[k]) or any(k-42 <= z <= k+11 for z in bad):
                continue
            target.append(Gap(j+size, mid, k, p[k], pace, width))
    return d, n, h


def size(a, j):
    return max(sum((float(x) - float(y))**2 for x, y in zip(a[k], a[k-1]))
               for k in (j-1, j, j+1))


def peak(a, i):
    return int(size(a, i) > max(size(a, i-10), size(a, i+10)))


def height_check(a, d, h):
    def three(v):
        return [size(a, v.index + j) for j in (0, -10, 10)]
    x = three(d)
    wins = [0, 0, 0]
    exchange, original = 0, 0
    for v in h:
        y = three(v)
        for j in range(3):
            wins[j] += (x[j] > y[j]) - (x[j] < y[j]) + 1
        # C - S is the difference of the two crossed peak indicators.
        exchange += (x[0] > max(y[1:])) - (y[0] > max(x[1:]))
        original += (x[0] > max(x[1:])) - (y[0] > max(y[1:]))
    den = 2 * len(h)
    c, l, r = (Fraction(value, den) for value in wins)
    return (c, l, r, c - (l+r)/2, Fraction(original+exchange, den),
            Fraction(original-exchange, den))


def verify_heights(table):
    for omitted in [(), ("sw15_085", "sw15_097")]:
        day_levels = defaultdict(list)
        for day, obs in table.items():
            if day not in omitted:
                day_levels[day.replace("091", "090").replace("100", "097")].append(
                    [mean(column) for column in zip(*obs)])
        group_levels = [[mean(column) for column in zip(*days)]
                        for days in day_levels.values()]
        print("height R0 R-10 R+10 L C S", len(group_levels), "groups",
              *(f"{float(mean(column)):.9f}" for column in zip(*group_levels)))


def nearby(x, y):
    return (10 <= abs(x.time - y.time) <= 180 and abs(x.depth - y.depth) <= 25
            and abs(x.pace - y.pace) <= .05)


def independent(clicks, directory):
    verify(clicks, directory)
    wear = bounds()
    data = {tag: set() for tag in DEPLOYMENTS}
    with open(clicks, newline="", encoding="ascii") as f:
        reader = csv.reader(f, delimiter=" ", skipinitialspace=True)
        next(reader)
        for _, sec, label, *_ in reader:
            if label in data and sec != "NA" and isfinite(float(sec)):
                data[label].add(float(sec))

    keys, lines, bydate = [], [], defaultdict(list)
    heights = defaultdict(list)
    totals = [0] * 8
    for tag in DEPLOYMENTS:
        m = loadmat(Path(directory) / (tag + "prh10.mat"), variable_names=["A", "p", "fs"])
        if m["fs"].item() != 10:
            raise ValueError(tag)
        a = m["A"]
        ds, ns, hs = intervals(tag, sorted(data[tag]), m["p"].ravel(), a, *wear[tag])
        totals[0] += len(ds)
        totals[1] += len(ns)
        totals[2] += len(hs)
        taken = set()
        for d in ds:
            order = lambda x: (abs(x.time - d.time), x.time)
            b = [v for v in ns if nearby(d, v)]
            n = min((v for v in b if v.number not in taken), key=order, default=None)
            if not n:
                continue
            taken.add(n.number)
            hits = [peak(a, v.index - lag) for lag in (0, 30) for v in (d, n)]
            totals[3] += 1
            for j, value in enumerate(hits, 4):
                totals[j] += value
            h = [v for v in hs if abs(v.length - d.length) <= .10 and nearby(d, v)]
            keys.append((tag, d.number, n.number, [v.number for v in h], [v.number for v in b]))
            if not h:
                continue
            heights[tag[:-1]].append(height_check(a, d, h))
            nearest = min(h, key=order)
            count = lambda pool, shift=0: sum(peak(a, v.index + shift) for v in pool)
            f = sum(peak(a, floor(10*(v.time + s * v.length / 4)))
                    for s in (-1, 1) for v in h)
            hd = count(h)
            values = [d.number, n.number, *hits[:2], len(h), hd, f, len(b), count(b),
                      nearest.number, peak(a, nearest.index), hits[2], count(h, -30),
                      peak(a, d.index - 1), count(h, -1), peak(a, d.index + 1), count(h, 1)]
            lines.append(tag[5:] + " " + " ".join(map(str, values)))
            bydate[tag[:-1]].append(hits[0] - Fraction(hd, len(h)))
    if totals != [57, 258984, 239271, 54, 22, 16, 15, 17]:
        raise ValueError(totals)
    print("D N H matched and old peaks", *totals)
    print("selection sha256", hashlib.sha256(repr(keys).encode()).hexdigest())
    print("case sha256", hashlib.sha256("\n".join(lines).encode()).hexdigest())
    groups = defaultdict(list)
    for day, obs in bydate.items():
        name = {"sw15_091": "sw15_090", "sw15_100": "sw15_097"}.get(day, day)
        groups[name].append(mean(obs))
    effects = list(map(mean, groups.values()))
    deleted = [mean(effects[:j] + effects[j+1:]) for j in range(len(effects))]
    ge = sum(sum(s*x for x, s in zip(effects, signs)) >= sum(effects)
             for signs in product([-1, 1], repeat=len(effects)))
    print("cases dates groups", len(lines), len(bydate), len(effects))
    print("D-H and deletion range", *(f"{float(x):.9f}" for x in
                                     (mean(effects), min(deleted), max(deleted))))
    print("exact signs", ge, "/", 2**len(effects))
    verify_heights(heights)


if __name__ == "__main__":
    independent(*sys.argv[1:])
