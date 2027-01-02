"""Could the four other rich Hawaii encounters show the gap between close and wider whales? Local pairs only: no lag under 3 s is read.

Calls, screens and the echo filter of T-1437 (near_join.py, @ponikarovskii), angles as in T-1475 (hawaii_within_group_join.py, @svetamorag).
"""
import math
import sys
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import hawaii_within_group_join as H                                   # noqa: E402
import near_join as N                                                  # noqa: E402

APART = .4                                                             # ms of delay. Closer calls may be one direction
WINDOW = .95 / 7                                                       # within 0.05 to 1 s over 3 to 10 s
CLOSE, WIDE = (.68, .928), (1.64, .832)                                # ratio to be found and share K that the finder keeps, both from our page
BIG, LINE, TRIES = 8, .025, 4000


def angle(delay):
    return math.degrees(math.acos(max(-1., min(1., -delay * H.SOUND_M_PER_MS / H.ARM_M))))


def local(calls):
    """pairs of calls that start 3 to under 10 s apart, 1.5 to under 4 and 4 to under 15 degrees apart"""
    n = [0, 0]
    for i, a in enumerate(calls):
        for b in calls[i + 1:]:
            lag = b[0] - a[0]
            if lag >= 10:
                break
            far = abs(angle(a[2]) - angle(b[2]))
            if lag >= 3 and abs(a[2] - b[2]) >= APART and 1.5 <= far < 15:
                n[far >= 4] += 1
    return n


def few(a, n, k, total):
    """one-sided p of a or fewer near pairs among the n close ones, if k near pairs fall on all pairs alike"""
    return sum(comb(k, x) * comb(total - k, n - x) for x in range(max(0, n + k - total), a + 1)) / comb(total, n)


def found(close, wide, rng):
    """share of made-up studies in which the gap shows. Counts are Poisson and pairs independent, so this is the best case"""
    hits = 0
    for _ in range(TRIES):
        a, b = rng.poisson(close * WINDOW * CLOSE[0] * CLOSE[1]), rng.poisson(wide * WINDOW * WIDE[0] * WIDE[1])
        m, n = rng.poisson(close), rng.poisson(wide)
        hits += few(a, a + m, a + b, a + b + m + n) <= LINE if a + m and b + n else 0
    return hits / TRIES


rng, total = np.random.default_rng(1), np.zeros(2, int)
for day, calls in sorted(N.load("near-join-calls.csv").items()):
    n = local(calls)
    total += n
    print(f"{day}: {len(calls)} calls, local pairs {n[0]} at 1.5 to 4 degrees, {n[1]} at 4 to 15")
print(f"four encounters together: {total[0]} and {total[1]}. 19 July (T-1475): 82 and 124")
print(f"a gap of {CLOSE[0]} against {WIDE[0]} is found (one-sided {LINE}) in")
for times in (1, 2, 4, 6, BIG):
    print(f"  {found(*(times * total), rng):.0%} of made-up studies with {times * total[0]} and {times * total[1]} local pairs")
