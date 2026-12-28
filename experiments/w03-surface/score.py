"""Minimum late-pick budget compatible with a reply to the first gap."""
import argparse
import csv
import runpy
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import ceil, floor
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import linprog

parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / "w03_delayed_pick.py"))
PRESSURE = "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc"


def ceiling(p, start, end, pad, error):
    pad += Fraction(2, 1000)
    lo, hi = floor(10 * (start - pad)), ceil(10 * (end + pad))
    if not 50 < lo <= hi < min(341530, len(p)) or not np.isfinite(p[lo:hi+1]).all():
        raise ValueError("abstain: pressure coverage")
    depth = float(max(p[lo:hi+1]))
    limit = 2000 * (depth + error + 1) / (1450 - 10)
    print(f"  samples {lo}..{hi}, maximum {depth:.6f} m, ceiling {limit:.6f} ms")
    return limit


def minimum(marks, chart, free, relaxed):
    # Variables are five A arrivals, five B arrivals and the common ceiling D.
    unit = np.eye(11)
    lhs, rhs = [unit[1] - unit[5]], [0]
    for base in (0, 5):
        if relaxed:
            for j in range(base, base + 4):
                lhs.append(unit[j] - unit[j + 1])
                rhs.append(-200 if j == 0 else -1)
        else:
            for coeff, bound in parent["train_constraints"]():
                lhs.append(np.array(coeff) @ unit[base:base+5])
                rhs.append(bound)
    # m - 2 <= arrival + D. The remaining endpoint goes into bounds.
    lhs.extend(-unit[:10] - unit[10])
    choices = combinations(range(10), 5) if free else [chart[0]]
    fits = []
    for group in choices:
        order = group + tuple(i for i in range(10) if i not in group)
        times = [float(marks[i]) for i in order]
        bounds = [(None, m + 2) for m in times] + [(0, None)]
        result = linprog(unit[10], lhs, rhs + [2 - m for m in times],
                         bounds=bounds, method="highs-ds")
        if not result.success:
            raise ArithmeticError(result.message)
        fits.append((result.fun, order, result.x[:10]))
    return min(fits, key=lambda fit: fit[:2])


def verify(rows, row, free, relaxed, delay, caps):
    """Check exact feasibility by order statistics, without enumerating partitions."""
    import z3

    def times(r):
        total = Decimal(r["TsTo"])
        values = [total]
        for j in range(1, 5):
            total += Decimal(r[f"ICI{j}"])
            values.append(total)
        return [z3.RealVal(str(1000 * v)) for v in values]

    a, b = [z3.Reals(" ".join(f"{letter}{i}" for i in range(5))) for letter in "ab"]
    solver = z3.Solver()
    solver.add(a[1] <= b[0], a[1] - a[0] >= 200)
    for train in (a, b):
        gaps = [y - x for x, y in zip(train, train[1:])]
        for j, g in enumerate(gaps):
            if relaxed:
                solver.add(g >= 1)
            else:
                solver.add(g >= (200 if j < 2 else 100), g <= (320 if j < 2 else 200))
        if not relaxed:
            solver.add(sum(gaps[:2]) >= z3.RealVal("1.4") * sum(gaps[2:]))
    d = z3.Real("budget")
    first, second = times(rows[row]), times(rows[row+1])
    groups = [(a + b, first + second)] if free else [(a, first), (b, second)]
    for train, marks in groups:
        for i, m in enumerate(sorted(marks, key=lambda x: x.as_fraction())):
            # At least i+1 direct times at or below this upper bound, and
            # at least n-i at or above this lower bound, counting ties.
            solver.add(z3.AtLeast(*[x <= m + 2 for x in train], i + 1))
            solver.add(z3.AtLeast(*[x >= m - 2 - d for x in train], len(train) - i))
    for bound in [delay + 1e-6, delay - 1e-6, 0, *caps]:
        if bound >= 0 and solver.check(d == z3.RealVal(str(bound))) != (
                z3.sat if delay <= bound else z3.unsat):
            raise ArithmeticError(f"unverified at {bound} ms")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    csv_path = args.root / "S01/sperm-whale-dialogues.csv"
    mat = args.root / "S06/sw15_085aprh10.mat"
    cases = list(parent["read_cases"](csv_path))
    if sha256(mat.read_bytes()).hexdigest() != PRESSURE:
        raise ValueError("unexpected S06 digest")
    data = loadmat(mat, variable_names=["p", "fs"], squeeze_me=True)
    if data["fs"] != 10 or data["p"].ndim != 1:
        raise ValueError("expected 10 Hz pressure vector")
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = dict(enumerate(csv.DictReader(stream), 2))
    for row, marks, chart, histories in cases:
        print(f"{row}/{row+1}, prior rows {histories}")
        start = Fraction(rows[row]["TsTo"])
        caps = [ceiling(data["p"], start, start + marks[-1]/1000, pad, error)
                for pad, error in [(1, 2), (5, 10)]]
        for relaxed in (False, True):
            for free in (False, True):
                delay, order, witness = minimum(marks, chart, free, relaxed)
                if args.check:
                    verify(rows, row, free, relaxed, delay, caps)
                print("  ", "cue only" if relaxed else "split", "free" if free else "fixed",
                      f"{delay:.6f} ms, fits at 0 / primary / wide:",
                      *[delay <= cap for cap in [0, *caps]])
                print("    A then B mark ranks:", *(i+1 for i in order))
                print("    direct ms:", *(f"{v:.6f}" for v in witness))
    print(f"{len(cases)}/2 pairs. Exact checks {'passed' if args.check else 'skipped'}.")


if __name__ == "__main__":
    main()
