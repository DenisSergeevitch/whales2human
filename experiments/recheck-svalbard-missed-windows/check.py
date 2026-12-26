import csv
import hashlib
import io
import math
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
import subprocess
from os import environ
import sys

PIN = "305cbbe9e0d59452704299e1af1ae9032ba7a6b4:experiments/svalbard-clock/days.csv"
SHA256 = "76571829bd1309a6be59524aaf72cd6ddefd663df1a02db5ad48b4a2b77f6b22"


def apply_option(states, next_states, cost, gain):
    for spent, best in enumerate(states):
        if best is None:
            continue
        index = spent + cost
        proposed = best + gain
        previous = next_states[index]
        if previous is None or proposed > previous:
            next_states[index] = proposed


def solve(rows):
    """Maximize the integer-scaled difference at each attainable expense."""
    scale = math.lcm(*(n + m for a, n, c, m in rows))
    observed_a = observed_b = same_noon = same_midnight = 0
    unsupported, supported = [0], [None]
    for a, n, c, m in rows:
        weight = scale // (n + m)
        observed_a += a * (m - c) * weight
        observed_b += (n - a) * c * weight
        same_options = [
            (p - a, q - c) for p in range(a, n + 1)
            for q in range(c, m + 1) if p * m == q * n
        ]
        noon, midnight = min(same_options, key=sum)
        same_noon += noon
        same_midnight += midnight

        next_bad = [None] * (len(unsupported) + n - a)
        next_good = next_bad.copy()
        for added in range(n - a + 1):
            # Calculate the original diagonal products for this completed table.
            heard = a + added
            above = heard * (m - c)
            below = (n - heard) * c
            increment = (above - below) * weight
            apply_option(unsupported, next_good if above else next_bad, added, increment)
            apply_option(supported, next_good, added, increment)
        unsupported, supported = next_bad, next_good

    winners = (cost for cost, gap in enumerate(supported) if gap is not None and gap >= 0)
    minimum = next(winners, None) if observed_a or observed_b else None
    if minimum:
        preceding = max(
            value for value in (supported[minimum - 1], unsupported[minimum - 1])
            if value is not None
        )
    else:
        preceding = None
    baseline = Fraction(observed_a, observed_b) if observed_b else (
        "infinite" if observed_a else None
    )
    return baseline, minimum, (same_noon, same_midnight), (
        Fraction(preceding, scale) if preceding is not None else None
    )


def input_rows(path):
    raw = Path(path).read_bytes() if path else subprocess.run(
        ["git", "show", PIN], check=True, capture_output=True,
        env={**environ, "GIT_NO_LAZY_FETCH": "1"},
    ).stdout
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Daily summary integrity check failed")
    wanted = {}
    intervals = (
        (1, date(2016, 8, 24), 59),
        (1, date(2017, 2, 20), 58),
        (2, date(2018, 9, 8), 44),
        (2, date(2019, 2, 21), 57),
    )
    for year, start, length in intervals:
        for offset in range(length):
            wanted[start + timedelta(days=offset)] = year

    rows = {}
    reader = csv.reader(io.StringIO(raw.decode("utf-8")))
    columns = next(reader)
    if columns != "recorder_year,solar_day,season,block,noon_heard,noon_recorded,midnight_heard,midnight_recorded".split(","):
        raise ValueError("Unexpected column order")
    for field_year, field_date, season, _, *counts in reader:
        solar_day = date.fromisoformat(field_date)
        if solar_day not in wanted:
            continue
        year = int(field_year)
        if solar_day in rows or year != wanted[solar_day] or season != "day and night":
            raise ValueError(f"Unexpected date assignment: {solar_day}")
        row = tuple(map(int, counts))
        a, n, c, m = row
        if not (0 <= a <= n <= 12 and 0 <= c <= m <= 12):
            raise ValueError(f"Invalid counts: {solar_day}")
        rows[solar_day] = year, row
    if set(wanted) != rows.keys():
        raise ValueError("Coverage differs from plan")
    return rows


def synthetic():
    situations = (
        ([(1, 3, 2, 3)], (Fraction(1, 4), 1, (1, 0), Fraction(-1, 2))),
        ([(1, 2, 1, 3)], (Fraction(2), 0, (1, 2), None)),
        ([(0, 2, 0, 2), (2, 2, 2, 2)], (None, None, (0, 0), None)),
        ([(0, 3, 1, 3), (1, 3, 0, 3)], (Fraction(1), 0, (1, 1), None)),
        ([(0, 2, 2, 2)], (Fraction(0), None, (2, 0), None)),
        ([(0, 2, 2, 2), (0, 4, 0, 1)], (Fraction(0), 3, (2, 0), Fraction(0))),
    )
    for rows, expected in situations:
        actual = solve(rows)
        if actual != expected:
            raise AssertionError((rows, expected, actual))
    print(f"Synthetic cases passed: {len(situations)}")


def main(path):
    synthetic()
    recorded = input_rows(path)
    eligible = {
        day: (year, row) for day, (year, row) in recorded.items() if row[1] and row[3]
    }
    subsets = {
        "All dates": [row for year, row in eligible.values()],
        "2016/17": [row for year, row in eligible.values() if year == 1],
        "2018/19": [row for year, row in eligible.values() if year == 2],
        "Both autumns": [row for day, (_, row) in eligible.items() if day.month >= 8],
        "Complete dates": [row for _, row in eligible.values() if row[1] == row[3] == 12],
    }
    for name, rows in subsets.items():
        observed, minimum, equal, preceding = solve(rows)
        print(f"{name}: dates={len(rows)}, odds={observed}, direction minimum={minimum}, "
              f"equality additions (noon, midnight)={equal}, preceding gap={preceding}")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("Usage: check.py [daily-table.csv]")
    main(sys.argv[1] if len(sys.argv) == 2 else None)
