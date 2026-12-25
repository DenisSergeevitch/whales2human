"""Upper limit on payoff for monotone response to absolute sine. Post hoc."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import math
import sys

import numpy as np


def data(path):
    rows = []
    dates = Counter()
    for line in path.read_text().splitlines():
        p = line.split()
        if p[0] != 'trial' or p[14] != 'ok':
            continue
        _, last, q, age, y, w = map(int, p[15:21])
        day = p[1]
        dates[day] += 1
        phase = Fraction((age+last) % q, q)
        # Distance to a zero in cycles orders abs(sin), including ties.
        strength = min(phase, 1-phase, abs(phase-Fraction(1, 2)))
        if strength:
            sign = 1 if phase < .5 else -1
            rows.append((day, strength, sign*(y-last), sign*(last-w)))
    # Integer weights keep date balance exact. Two gaps per prediction.
    lcm = math.lcm(*dates.values())
    grouped = defaultdict(list)
    for day, strength, a, b in rows:
        grouped[strength].extend([(a, lcm//dates[day]), (b, lcm//dates[day])])
    groups = [grouped[k] for k in sorted(grouped)]
    return groups, 2*len(dates)*lcm


def solve(path):
    groups, unit = data(path)
    grid = sorted({0, 10000} | {t for g in groups for t, _ in g if 0 < t < 10000})
    # For any level, charging one more us to a suffix costs its summed slope.
    # A slope can only increase with the level. It is optimal to drop rather
    # than add members as level grows. Verify that nesting explicitly.
    integral = 0
    end = len(groups)
    for i, (low, high) in enumerate(zip(grid, grid[1:])):
        cost = best = length = 0
        for n, g in enumerate(reversed(groups), 1):
            cost += sum(w if t <= low else -w for t, w in g)
            if cost < best:
                best = cost
                length = n
        assert length <= end
        end = length
        integral += best*(high-low)
        if i == 0:
            initial = best
    # Independent optimization. A flat run can be moved to a residual or
    # boundary (or joined to its neighbour) without increasing its cost.
    assert unit*10000 < 2**62
    x = np.array(grid, dtype=np.int64)
    dp = np.zeros_like(x)
    diff = []
    for g in groups:
        dp = np.minimum.accumulate(dp)
        for t, w in g:
            dp += w*(abs(x-t)-abs(t))
        diff.append(sum(w*(abs(1-t)-abs(t)) for t, w in g))
    assert int(min(dp)) == integral
    assert min(0, min(np.cumsum(diff[::-1]))) == initial
    print('profile', path.stem, len(groups), len(grid), initial/unit,
          -initial*10/unit, -integral/(unit*1000))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        solve(Path(p))
