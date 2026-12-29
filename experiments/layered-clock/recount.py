"""Rescore the published side measurements. Standard library, no audio or outcome flags."""

from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import re
import sys

TABLE = Path(__file__).resolve().with_name("side-marks.tsv")
HEADER = (
    "day",
    "arm",
    "pair",
    "mark",
    "shift_ms",
    "r_a",
    "r_b",
    "r_c",
    "rho_ab",
    "rho_ac",
    "rho_bc",
)
SHIFTS = (-137, 0, 137)
ARMS = ("original", "other")
DAYS = tuple(f"D{i}" for i in range(1, 7))
EDGES = ((0, 1), (0, 2), (1, 2))
SLOTS = {(mark, shift) for mark in range(1, 9) for shift in SHIFTS}
MIN_RHO = Decimal("0.55")


def supported(measurements):
    """Both levels and the correlation must pass on the same edge."""
    a, b, c, ab, ac, bc = measurements
    levels = a, b, c
    return any(
        levels[i] >= 3 and levels[j] >= 3 and rho >= MIN_RHO
        for (i, j), rho in zip(EDGES, (ab, ac, bc))
    )


def parse(stream):
    rows = csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
    if tuple(next(rows, ())) != HEADER:
        raise ValueError("Wrong measurement columns")
    pairs = {}
    for line, row in enumerate(rows, 2):
        if len(row) != len(HEADER):
            raise ValueError(f"Wrong width at line {line}")
        day, arm, pair, mark, offset, *values = row
        if day not in DAYS or arm not in ARMS or not re.fullmatch(r"P[0-9]{3}", pair):
            raise ValueError(f"Invalid pair labels at line {line}")
        if not re.fullmatch("[1-8]", mark) or offset not in ("-137", "0", "137"):
            raise ValueError(f"Invalid mark or control at line {line}")
        if any(not re.fullmatch(r"-?[0-9]+\.[0-9]{5}", x) for x in values):
            raise ValueError(f"Invalid decimal at line {line}")
        nums = tuple(map(Decimal, values))
        if min(nums[:3]) < 0 or max(map(abs, nums[3:])) > 1:
            raise ValueError(f"Out-of-range level or correlation at line {line}")
        old_day, old_arm, readings = pairs.setdefault(pair, (day, arm, {}))
        if (day, arm) != (old_day, old_arm):
            raise ValueError(f"Pair changes day or arm at line {line}")
        slot = int(mark), int(offset)
        if slot in readings:
            raise ValueError(f"Repeated mark and shift at line {line}")
        readings[slot] = nums
    for pair, (_, _, readings) in pairs.items():
        if readings.keys() != SLOTS:
            raise ValueError(f"{pair} needs all eight marks at each shift")
    return pairs


def tally(pairs):
    """Count each proposed pair once per shift, retaining every failed mark."""
    totals, complete, marks = Counter(), Counter(), Counter()
    for day, arm, readings in pairs.values():
        totals[day, arm] += 1
        for shift in SHIFTS:
            count = sum(supported(readings[i, shift]) for i in range(1, 9))
            marks[arm, shift] += count
            complete[day, arm, shift] += int(count == 8)
    return totals, complete, marks


def report(pairs):
    totals, hits, marks = tally(pairs)
    if set(pairs) != {f"P{i:03d}" for i in range(1, 159)} or {d for d, _ in totals} != set(DAYS):
        raise ValueError("Expected the 158 named pairs on all six days")
    print("Complete pairs by day, at the nominated times")
    differences = []
    for day in DAYS:
        n, m = (totals[day, a] for a in ARMS)
        x, y = (hits[day, a, 0] for a in ARMS)
        if n and m:
            differences.append(Fraction(x, n) - Fraction(y, m))
        print(day, "original", f"{x}/{n}" if n else "-", "other", f"{y}/{m}" if m else "-")
    if not differences:
        raise ValueError("No day with observations in both arms")
    for shift in (0, -137, 137):
        summary = []
        for arm in ARMS:
            n = sum(totals[d, arm] for d in DAYS)
            x = sum(hits[d, arm, shift] for d in DAYS)
            summary.append(f"{arm} {x}/{n} ({marks[arm, shift]}/{8 * n} marks)")
        print(f"{shift:+d} ms", *summary)
    delta = 100 * sum(differences) / len(differences)
    print(f"Original minus other, {len(differences)} shared days: {float(delta):.6f} pp")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("Usage: recount.py [side-marks.tsv]")
    with (Path(sys.argv[1]) if len(sys.argv) == 2 else TABLE).open(
        encoding="ascii", newline=""
    ) as stream:
        report(parse(stream))
