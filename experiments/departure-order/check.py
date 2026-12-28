"""Separate recount from the verified files. No imports from the audit or T-1384."""

import csv
import sys
from bisect import bisect_left, bisect_right
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

data = Path(sys.argv[1])
shifts = {
    "119a": 0,
    "119b": 1870.17,
    "061a": -4986,
    "061b": 0,
    "061c": 3833.84,
    "078a": 0,
    "078b": 1224.22,
    "078c": 2466.84,
    "078d": 3053.39,
    "090a": 0,
    "090b": 1449.72,
    "090c": 4789,
    "091a": 0,
    "091b": 2011.47,
}
records = {tag: set() for tag in shifts}
profiles = {}
with (Path(__file__).resolve().parents[1] / "behaviour-labels/deployments.csv").open() as f:
    wear = {r["tag"][-4:]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(f)}
for tag, shift in shifts.items():
    if tag == "078d":
        continue
    name = ("sw14_" if tag[:3] == "119" else "sw15_") + tag
    p = loadmat(data / "S06" / (name + "prh10.mat"), variable_names=["p"])["p"].flatten()
    clock = np.arange(len(p)) * 0.1
    if tag == "091a":
        clock[64320:] += 11.23
    profiles[tag] = (clock + shift, p)
with (data / "clall.txt").open() as f:
    for row in f:
        if '"sw14_' in row or '"sw15_' in row:
            _, seconds, key, _ = row.split()
            tag = key.strip('"')[-4:]
            if tag in shifts:
                records[tag].add(float(seconds))


def pairs(group):
    for x, y in combinations(group[3:], 2):
        tags = [group[:3] + x, group[:3] + y]
        series, starts = {}, []
        for tag in tags:
            own = sorted(records[tag])
            if tag == "078c":
                own = [s for s in own if (s >= 16376 if y == "d" else s <= 16316)]
            z = series[tag] = [s + shifts[tag] for s in own]
            for i in range(len(z) - 9):
                if z[i + 9] - z[i] < 60 and (i == 0 or z[i] - z[i - 1] > 300):
                    starts.append((z[i], tag))
        starts.sort()
        i = 0
        while i + 1 < len(starts):
            (t, a), (u, b) = starts[i : i + 2]
            i += 1
            if a == b or u - t > 600 or min(t - series[k][0] for k in tags) < 300:
                continue
            if bisect_left(series[b], t - 3) != bisect_left(series[b], t - 300):
                continue
            i += 1
            yield t, a, u, b


def down(tag, mark):
    if tag not in profiles:
        return None
    clock, p = profiles[tag]
    i = bisect_right(clock, mark) - 1
    assert 0 <= mark - clock[i] < 0.1 and p[i] >= 10
    j = i
    while j > 0 and p[j - 1] >= 10:
        j -= 1
    assert j > 0 and np.isfinite(p[j - 1 : i + 1]).all()
    assert wear[tag][0] <= (j - 1) / 10 < i / 10 <= wear[tag][1]
    assert not (tag == "078c" and (j - 1) / 10 < 16376 and i / 10 > 16316)
    return clock[j]


def check_minute(tag, lower, upper):
    # Independent sweep. Each mark counts for end times in (mark,mark+60].
    marks = [s + shifts[tag] for s in records[tag] if lower - 60 <= s + shifts[tag] <= upper]
    trials = [lower, upper]
    for s in marks:
        for edge in [s, s + 60]:
            if lower <= edge < upper:
                trials.extend([edge, np.nextafter(edge, np.inf)])
    result = [sum(t < q <= t + 60 for t in marks) for q in trials]
    print(tag, "third range", min(result), max(result))


seen = set()
for g in ["119ab", "061bc", "078abc", "078cd", "090ab", "091ab"]:
    for first, a, second, b in pairs(g):
        left, right = down(a, first), down(b, second)
        if right is None:
            print(a, b, "no B pressure")
            continue
        assert (b, right) not in seen
        seen.add((b, right))
        print(
            a,
            b,
            "gap",
            round(second - first, 4),
            "B-first",
            round(float(right - first), 3),
            "B-A",
            "-" if left is None else round(float(right - left), 2),
        )
        if g == "078abc":
            check_minute("078b", right - 6.1, right + 5)
        if g == "078cd":
            check_minute("078a", right + 9 - 6.1, right + 17 + 5)
