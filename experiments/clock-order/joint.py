"""Joint block fits with certified rational inequalities. See joint-plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import DAYS, design, limits, matrix, read

RANGES = [F(11, 10), F(5, 4), F(3, 2), 2, 3, 4, 8, 16, None]
LABELS = ["1.1", "1.25", "1.5", "2", "3", "4", "8", "16", "free", "no fit"]


def blocks(rows):
    pairs, units = design(rows)
    retained = {}
    by_block = defaultdict(list)
    for p, (bout, _, _) in pairs.items():
        grid = matrix(*(rows[i].times for i in p))
        if min(map(abs, grid.values())) > 2:
            retained[p] = grid
            by_block[bout].append(p)
    known = {rows[p[0]].bout for p, q in units if p in retained and q in retained
             and limits(retained[p], retained[q])[0][0] > 2}
    for bout, group in by_block.items():
        counts = Counter((rows[i].focal, rows[i].form) for p in group for i in p)
        if max(counts.values()) > 1:
            yield bout, group, bout in known


def inequalities(rows, pairs, delta, shared, k, shifts=None, factors=None):
    """Each sparse row is a sum that must be strictly positive."""
    names = {}
    constraints = set()

    def var(key):
        return names.setdefault(key, len(names))

    def add(terms):
        row = defaultdict(int)
        for j, v in terms:
            row[j] += v
        constraints.add(tuple(sorted((j, v) for j, v in row.items() if v)))

    for p in pairs:
        marks = []
        if k is not None:
            speed = var(("speed", p))
            add([(speed, 1)])
        if shifts:
            # Post hoc. shift = u times the constant offset applied to B (seconds).
            shift = var(("shift", p))
            lo, hi = shifts[p]
            add([(shift, 1), (speed, -lo)])
            add([(speed, hi), (shift, -1)])
        for role, line in enumerate(p):
            c = rows[line]
            # Post hoc alternative. Give each template its observed duration as scale.
            length = 1
            if factors is not None:
                length = (c.times[-1] - c.times[0]) / 1000 * factors.get(line, 1)
            onset = [(var(("offset", p)), 1)] if role and shared else []
            previous = []
            for j, time in enumerate(c.times):
                position = []
                if j:
                    position = [(var((role, c.form, j)), 1)]
                    add(position + [(x, -1) for x, v in previous])
                marks.append((role, time, [(x, length) for x, _ in position] + onset))
                previous = position
        for (r, t, left), (s, z, right) in permutations(marks, 2):
            if r != s and not shared:
                continue
            gap = (t - z - 2 * delta) / 1000  # seconds
            terms = left + [(x, -v) for x, v in right]
            if shifts and r != s:
                left_gap = gap + (r - s) * lo
                right_gap = gap + (r - s) * hi
                assert left_gap * right_gap >= 0
                slope = 1 if left_gap + right_gap > 0 else k
                terms.extend([(speed, -slope * gap), (shift, -slope * (r - s))])
            elif k is not None:
                terms.append((speed, -min(gap, k * gap)))
            elif gap <= 0:
                continue
            add(terms)
    return sorted(constraints), len(names)


def exact_dual(rows, support):
    """Recover a normalized dependence on the LP support by rational elimination."""
    eqs = defaultdict(dict)
    for i in support:
        for j, v in rows[i]:
            eqs[j][i] = F(v)
    equations = [(eq, F(0)) for eq in eqs.values()]
    equations.append(({i: F(1) for i in support}, F(1)))
    pivots = {}
    for eq, rhs in equations:
        while eq:
            i = min(eq)
            factor = eq.pop(i)
            if i not in pivots:
                pivots[i] = ({j: v / factor for j, v in eq.items()}, rhs / factor)
                break
            row, b = pivots[i]
            rhs -= factor * b
            for j, v in row.items():
                eq[j] = eq.get(j, 0) - factor * v
                if not eq[j]:
                    del eq[j]
        else:
            if rhs:
                return False
    weights = {}
    for i in sorted(pivots, reverse=True):
        eq, rhs = pivots[i]
        weights[i] = rhs - sum(v * weights.get(j, 0) for j, v in eq.items())
    total = defaultdict(int)
    for i, w in weights.items():
        for j, v in rows[i]:
            total[j] += w * v
    return (sum(weights.values()) == 1 and min(weights.values()) >= 0
            and not any(total.values()))


def certify(rows, n):
    values, columns, offsets = [], [], [0]
    for row in rows:
        for j, v in row:
            columns.append(j)
            values.append(float(v))
        offsets.append(len(values))
    m = len(rows)
    h = csr_matrix((values, columns, offsets), shape=(m, n))
    result = linprog(np.zeros(n), A_ub=-h, b_ub=-np.ones(m), bounds=(None, None))
    if result.success:
        x = [F(float(t)) for t in result.x]
        if all(sum(x[j] * v for j, v in row) > 0 for row in rows):
            return True
    dual = linprog(np.zeros(m), A_eq=vstack([h.T, csr_matrix(np.ones((1, m)))]),
                   b_eq=np.r_[np.zeros(n), 1.0],
                   options={"primal_feasibility_tolerance": 1e-10,
                            "dual_feasibility_tolerance": 1e-10})
    if dual.success:
        for tol in (1e-10, 0, 1e-7):
            support = [i for i, w in enumerate(dual.x) if w > tol]
            if exact_dual(rows, support):
                return False
    raise ArithmeticError("Missing exact certificate. Withhold the affected decision.")


def first_fit(rows, group, delta, shared):
    # Test adjacent K's at the boundary. Each larger K relaxes negative-gap rows.
    lo, hi = -1, len(RANGES)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if certify(*inequalities(rows, group, delta, shared, RANGES[mid])):
            hi = mid
        else:
            lo = mid
    return hi


def analyze(path, field, out):
    rows = read(path, field)
    table = []
    for bout, group, known in blocks(rows):
        record = [field, *bout, len(group), int(known)]
        for delta in (0, 2):
            a, b = [first_fit(rows, group, delta, shared) for shared in (False, True)]
            assert a <= b and a < len(RANGES)
            record.extend((a, b))
        assert record[6] >= record[8] and record[7] >= record[9]
        table.append(record)
        out.writerow(record[:6] + [LABELS[i] for i in record[6:]])
    print(field, "blocks / overlaps / known:", len(table), sum(r[4] for r in table),
          sum(r[5] for r in table))
    print("error K / separate fail / shared fail / extra blocks / extra date groups")
    for d, col in [(0, 6), (2, 8)]:
        for j, k in enumerate(LABELS[:-1]):
            alone = sum(r[col] > j for r in table)
            joint = sum(r[col+1] > j for r in table)
            extra = {DAYS[r[1]] for r in table if r[col] <= j < r[col+1]}
            print(d, k, alone, joint, joint - alone, len(extra))
            if d == 2 and k == "2":
                print("additional date groups:", sorted(extra))
    print("other unrestricted failures at 2 ms:",
          [r[1:4] for r in table if r[9] == len(RANGES) and not r[5]])


if __name__ == "__main__":
    with Path(sys.argv[2]).open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(["field", "tag", "rec", "bout", "overlaps", "known",
                      "separate0", "shared0", "separate2", "shared2"])
        for field in ("guy_coda_type", "decision_tree_coda_type"):
            analyze(Path(sys.argv[1]), field, out)
