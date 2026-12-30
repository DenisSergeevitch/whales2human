"""Independent intercept-interval sweep at slopes where the ordering can change."""

import runpy
from datetime import date
from fractions import Fraction
from itertools import combinations
from pathlib import Path

REFERENCE = runpy.run_path(str(Path(__file__).with_name("check.py")))
DAY = 86_400
MIN_SLOPE, MAX_SLOPE = Fraction(-1500), Fraction(490)
MAX_INTERCEPT = 119_000
TARGET = 47 * DAY + 20 * 3600 + 15 * 60


def intercept_extrema(pieces, slope, count):
    num, den = slope.numerator, slope.denominator
    events = []
    for elapsed, low, high in pieces:
        lower = max(0, low * den - num * elapsed)
        upper = min(MAX_INTERCEPT * DAY * den, high * den - num * elapsed)
        if lower <= upper:
            events.extend(((lower, -1), (upper, 1)))
    opened, first, last = 0, None, None
    # Opening events precede closing events so a point touching both counts for both.
    for position, kind in sorted(events):
        opened -= kind
        if opened == count:
            if first is None:
                first = position
        if opened >= count or (kind == 1 and opened + 1 == count):
            last = position
    if first is None:
        return None
    return tuple(Fraction(value + num * TARGET, den * DAY) for value in (first, last))


def solve(rows, radius, count):
    pieces = [(elapsed, DAY * (delay - radius), DAY * (delay + radius))
              for elapsed, delay, _ in rows]
    events = {(0, 0), (0, DAY * MAX_INTERCEPT)}
    events.update((elapsed, edge) for elapsed, low, high in pieces for edge in (low, high))
    slopes = {MIN_SLOPE, MAX_SLOPE}
    for (left, low), (right, high) in combinations(sorted(events), 2):
        span = right - left
        if span and MIN_SLOPE * span <= high - low <= MAX_SLOPE * span:
            slopes.add(Fraction(high - low, span))
    extrema = [score for slope in slopes
               if (score := intercept_extrema(pieces, slope, count)) is not None]
    return (min(low for low, _ in extrema), max(high for _, high in extrema)) if extrema else None


def main():
    rows = REFERENCE["read_matches"]()
    if REFERENCE["TARGET"] != TARGET:
        raise ValueError("UTC target mismatch")
    exchange = date(2018, 7, 9)
    without_exchange = [row for row in rows if row[2] != exchange]
    primary = REFERENCE["bounds"](rows, 8000, omit_dates=True)
    rounded = REFERENCE["bounds"](rows, 8006)
    for label, group, radius, count, pair in (
        ("primary", rows, 8000, 114, primary[None]),
        ("rounding", rows, 8006, 114, rounded[None]),
        ("without 9 July", without_exchange, 8000, -(-114 * len(without_exchange) // 138),
         primary[exchange]),
    ):
        endpoints = solve(group, radius, count)
        first, last = pair
        if endpoints != ((first[0], last[0]) if first is not None else None):
            raise ValueError(f"Different endpoints for {label}: {endpoints}")
        print(f"Exact agreement: {label} ({len(group)} rows, support >= {count})")


if __name__ == "__main__":
    main()
