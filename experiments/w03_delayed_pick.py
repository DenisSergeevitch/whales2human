"""Explore one missed direct A1 or A2 arrival in the two March W03 examples."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, pairwise
from math import gcd, isclose
from pathlib import Path

INPUT_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
PAIRS = ((1784, "sw085a002_9376"), (1917, "sw085a003_20590"))
MARK_ERROR = 2


def read_cases(path):
    if sha256(path.read_bytes()).hexdigest() != INPUT_SHA:
        raise ValueError("The S01 dialogue CSV checksum does not match the plan")
    recordings = {rec for _, rec in PAIRS}
    calls = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, fields in enumerate(csv.DictReader(stream), 2):
            if fields["REC"] not in recordings:
                continue
            n = int(Fraction(fields["nClicks"]))
            intervals = (Fraction(fields[f"ICI{i}"]) * 1000 for i in range(1, n))
            times = tuple(accumulate(intervals, initial=Fraction(fields["TsTo"]) * 1000))
            calls[row] = (fields["REC"], fields["Whale"], times)

    for row, recording in PAIRS:
        a, b = calls[row], calls[row + 1]
        if {a[0], b[0]} != {recording} or a[1] == b[1] or len(a[2]) != 5 or len(b[2]) != 5:
            print(f"{row}/{row+1}: abstain on recording, role or click count")
            continue
        origin = a[2][0]
        ordered = sorted((time - origin, label) for label, call in enumerate((a, b)) for time in call[2])
        marks = tuple(time for time, _ in ordered)
        if ordered[0][1] != 0 or any(y - x <= 2 * MARK_ERROR for x, y in pairwise(marks)):
            print(f"{row}/{row+1}: abstain on unresolved ordering of direct marks")
            continue

        histories = []
        for rec, role, times in (a, b):
            previous = [i for i, call in calls.items()
                        if call[:2] == (rec, role) and call[2][0] < times[0]]
            if not previous:
                break
            earlier = max(previous, key=lambda i: calls[i][2][0])
            old = calls[earlier][2]
            gaps = [y - x for x, y in pairwise(old[:5])]
            if (len(gaps) != 4 or min(gaps) <= 0 or not 360 <= sum(gaps) <= 600
                    or 2 * max(gaps) > 3 * min(gaps) or old[-1] >= origin
                    or times[0] - old[0] > 16000):
                break
            histories.append(earlier)

        if len(histories) != 2:
            print(f"{row}/{row+1}: abstain on prior regular openings")
            continue
        chart = tuple(tuple(i for i, (_, role) in enumerate(ordered) if role == j)
                      for j in range(2))
        yield row, marks, chart, histories


def train_constraints():
    """Return coefficient rows for the four gap ranges and 5*opening >= 7*closing."""
    for index, (low, high) in enumerate(((200, 320), (200, 320), (100, 200), (100, 200))):
        vector = tuple(int(i == index + 1) - int(i == index) for i in range(5))
        yield vector, high
        yield tuple(-x for x in vector), -low
    yield (5, 0, -12, 0, 7), 0


def linear_solve(linprog, marks, a, b, shift):
    constraints = list(train_constraints())
    matrix = [v + (0,) * 5 for v, _ in constraints]
    matrix += [(0,) * 5 + v for v, _ in constraints]
    right = [k for _, k in constraints] * 2
    bounds = [(float(marks[i] - MARK_ERROR), float(marks[i] + MARK_ERROR)) for i in a + b]
    margin = [0, -1, 0, 0, 0, 1, 0, 0, 0, 0]
    if shift is None:
        low = linprog(margin, A_ub=matrix, b_ub=right, bounds=bounds, method="highs-ds")
        if low.status == 2:
            return None, None
        high = linprog([-v for v in margin], A_ub=matrix, b_ub=right, bounds=bounds,
                       method="highs-ds")
        if not low.success or not high.success:
            raise RuntimeError(f"Unresolved direct LP: {low.message}, {high.message}")
        return (low.fun, -high.fun), None

    # Maximizing the restored click time minimizes the necessary delay. Its upper
    # edge remains fixed, but its lower edge may move back by any amount.
    floor, top = bounds[shift]
    bounds[shift] = (None, top)
    matrix.append(tuple(-v for v in margin))
    right.append(0)
    target = [-int(i == shift) for i in range(10)]
    result = linprog(target, A_ub=matrix, b_ub=right, bounds=bounds, method="highs-ds")
    if result.status == 2:
        return None, None
    if not result.success:
        raise RuntimeError(f"Unresolved delayed-pick LP: {result.message}")
    witness = result.x
    if (any(sum(v * x for v, x in zip(row, witness)) > k + 1e-7 for row, k in zip(matrix, right))
            or any(x > hi + 1e-7 or (lo is not None and x < lo - 1e-7)
                   for x, (lo, hi) in zip(witness, bounds))):
        raise ArithmeticError("LP returned a point that violates its constraints")
    return max(0, floor - witness[shift]), witness


def projection(train, coordinate, shift=None, second_ceiling=None):
    """Project a single train to one coordinate by exact variable elimination."""
    left = {}

    def retain(table, vector, rhs):
        divisor = gcd(*vector)
        if divisor:
            vector = tuple(v // divisor for v in vector)
            rhs = Fraction(rhs, divisor)
        if vector not in table or rhs < table[vector]:
            table[vector] = rhs

    # Build the train bounds independently of the two-train optimizer.
    for i, time in enumerate(train):
        unit = tuple(int(k == i) for k in range(5))
        retain(left, unit, time + MARK_ERROR)
        if i != shift:
            retain(left, tuple(-v for v in unit), MARK_ERROR - time)
    for i in range(4):
        unit = tuple(int(k == i) - int(k == i + 1) for k in range(5))
        lo, hi = (200, 320) if i < 2 else (100, 200)
        retain(left, unit, -lo)
        retain(left, tuple(-v for v in unit), hi)
    retain(left, (5, 0, -12, 0, 7), 0)
    if second_ceiling is not None:
        retain(left, (0, 1, 0, 0, 0), second_ceiling)

    for index in (i for i in range(5) if i != coordinate):
        above, below, remaining = [], [], {}
        for vector, rhs in left.items():
            coefficient = vector[index]
            if coefficient > 0:
                above.append((vector, rhs, coefficient))
            elif coefficient < 0:
                below.append((vector, rhs, -coefficient))
            else:
                remaining[vector] = rhs
        for u, r, p in above:
            for v, s, q in below:
                retain(remaining, tuple(q * x + p * y for x, y in zip(u, v)), q * r + p * s)
        left = remaining

    zero = (0,) * 5
    if left.get(zero, 0) < 0:
        return None
    lower = max(-k for v, k in left.items() if v[coordinate] < 0)
    upper = min(k for v, k in left.items() if v[coordinate] > 0)
    return (lower, upper) if lower <= upper else None


def exact_solve(marks, a, b, shift):
    first = tuple(marks[i] for i in a)
    second = tuple(marks[i] for i in b)
    b1 = projection(second, 0)
    if b1 is None:
        return None
    if shift is None:
        a2 = projection(first, 1)
        return (b1[0] - a2[1], b1[1] - a2[0]) if a2 else None
    restored = projection(first, shift, shift, b1[1])
    return max(0, first[shift] - MARK_ERROR - restored[1]) if restored else None


def assert_equal(primary, exact):
    if primary is None or exact is None:
        if primary is not exact:
            raise ArithmeticError(f"Feasibility differs: {primary} vs {exact}")
        return
    left = primary if isinstance(primary, tuple) else (primary,)
    right = exact if isinstance(exact, tuple) else (exact,)
    if any(not isclose(a, b, rel_tol=0, abs_tol=1e-7) for a, b in zip(left, right)):
        raise ArithmeticError(f"Optimizer and exact projection differ: {left} vs {right}")


def assignments(chart, shift, free):
    if not free:
        yield chart
        return
    for marks_a in combinations(range(10), 5):
        marks_b = tuple(i for i in range(10) if i not in marks_a)
        if shift is None:
            if marks_a[0] == 0:
                yield marks_a, marks_b
        else:
            for index in range(5):
                group = list(marks_a)
                group.insert(shift, group.pop(index))
                yield tuple(group), marks_b


def run(linprog, cases, check, details):
    for row, marks, chart, histories in cases:
        earlier, later = chart
        margin = float(marks[later[0]] - marks[earlier[1]])
        print(f"S01 {row}/{row+1}, history {histories}, published B1-A2 {margin:+.5f} ms")
        for free in (False, True):
            grouping = "free" if free else "marked"
            for shift in (None, 1, 0):
                mark = "all direct" if shift is None else f"restore A{shift+1}"
                tested = 0
                passing = []
                for a, b in assignments(chart, shift, free):
                    tested += 1
                    result, witness = linear_solve(linprog, marks, a, b, shift)
                    if check:
                        exact = exact_solve(marks, a, b, shift)
                        assert_equal(result, exact)
                        result = exact
                    ids = tuple(tuple(i + 1 for i in train) for train in (a, b))
                    if details or result is not None:
                        value = ("infeasible" if result is None else
                                 ", ".join(f"{float(x):+.5f}" for x in result)
                                 if shift is None else f"{float(result):.5f}")
                        print(f"  {grouping} {mark} {ids}: {value}")
                    if result is not None:
                        passing.append((result, ids, witness))

                if not passing:
                    print(f"  {grouping} {mark}: 0/{tested} feasible")
                elif shift is None:
                    low = min(result[0] for result, _, _ in passing)
                    high = max(result[1] for result, _, _ in passing)
                    after = sum(result[1] >= 0 for result, _, _ in passing)
                    print(f"  {grouping} {mark}: {len(passing)}/{tested} fit, "
                          f"{after} allow B1 >= A2, B1-A2 [{float(low):+.5f}, {float(high):+.5f}] ms")
                else:
                    best, ids, witness = min(passing, key=lambda entry: (entry[0], entry[1]))
                    picks = ", ".join(f"{x:.5f}" for x in witness)
                    print(f"  {grouping} {mark}: {len(passing)}/{tested} fit with B1 >= A2, "
                          f"minimum delay {float(best):.5f} ms for {ids}, witness [{picks}] ms")


def main():
    from scipy.optimize import linprog

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01_csv", type=Path)
    parser.add_argument("--check", action="store_true", help="Verify every candidate by exact projection")
    parser.add_argument("--details", action="store_true", help="Print infeasible candidates as well")
    args = parser.parse_args()
    cases = list(read_cases(args.s01_csv))
    run(linprog, cases, args.check, args.details)
    print(f"Scored {len(cases)}/{len(PAIRS)} pairs. Dropping the only date leaves zero pairs.")


if __name__ == "__main__":
    main()
