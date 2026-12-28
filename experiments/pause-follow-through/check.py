"""Independent nominal recount of the ten cases. Run after score.py verifies files."""

import sys
from itertools import pairwise
from math import fsum
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

# Local time in centiseconds. Intersect historical limits and buffered wear.
PAIRS = [
    ("sw14_119a", "sw14_119b", 187017, (727, 33333), (30, 31542)),
    ("sw15_061b", "sw15_061c", 383384, (30, 26708), (30, 21713)),
    ("sw15_078a", "sw15_078b", 122422, (30, 35508), (672, 18900)),
    ("sw15_090a", "sw15_090b", 144972, (30, 36821), (30, 32393)),
]
BAD = {"119b": [(10202, 10223), (28188, 28208)], "078a": [(39981, 40001)], "078b": [(35230, 35286)]}


def span_ok(tag, pressure, limits, left, right):
    low, high = limits
    if left < low * 10 or right > min(high * 10, len(pressure) - 301):
        return False
    if any(left <= b and right >= a for a, b in BAD.get(tag[-4:], [])):
        return False
    values = pressure[left : right + 1]
    return np.isfinite(values).all() and np.max(np.abs(np.diff(values))) <= 5


def delay_peak(a, b):
    # Direct enumeration instead of a matrix search. Count ties with multiplicity.
    lags = sorted(int(x - y) for x in a for y in b if abs(x - y) <= 3_000_000_000)
    if not lags:
        return 0
    left = best = 0
    for right, value in enumerate(lags):
        while value - lags[left] > 4_000_000:
            left += 1
        best = max(best, right - left + 1)
    return best


def clock(tag, p, limits, lag, t):
    """Trace backwards from issue. Only count contiguous runs bounded at both ends."""
    points = {}
    for tick in range(t, -1, -30):
        j = (100 * tick - lag) // 10
        if span_ok(tag, p, limits, j - 9, j):
            points[tick] = fsum(p[j - 9 : j + 1]) / 10
    durations = []
    latest = None
    for start in sorted(points):
        if points.get(start - 30, 30) >= 30 or points[start] < 30:
            continue
        end = start
        while end in points and points[end] >= 30:
            end += 30
        if max(points[k] for k in range(start, end, 30)) < 150:
            continue
        stop = min(end, t)
        if not span_ok(
            tag, p, limits, (100 * (start - 30) - lag) // 10 - 9, (100 * stop - lag) // 10
        ):
            continue
        if end > t:
            latest = t - start
        elif end in points:
            durations.append(end - start)
    left = median(durations) - latest if durations and latest is not None else None
    return latest, left


def check(folder):
    tags = {t: [] for pair in PAIRS for t in pair[:2]}
    with (folder / "clall.txt").open("rb") as f:
        for line in f:
            if b'"sw14_' in line or b'"sw15_' in line:
                _, time, label, _ = line.split()
                tag = label.strip(b'"').decode()
                if tag in tags:
                    tags[tag].append(float(time))
    result = []
    for first, second, lag, w1, w2 in PAIRS:
        offset = {first: 0, second: lag}
        limits = {first: w1, second: w2}
        z = {
            t: loadmat(folder / "S06" / (t + "prh10.mat"), variable_names=["p"])["p"]
            .astype(float)
            .flatten()
            for t in offset
        }
        # Bin marks by the right endpoint of their half minute.
        slots = {t: {} for t in offset}
        for t, stream in slots.items():
            for s in set(tags[t]):
                time = s + offset[t] / 100
                end = 30 * int(np.ceil(time / 30))
                stream.setdefault(end, []).append(round(time * 1e9))
        for a, b in ((first, second), (second, first)):
            for tick in sorted(slots[a]):
                t = tick + 30
                if tick < 150 or t in slots[a]:
                    continue
                prev = slots[a][tick]
                other = slots[b].get(tick, [])
                recent = slots[b].get(t, [])
                if min(len(prev), len(other)) < 10 or len(recent) < 5:
                    continue
                ix = {k: (100 * t - offset[k]) // 10 for k in offset}
                if not all(span_ok(k, z[k], limits[k], ix[k] - 1809, ix[k]) for k in offset):
                    continue
                if not span_ok(b, z[b], limits[b], ix[b] - 9, ix[b] + 1800):
                    continue
                levels = {}
                for tag in (a, b):
                    for step in range(-2, (4 if tag == b else 1)):
                        j = ix[tag] + 300 * step
                        levels[tag, step] = fsum(z[tag][j - 9 : j + 1]) / 10
                if min(levels[a, 0], levels[b, 0]) < 150:
                    continue
                if max(levels[b, -1], levels[b, -2]) - levels[b, 0] > 5:
                    continue
                depths = [levels[b, 0]] + [
                    fsum(z[b][j - 9 : j + 1]) / 10 for j in range(ix[b] + 600, ix[b] + 1801, 600)
                ]
                rises = [p - q for p, q in pairwise(depths)]
                # Descriptive only, after the audit. No change to eligibility.
                if rises[0] >= 20:
                    series = [
                        fsum(z[b][j - 9 : j + 1]) / 10
                        for j in range(ix[b] - 600, ix[b] + 601, 100)
                    ]
                    changes = [round(x - y, 2) for x, y in pairwise(series)]
                    print(b[-4:], t, "10 s gains before", *changes[:6], "after", *changes[6:])
                peak = delay_peak(prev, other + recent)
                n = min(len(prev), len(other) + len(recent))
                rotated = 0
                end = t * 10**9
                for shift in range(1, 60):
                    wrapped = [
                        end - (end - v - shift * 10**9) % (60 * 10**9) for v in other + recent
                    ]
                    m = delay_peak(prev, wrapped)
                    rotated += m >= 4 and 5 * m >= n
                print(
                    b[-4:],
                    t,
                    "age/left",
                    *clock(b, z[b], limits[b], offset[b], t),
                    "peak/shorter",
                    peak,
                    n,
                    "copy",
                    peak >= 4 and 5 * peak >= n,
                    "rotations",
                    rotated,
                    "steps",
                    *(round(x, 2) for x in rises),
                )
                result.append((rises[0] >= 20, min(rises) >= 20))
    print("covered cues, short, sustained", len(result), *map(sum, zip(*result)))
    assert (len(result), *map(sum, zip(*result))) == (10, 2, 1)


if __name__ == "__main__":
    check(Path(sys.argv[1]))
