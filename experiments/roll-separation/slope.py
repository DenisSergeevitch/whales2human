"""Bound continuous allocations. The optimizer proposes, exact arithmetic checks."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import pairwise
from math import ceil
from pathlib import Path
from statistics import mean
import sys

from scipy.optimize import linprog
from scipy.sparse import coo_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import CAP, FORK, ROOT, TAGS, panel, rows


def mesh(events):
    corners = sorted({x for a, b, c in events for x in (a, a+F(1, 4), b-F(1, 4), b)})
    times = [corners[0]]
    for a, b in pairwise(corners):
        n = ceil(20 * (b-a))
        times.extend(a + j*(b-a)/n for j in range(1, n+1))
    return times


def component(events):
    """One connected set of trimmed supports, all on a common clock."""
    t = mesh(events)
    index = {x: k for k, x in enumerate(t)}
    at = defaultdict(list)
    objective, limits, constraints = [], [], []
    # One variable for each interior knot of each event. End values are zero.
    for a, b, c in events:
        last = None
        for k in range(index[a]+1, index[b]+1):
            current = None
            if k < index[b]:
                current = len(objective)
                at[k].append(current)
                objective.append(c*(t[k+1]-t[k-1])/2)
            for sign in (-1, 1):
                if last is not None:
                    constraints.append((len(limits), last, -sign))
                if current is not None:
                    constraints.append((len(limits), current, sign))
                limits.append(4*(t[k]-t[k-1]))
            last = current

    r, s, v = zip(*constraints)
    slope = coo_matrix((v, (r, s)), shape=(len(limits), len(objective)))
    slots = [(k, i) for k, ids in at.items() for i in ids]
    r, s = zip(*slots)
    balance = coo_matrix(([1]*len(slots), (r, s)), shape=(len(t), len(objective)))
    result = linprog([-float(x) for x in objective], slope, list(map(float, limits)),
                     balance, [0]*len(t), bounds=(-1, 1), method="highs")
    if not result.success:
        raise ArithmeticError(result.message)

    z = [F(round(float(x)*10**10), 10**10) for x in result.x]
    for ids in at.values():
        z[ids[-1]] -= sum(z[i] for i in ids)
        assert sum(z[i] for i in ids) == 0
    # Compute any necessary common contraction without float arithmetic.
    increments = [F(0)]*len(limits)
    for j, i, sign in constraints:
        increments[j] += sign*z[i]
    scale = max(1, max(map(abs, z)), max(x/v for x, v in zip(increments, limits)))
    assert all(x <= scale*v for x, v in zip(increments, limits))
    assert max(map(abs, z)) <= scale
    lower = sum(x*c for x, c in zip(z, objective)) / scale

    # The midpoint cap is the average cap on this mesh piece. Each event
    # is free to use that average, without having to meet the next piece.
    upper = F(0)
    for p, q in pairwise(t):
        m = (p+q)/2
        active = [(c, min(1, 4*(m-a), 4*(b-m))) for a, b, c in events if a < m < b]
        upper += (q-p) * min(sum(abs(c-d)*cap for c, cap in active) for d in {c for c, _ in active})
    assert 0 <= lower <= upper
    return lower * CAP / 5, upper * CAP / 5


def bracket(schedule):
    groups = []
    for s, c in sorted(schedule.values()):
        start, stop = s+F(1, 20), s+F(99, 20)
        if not groups or groups[-1][-1][1] <= start:
            groups.append([])
        groups[-1].append((start, stop, c))
    bounds = [component(g) for g in groups if any(c for _, _, c in g)]
    return tuple(map(sum, zip(*bounds)))


def tests():
    # Two opposite weights can only trade inside the overlap. Optimal
    # slopes give exactly one trapezoid there, zero outside it.
    for gap in (0, 3, 5):
        lo, hi = bracket({1: (F(0), 1), 2: (F(gap), -1)})
        truth = max(0, F(465, 100)-gap)*2*CAP/5
        assert lo <= truth <= hi and truth-lo < F(1, 10**8)
    print("Trapezoid and disjoint checks passed")


def main(table):
    with (ROOT / "behaviour-labels/deployments.csv").open(encoding="utf-8-sig") as f:
        bounds = {row["tag"][-4:]: (int(row["on_whale_s"]), int(row["off_whale_s"]))
                  for row in csv.DictReader(f) if row["tag"][-4:] in TAGS}
    results = {}
    for tag, marks in rows(table).items():
        counts, schedule, _ = panel(marks, bounds[tag])
        lo, hi = results[tag] = bracket(schedule)
        print(tag, counts["cells"], f"{float(lo):.9f} {float(hi):.9f}", flush=True)
    groups = {"all": set(), **{"-"+t: {t} for t in TAGS},
              "-FORK": FORK, "-drift": {"061b", "090b"}}
    checks = []
    for name, skip in groups.items():
        subset = (v for t, v in results.items() if t not in skip)
        lo, hi = tuple(map(mean, zip(*subset)))
        checks.append((lo, hi))
        print(name, f"{float(lo):.9f} {float(hi):.9f}")
    for j, name in enumerate(("lower", "upper")):
        limit = F(12, 1000)
        n = sum(a[j] >= limit for a in results.values())
        print(name, n, "dates, gate", n >= 4 and all(a[j] >= limit for a in checks))


if __name__ == "__main__":
    tests()
    if len(sys.argv) > 1:
        main(Path(sys.argv[1]))
