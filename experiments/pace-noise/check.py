"""Recount real rows and J from the text tables without importing either scorer."""

from bisect import bisect_left
from collections import defaultdict
from functools import cache
from itertools import accumulate, pairwise, permutations
from math import log
from pathlib import Path
from statistics import median

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def recount(date, tracks):
    levels = {}
    t = 0
    for part in sorted((ROOT / "coda-loudness/clicks").glob(date + "-*.txt")):
        for record in part.read_text().split():
            delta, _, level = map(int, record.split("/"))
            t += delta
            assert t not in levels
            levels[t] = level
    times, angles, bins = {}, {}, defaultdict(set)
    for k, (ticks, ways) in tracks.items():
        times[k, False] = [v / 100000 for v in ticks]
        times[k, True] = [v / 100000 for v in ticks if levels[v] >= 1000]
        for v in ticks:
            bins[v // 1000000].add(k)
        angles[k] = ways

    @cache
    def measure(k, j, strong):
        x = times[k, strong]
        n = bisect_left(x, (j + 1) * 10)
        gaps = [b - a for a, b in pairwise(x[:n])]

        def bin_value(start):
            good = []
            for h in range(bisect_left(x, start), min(n - 1, bisect_left(x, start + 10))):
                m = median(gaps[max(0, h - 5) : h + 6])
                if 0.3 < m < 2 and 0.75 < gaps[h] / m < 1.25:
                    good.append(gaps[h])
            return log(median(good)) if len(good) >= 5 else None

        return bin_value(10 * j), bin_value(10 * j - 10), np.array(gaps)

    def history(k, j, strong):
        now, prev, gaps = measure(k, j, strong)
        if len(gaps) >= 17 and None not in (now, prev) and abs(now - prev) <= 0.3:
            return [now - prev, now], gaps

    def copied(x, z):
        i, h = np.where(abs(x[:, None] - z) < 0.0015)
        runs = defaultdict(list)
        for a, b in zip(i, h):
            if abs(a - b) <= 25:
                runs[a - b].append(a)
        return any(
            v - u <= 11 and min(len(x) - max(s, 0), len(z) + min(s, 0)) >= 12
            for s, hits in runs.items()
            for u, v in zip(hits, hits[9:])
        )

    @cache
    def row(j, a, b, strong):
        x, z = history(a, j, strong), history(b, j, strong)
        if x and z:
            future = measure(b, j + 1, strong)[0]
            if future is not None and abs(future - z[0][1]) <= 0.3 and not copied(x[1], z[1]):
                return [future - z[0][1], *x[0], *z[0]]

    for j, ids in sorted(bins.items()):
        scene = sum(measure(k, j, False)[0] is not None for k in ids)
        ready = [k for k in sorted(ids) if j in angles[k] and j - 1 in angles[k]]
        for a, b in permutations(ready, 2):
            sep = abs(sum(angles[a][h] - angles[b][h] for h in (j - 1, j))) / 40000
            if sep >= 0.5 and (full := row(j, a, b, False)):
                change = (angles[b][j] - angles[b][j - 1]) / 20000
                yield [*full, 1, scene, change, sep], row(j, a, b, True)


days = defaultdict(dict)
for line in (ROOT / "beat-pace-trains.txt").read_text().splitlines():
    left, right = line.split("|")
    day, track, *gaps = left.split()
    start, *values = right.split()
    days[day][track] = (
        list(accumulate(map(int, gaps))),
        {j: int(v) for j, v in enumerate(values, int(start)) if v != "-"},
    )

samples = {day: list(recount(day, records)) for day, records in days.items()}
for day, rows in samples.items():
    train = np.array([x for d, group in samples.items() if d != day for x, _ in group])

    def regress(start, train=train):
        x = train[:, start:]
        return np.linalg.solve(x.T @ x, x.T @ train[:, 0])

    beta = regress(1)
    full, strong = zip(*[(x, y) for x, y in rows if y])
    x, s = np.array(full), np.array(strong)
    delta = x[:, :5] - s
    cue = delta[:, 1:3] @ beta[:2]
    residual = delta[:, 0] - delta[:, 3:5] @ beta[2:4]
    baseline = x[:, 0] - x[:, 3:] @ regress(3)
    print(day, len(rows), len(full), "J %.8f" % (200 * (cue @ residual) / (baseline @ baseline)))
