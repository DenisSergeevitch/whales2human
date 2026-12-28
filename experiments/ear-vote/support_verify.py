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


# Reuse the exact hit counter above from verify.py. Project to all five
# receivers before masking by only the two outside the fit.
groups = defaultdict(lambda: defaultdict(list))
with open(sys.argv[1]) as f:
    for r in csv.DictReader(f):
        fit, t = r["fit"], float(r["emission"])
        point = tuple(float(r[k]) for k in "XYZ")
        times = {m: t + dist(point, xyz[m]) / 1495 for m in xyz}
        if all(2 <= times[m] < 1196 for m in xyz if m not in fit):
            groups[fit][int(r["track"]), int(t // 60)].append(times)

rows, overlap, outside, windows = [], 0, 0, 0
for fit, segments in sorted(groups.items()):
    support, rates, shifted = {}, {}, {}
    for key, events in segments.items():
        if len(events) < 10:
            continue
        direct = {m: [e[m] for e in events] for m in xyz}
        rates[key] = {m: excess(m, direct[m], 0) for m in xyz}
        shifted[key] = {m: excess(m, direct[m], .5) for m in xyz if m not in fit}
        support[key] = mean(rates[key][m] for m in fit)
        for m in fit:
            for t in direct[m]:
                for shift in (-2, -1, 0, 1, 2):
                    center = t + shift + (1.4987 if m in "ABC" else 0)
                    windows += 1
                    outside += not (.012 <= center < 1199.988)
    n = len(support) // 2
    assert n
    def select(metric):
        return sorted(support, key=lambda k: (-metric(k), k))[:n]
    baseline = select(support.get)
    for fourth, fifth in permutations(sorted(set(xyz)-set(fit))):
        chosen = select(lambda k: rates[k][fourth])
        control = select(lambda k: shifted[k][fourth])
        overlap += len(set(chosen) & set(baseline))
        def evaluate(keys):
            return mean(rates[k][fifth] for k in keys)
        base = evaluate(baseline)
        rows.append((fifth, evaluate(chosen)-base, evaluate(control)-base,
                     base, n, (fourth in "ABC") == (fifth in "ABC")))

print("overlap", overlap, "of", sum(r[4] for r in rows))
print("outside recording per fitting window before reversal", outside, "of", windows)
print("group gain_pp shifted_gain_pp baseline_percent")
for m in [*xyz, "same", "different", "all"]:
    selected = [r for r in rows if r[0] == m or m == "all"
                or m == ("same" if r[5] else "different")]
    print(m, *(f"{float(mean(r[i] for r in selected)*100):.9f}" for i in (1, 2, 3)))
