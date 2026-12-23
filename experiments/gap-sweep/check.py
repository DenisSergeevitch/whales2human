import csv
import sys
from bisect import bisect_right
from collections import defaultdict
from decimal import Decimal
from math import sin, cos, degrees, atan2
from pathlib import Path
from statistics import mean
from scipy.io import loadmat

root = Path(sys.argv[1])
lags = {"119ab": 187017, "061bc": 383384, "078ac": 246684, "090ab": 144972}
times = {}
heads = {}
partners = {}
for pair, delay in lags.items():
    for letter in pair[3:]:
        key = pair[:3] + letter
        name = ("sw14_" if key.startswith("119") else "sw15_") + key
        times[key] = set()
        heads[key] = loadmat(
            root / "S06" / (name + "prh10.mat"), variable_names=["head"]
        )["head"].ravel()
        partners[key] = (pair[:3] + pair[4] if letter == pair[3] else pair[:4], delay)
with (root / "clall.txt").open() as stream:
    next(stream)
    for line in stream:
        _, when, source, _ = line.split()
        key = source[-5:-1]
        if key in times and source.startswith('"sw'):
            times[key].add(Decimal(when))
times = {k: sorted(v) for k, v in times.items()}


def label(key, cs):
    angles = []
    for step in range(6, 27, 5):
        end = cs // 10 + 10 * step
        h = heads[key][end - 9 : end + 1]
        angles.append(degrees(atan2(sum(map(sin, h)), sum(map(cos, h)))))
    steps = [(b - a + 180) % 360 - 180 for a, b in zip(angles, angles[1:])]
    return int(max(steps) >= 10 and min(steps) <= -10)


scores = defaultdict(list)
with open(sys.argv[2]) as stream:
    for row in csv.DictReader(stream):
        a = row["A"]
        b, lag = partners[a]
        t = int(row["t"]) * 100
        cutoff = Decimal(t - (lag if a > b else 0)) / 100
        marks = times[a]
        n = bisect_right(marks, cutoff)
        last = marks[n - 6 : n]
        assert len(last) == 6 and all(
            Decimal(".2") <= v - u <= Decimal("1.5") for u, v in zip(last, last[1:])
        )
        age = cutoff - last[-1]
        flag = int(age >= 2)
        assert age < 7 and flag == int(row["gap"])
        y = label(b, t - (lag if b > a else 0))
        assert y == int(row["y"])
        p = float(row["base"])
        q = min(1, p + 0.05 * flag)
        assert q == float(row["updated"])
        scores[a[:3]].append((q - p) * (2 * y - p - q))
print(sum(map(len, scores.values())), mean(mean(v) for v in scores.values()))
