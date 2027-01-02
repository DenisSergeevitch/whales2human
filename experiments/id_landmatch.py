"""Optimistic pooled bound on the angular rule, using the rejection folds."""
import csv
import datetime
from decimal import Decimal
import gzip
import hashlib
import math
import sys
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != 'c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee':
    raise ValueError("Unexpected two-landers input")
tracks = {}
with gzip.open(path, 'rt') as f:
    for idx, row in enumerate(csv.DictReader(f)):
        a, b = row['recording_384'], row['recording_705']
        t = Decimal(row['time'])
        day = datetime.datetime.fromtimestamp(int(t), datetime.timezone.utc).strftime('%Y%m%d')
        assert day == a.split('.')[1][:8]
        key = (day, a, b, row['whale'])
        tracks.setdefault(key, []).append((t, idx, float(row['bearing_384']), float(row['bearing_705']),
                                             float(row['distance_384']), float(row['distance_705'])))


def circular(degrees):
    angles = list(map(math.radians, degrees))
    x, y = mean(map(math.cos, angles)), mean(map(math.sin, angles))
    assert math.hypot(x, y) > 1e-10
    return math.degrees(math.atan2(y, x))


turn = {k: circular(b-a for _, _, a, b, *_ in v) for k, v in tracks.items()}


def evaluate(panel, metric):
    results = []
    ties = 0
    for k, rows in panel.items():
        excluded = {f for j in panel if j[0] == k[0] for f in j[1:3]}
        rotation = circular(turn[j] for j in panel if excluded.isdisjoint(j[1:3]))
        for t, _, a, b, r, s in sorted(rows):
            def error(angle, distance):
                if metric == 'range':
                    return abs(math.log(distance/r))
                return abs(math.remainder(angle-a-rotation, 360))

            rivals = []
            for j, candidates in panel.items():
                if j == k or j[:3] != k[:3]:
                    continue
                choices = sorted((abs(u-t), i, u, v, d) for u, i, _, v, _, d in candidates
                                 if abs(u-t) <= 30)
                if choices:
                    if choices[0][2] != min(c[2] for c in choices if c[0] == choices[0][0]):
                        ties += 1
                    rivals.append(error(*choices[0][3:]))
            if not rivals:
                continue
            direct = error(b, s)
            assert sum(u == t for u, *_ in rows) == 1
            assert sum(abs(e-min(rivals)) <= 1e-10 for e in rivals) == 1
            assert abs(direct-min(rivals)) > 1e-10
            results.append((direct, min(rivals)))
            break
    n = len(results)
    grid = sorted({-1., 15., *(v for pair in results for v in pair)})
    scores = [(sum(a <= x and a < b for a, b in results),
               sum(b <= x for a, b in results), x) for x in grid]
    print(metric, "queries, changed tie breaks", n, ties)
    if metric == 'angle':
        print("intact issued", sum(min(a, b) <= 15 for a, b in results))
        print("correct, false after removal at 15 degrees", next(s[:2] for s in scores if s[2] == 15))
    print("max correct under 10% false", max(c for c, f, _ in scores if 10*f <= n))
    print("min false at half correct", min((f for c, f, _ in scores if 2*c >= n), default="infeasible"))


for subset in (tracks, {k: v for k, v in tracks.items() if k[0] < '20191105'}):
    for feature in ('angle', 'range'):
        evaluate(subset, feature)
