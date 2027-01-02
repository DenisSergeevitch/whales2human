"""Post hoc checks on the tail bounds, using the independent score reconstruction."""
from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from independent import EDGES, S, times, veto, windows, zscores

GRID = 4096
MARCH = "15_078"


def scores(path):
    clicks = times(path)
    masks = veto(clicks)
    levels = {k: windows(v, masks[k])[0] for k, v in clicks.items()}
    assert S == sorted(S) and S == [-x for x in reversed(S)]
    days = {}
    for day, a, b, dt in EDGES:
        x, y = levels[day + a], levels[day + b]
        f, r = zscores(x, y, dt, 0), zscores(y, x, -dt, 0)
        actual = (f[-1] + r[-1]) / 2
        same = (f[:-1] + r[:-1]) / 2
        flipped = (f[:-1] + r[:-1][::-1]) / 2
        days.setdefault(day, []).append((actual, same, flipped))
    return days


def exact(x):
    return Fraction.from_float(float(x))


def convolution(rows):
    """Round up on each edge. Return minimum tick and integer upper-tail counts."""
    raw = np.ones(1, dtype=np.int64)
    start, total = 0, 1
    for row in rows:
        total *= len(row)
        if total > np.iinfo(np.int64).max:
            raise OverflowError("unrepresentable mass")
        a = np.array([ceil(GRID * exact(y)) for y in row], dtype=np.int64)
        start += int(a.min())
        target = np.zeros(len(raw) + int(a.max() - a.min()), dtype=np.int64)
        ticks, counts = np.unique(a - a.min(), return_counts=True)
        for tick, n in zip(ticks, counts):
            target[tick:tick + len(raw)] += raw * n
        raw = target
        if raw.min() < 0 or sum(map(int, raw)) != total:
            raise ArithmeticError("lost mass")
    return start, np.append(raw[::-1].cumsum()[::-1], np.int64(0))


def controls(rows, target):
    start, count = convolution(rows)
    k = ceil(target * GRID) - start
    low = count[min(max(k + len(rows), 0), len(count) - 1)]
    high = count[min(max(k, 0), len(count) - 1)]
    lockstep = sum(sum(map(exact, column)) >= target for column in zip(*rows))
    print(f"tail {low/count[0]:.10f} to {high/count[0]:.10f}, lockstep {lockstep}/{len(S)}")


def certificate(edges, other, threshold):
    """Price every shift in the dual, then check every constraint with integers."""
    labels = [(a, b) for day, a, b, _ in EDGES if day == MARCH]
    assert labels == [("a", "b"), ("b", "c"), ("a", "c"), ("c2", "d")]
    abc = [tuple(exact(v) / 4 for v in row) for row in edges]
    n = len(S)
    pos = {v: i for i, v in enumerate(S)}
    triples = [(i, j, pos[a+b]) for (i, a), (j, b) in product(enumerate(S), repeat=2)
               if a + b in pos]
    start, count = convolution(other)
    t = np.array([ceil((threshold - sum(abc[k][v] for k, v in enumerate(ijk))) * GRID)
                  - start for ijk in triples])
    r = np.arange(len(triples)).repeat(3)
    c = (np.array(triples) + [0, n, 2*n]).ravel()
    matrix = coo_matrix((np.ones(len(r)), (r, c)), shape=(len(triples), 3*n)).tocsr()
    print("dual constraints", len(triples), "independent combinations", count[0])
    mass, q = int(count[0]), 2**40
    for key, cut, sign in [("lower", t + len(other), 1), ("upper", t, -1)]:
        cost = count[cut.clip(0, len(count) - 1)]
        fit = linprog(-np.ones(3*n), A_ub=matrix, b_ub=sign * cost / mass,
                      bounds=(None, None), method="highs",
                      options={"primal_feasibility_tolerance": 1e-9,
                               "dual_feasibility_tolerance": 1e-9})
        if not fit.success:
            raise ArithmeticError(fit.message)
        prices = [floor(q * exact(z)) for z in fit.x]
        # Subtract the largest violation (if any) from every first-edge price.
        # Any feasible coupling allocates exactly one unit of mass to this edge.
        excess = max(0, max((prices[i] + prices[n+j] + prices[2*n+k]) * mass
                            - sign * int(cost[h]) * q
                            for h, (i, j, k) in enumerate(triples)))
        bound = sign * (Fraction(sum(prices), q*n) - Fraction(excess, mass*q))
        print(f"{key}: {float(bound):.12f}, price adjustment {excess/(mass*q):.3g}")


def affine(edges, others, target):
    """Allow any dependence among March edges while preserving marginal shifts."""
    start, count = convolution(others)
    k = ceil(target * GRID) - start + len(others)
    mean = sum(exact(x) for row in edges for x in row) / (4 * len(S))
    low = floor(GRID * sum(exact(min(row)) for row in edges) / 4)
    high = floor(GRID * sum(exact(max(row)) for row in edges) / 4)
    mass = int(count[0])
    # For z = floor(GRID*y), tail >= count[k-z]/mass and y < (z+1)/GRID.
    numerator = min(int(count[min(max(k-z, 0), len(count)-1)]) * 100 * GRID
                    - (z+1)*mass for z in range(low, high+1))
    bound = Fraction(numerator, 100*GRID*mass) + mean/100
    print("March ticks", low, high, "independent combinations", mass)
    print(f"tail lower bound with unrestricted March dependence {float(bound):.12f}")


def main(days):
    target = sum(exact(np.mean([z[0] for z in items])) for items in days.values())
    print(f"sum of observed date scores {float(target):.12f}")
    for i, key in [(1, "same sign"), (2, "reversed without closure")]:
        print(key, end=" ")
        controls([np.mean([z[i] for z in items], axis=0) for items in days.values()], target)
    parts = [z[2] for z in days[MARCH]]
    others = [x[0][2] for day, x in days.items() if day != MARCH]
    assert len(parts) == 4 and len(others) == 7
    affine(parts, others, target)
    certificate(parts[:3], others + [parts[3] / 4], target)


if __name__ == "__main__":
    main(scores(Path(sys.argv[1])))
