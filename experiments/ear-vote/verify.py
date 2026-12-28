"""Recount from exported emission times and positions using the standard library."""
import csv
import sys
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from itertools import permutations
from math import dist
from pathlib import Path
from statistics import mean

# Positions from echo-ears/after.py, SEVERAL. Arrival tables already share a clock.
xyz = dict(A=(18501.34, 9494.38, 1687.63), B=(10447.48, 4244.37, 1677.27),
           C=(14119.88, 3034.43, 1627.08), E=(12557.48, 7471.71, 1670.99),
           F=(17691.59, 1975.28, 1633.92))
arrivals = defaultdict(list)
path = Path(__file__).resolve().parents[1] / "echo-ears" / "arrivals_several.csv"
with path.open() as f:
    for row in csv.DictReader(f):
        arrivals[row["microphone"]].append(float(row["s"]))
for values in arrivals.values():
    values.sort()


def hit(series, t):
    i = bisect_left(series, t)
    return any(abs(v - t) <= .012 for v in series[max(0, i-1):i+1])


def excess(channel, times, shift):
    def hits(dt):
        return sum(hit(arrivals[channel], t + shift + dt) for t in times)
    return Fraction(4 * hits(0) - sum(hits(i) for i in (-2, -1, 1, 2)), 4 * len(times))


groups = defaultdict(lambda: defaultdict(list))
with open(sys.argv[1]) as f:
    for r in csv.DictReader(f):
        emitted = float(r["emission"])
        assert 0 <= emitted < 1200 and int(r["minute"]) == int(emitted // 60)
        key = (int(r["track"]), int(emitted // 60))
        fit = r["fit"]
        target = groups[fit][key]
        point = tuple(float(r[k]) for k in "XYZ")
        times = {m: emitted + dist(point, xyz[m]) / 1495 for m in xyz if m not in fit}
        if all(2 <= t < 1196 for t in times.values()):
            target.append(times)

results = defaultdict(list)
print("fit selector judge sparse eligible selected count_rate fourth_rate shifted_rate")
for selector, judge in permutations(xyz, 2):
    fit = "".join(sorted(set(xyz) - {selector, judge}))
    ranks, score = {}, {}
    for key, events in groups[fit].items():
        if len(events) < 10:
            continue
        x = [e[selector] for e in events]
        ranks[key] = (len(x), excess(selector, x, 0), excess(selector, x, .5))
        score[key] = excess(judge, [e[judge] for e in events], 0)
    n = len(score) // 2
    assert n, f"Insufficient support on {fit}"
    def retained(i):
        order = sorted(score, key=lambda k: (-ranks[k][i], k))
        return mean(score[k] for k in order[:n])
    rates = [retained(i) for i in range(3)]
    results[judge].append(rates)
    print(fit, selector, judge, len(groups[fit])-len(score), len(score), n,
          *(f"{float(v):.9f}" for v in rates))

print("judge fourth_minus_count_pp shifted_minus_count_pp")
for m in [*xyz, "overall"]:
    rows = results[m] if m in xyz else sum(results.values(), [])
    print(m, *(f"{float(mean(r[i]-r[0] for r in rows)*100):.9f}" for i in (1, 2)))
