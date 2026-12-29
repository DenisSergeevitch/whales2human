"""Check structural identifiability and compare with small unreduced programs."""
from collections import Counter
from fractions import Fraction as F
from itertools import product

import numpy as np
from scipy.optimize import linprog

from bounds import ALL, Problem
from panel import active


def visible_rank(date):
    """Rank on times without class 2 and the effect of adding the contrast."""
    rows = []
    for events in active(date).values():
        if all(j < 100 for j, c in events):
            rows.append(Counter(j for j, c in events))
    pivots = {}

    def add(row):
        while row:
            i = min(row)
            if i not in pivots:
                pivots[i] = {j: F(x, row[i]) for j, x in row.items()}
                return
            scale = row[i]
            for j, x in pivots[i].items():
                row[j] = row.get(j, 0) - scale*x
                if not row[j]:
                    del row[j]

    for row in sorted(rows, key=len):
        add(dict(row))
        if len(pivots) == 100:
            break
    rank = len(pivots)
    add({j: 1 if j < 50 else -1 for j in range(100)})
    return len(rows), rank, len(pivots)


def direct(events, mask, u, v):
    """One variable per contribution. Enforce the class ranges directly."""
    # Each artificial call has 50 lags.
    n = 50*len(events)
    objective = np.zeros(n)
    rows, rhs = [], []
    for i, (r, k, c) in enumerate(events):
        indices = np.arange(50) + 50*i
        objective[indices] = -float(c)
        for j in range(i):
            if events[j][1] == k:
                for a, b in zip(indices, np.arange(50) + 50*j):
                    row = np.zeros(n)
                    row[a], row[b] = 1, -1
                    rows.extend((row, -row))
                    rhs.extend([float(2*u*mask[k])]*2)
    for t in active(events):
        row = np.zeros(n)
        for i, (r, k, c) in enumerate(events):
            if 0 <= t-r < 50:
                row[50*i+t-r] = 1
        rows.extend((row, -row))
        rhs.extend([float(v)]*2)
    out = linprog(objective, rows, rhs, bounds=(-1, 1))
    assert out.success
    return -out.fun/50


def artificial():
    calls = [(0, 0, F(1)), (25, 1, F(-1)), (40, 0, F(0)), (5, 2, F(0))]
    count = 0
    for dates, mask in product(([calls], [calls[:2]]), (ALL, (0, 0, 1), (1, 1, 0))):
        compact = Problem(dates, mask)
        for u, v in [(0, 0), (1, 0), (F(1, 10), F(1, 10)), (F(1, 4), F(1, 2))]:
            lo, hi, *_ = compact.solve(u, v)
            test = direct(dates[0], mask, u, v)
            assert float(lo)-1e-8 <= test <= float(hi)+1e-8
            count += 1
    print("artificial comparisons", count, "mismatches 0")
