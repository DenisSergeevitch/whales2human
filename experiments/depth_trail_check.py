"""T-798: independent score from the selected S01 row numbers."""
from collections import defaultdict
import csv
from decimal import Decimal
from functools import cache
from math import degrees, isclose
from pathlib import Path
from statistics import median, mean
import sys

from scipy.io import loadmat

root = Path(sys.argv[1])
with (root/"S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig") as f:
    calls = dict(enumerate(csv.DictReader(f), 2))
times = defaultdict(list)
for row in calls.values():
    times[row["REC"][2:6]].append(Decimal(row["TsTo"]))


@cache
def sensors(tag):
    path, = (root/"S06").glob(f"sw*_{tag}prh10.mat")
    return loadmat(path, squeeze_me=True, variable_names=["p", "pitch"])


def state(row, shift):
    tag = row["REC"][2:6]
    data = sensors(tag)
    end = Decimal(row["TsTo"])+shift
    i = int(10*end)
    def pressure(offset):
        return max(0., float(median(data["p"][i+offset-9:i+offset+1])))
    now, prev = pressure(0), pressure(-50)
    pitch = degrees(median(data["pitch"][i-9:i+1]))
    count = sum(end-10 <= t < end for t in times[tag])
    features = [now/5, (now-prev)/1.5, (prev-pressure(-100))/1.5, pitch/10, count/3]
    return features, now, pressure(50), prev


def trial(a, b):
    distances = []
    for lag in [0, *range(10, 181, 5)]:
        af, az, _, earlier = state(a, -lag)
        bf, bz, future, _ = state(b, 2-lag)
        vector = af+bf+[abs(az-bz)/2]
        if not lag:
            base, start, target, actual = vector, bz, earlier, future
        else:
            distance = sum(abs(x-y) for x, y in zip(base, vector))
            distances.append((distance, lag, future-bz))
    h = max(0., start+median(d for _, _, d in sorted(distances)[:5]))
    g, j = Decimal(b["ICI1"]), Decimal(b["ICI2"])
    even = abs(g-j) <= (g+j)/20
    new = (9*h+target)/10 if even else h
    return even, target, h, actual, abs(h-actual), abs(new-actual)


scores = defaultdict(list)
best = defaultdict(lambda: [0.])
counts = defaultdict(int)
for filename in sys.argv[2:]:
    for line in Path(filename).read_text().splitlines():
        if not line.startswith("trial "):
            continue
        fields = line.split()
        i, j = map(int, fields[3:5])
        even, target, h, truth, before, after = trial(calls[i], calls[j])
        assert even == (fields[8] == "True")
        assert all(isclose(x, float(fields[k]), abs_tol=1e-9, rel_tol=0)
                   for x, k in [(target, 11), (h, 13), (truth, 16)]), (i, j)
        print("errors", i, j, before, after)
        day = fields[1][:3]
        scores[day].append((before, after))
        counts[day] += even
        # Minimum total error for each count, with or without this row.
        update = abs((9*h+target)/10 - truth)
        prev = best[day]
        best[day] = [min(x+before, y+update) for x, y in
                     zip(prev+[float("inf")], [float("inf")]+prev)]
for day, rows in scores.items():
    print("verified", day, len(rows), *map(mean, zip(*rows)))
    curve = [total/len(rows) for total in best[day]]
    better = [i for i, value in enumerate(curve) if value < curve[0]]
    print("bound", day, counts[day], curve[counts[day]], min(curve), max(better, default="none"))
