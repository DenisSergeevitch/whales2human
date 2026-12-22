"""Exploratory W02 sensitivity: give each recording date equal weight.

Run python3 -I experiments/dive_equal_date.py.  The input is the tracked
45-event manifest; no raw sensor data or third-party package is needed.
"""
import csv
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def tag_expectations(group):
    """Per-row expected correct counts under a uniform whole-tag exchange."""
    n = len(group)
    fast = sum(row["fast"] for row in group)
    return [Fraction(fast if row["away"] else n - fast, n)
            for row in group]


def tag_null(group):
    """Expected sound-forecast correct count under within-tag exchange."""
    return sum(tag_expectations(group), Fraction(0))


def analyze(rows):
    by_date = defaultdict(list)
    by_tag = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)
        by_tag[row["tag"]].append(row)
    expected_by_date = {date: Fraction(0) for date in by_date}
    for tag_group in by_tag.values():
        for row, expected in zip(tag_group, tag_expectations(tag_group)):
            expected_by_date[row["date"]] += expected
    days = []
    for date in sorted(by_date):
        group = by_date[date]
        n = len(group)
        observed = sum(row["fast"] == row["away"] for row in group)
        expected = expected_by_date[date]
        movement = sum(row["descending"] == row["away"] for row in group)
        days.append({
            "date": date, "n": n, "observed_count": observed,
            "expected_count": expected, "movement_count": movement,
            "observed": Fraction(observed, n), "expected": expected / n,
            "gain": Fraction(observed, n) - expected / n,
            "movement": Fraction(movement, n),
            "sound_minus_movement": Fraction(observed - movement, n),
        })
    if len(days) < 2:
        raise ValueError("Equal-date analysis needs at least two dates")

    def average(key):
        return sum((day[key] for day in days), Fraction(0)) / len(days)

    gains = [day["gain"] for day in days]
    observed_gain = average("gain")
    flipped = [sum((sign * gain for sign, gain in zip(signs, gains)), Fraction(0))
               / len(gains) for signs in product((-1, 1), repeat=len(gains))]
    leave_one_out = {
        day["date"]: sum((other["gain"] for other in days
                          if other["date"] != day["date"]), Fraction(0))
        / (len(days) - 1)
        for day in days
    }
    sign_flip_count = sum(value >= observed_gain for value in flipped)
    return {
        "days": days, "observed": average("observed"),
        "expected": average("expected"), "gain": observed_gain,
        "movement": average("movement"),
        "sound_minus_movement": average("sound_minus_movement"),
        "sign_flip_count": sign_flip_count, "sign_flip_total": len(flipped),
        "sign_flip_tail": Fraction(sign_flip_count, len(flipped)),
        "leave_one_out": leave_one_out,
    }


def main():
    with (HERE / "dive-events.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        for field in ("fast", "descending", "away"):
            row[field] = int(row[field])
    result = analyze(rows)
    print(f"{len(rows)} events, {len(result['days'])} dates; exploratory derived-data replay")
    for day in result["days"]:
        print(f"{day['date']}: n={day['n']}, observed={day['observed_count']}, "
              f"expected={float(day['expected_count']):.6f}, "
              f"gain/event={float(day['gain']):+.6f}, "
              f"movement={day['movement_count']}, "
              f"sound-movement/event={float(day['sound_minus_movement']):+.6f}")
    print(f"Equal-date observed correct rate: {float(result['observed']):.6f}")
    print(f"Equal-date within-tag expected rate: {float(result['expected']):.6f}")
    print(f"Equal-date sound gain/event: {float(result['gain']):+.6f}")
    print(f"Equal-date movement correct rate: {float(result['movement']):.6f}")
    print(f"Equal-date sound-movement/event: {float(result['sound_minus_movement']):+.6f}")
    tail = result["sign_flip_tail"]
    print(f"Whole-date sign flips as favorable: {result['sign_flip_count']}/"
          f"{result['sign_flip_total']} (probability {tail.numerator}/"
          f"{tail.denominator}; zero-gain dates included)")
    largest = max(result["days"], key=lambda day: abs(day["gain"]))
    print(f"Largest date contribution: {largest['date']} gain/event="
          f"{float(largest['gain']):+.6f}; equal-date mean contribution="
          f"{float(largest['gain'] / len(result['days'])):+.6f}")
    values = list(result["leave_one_out"].items())
    low = min(values, key=lambda item: item[1])
    high = max(values, key=lambda item: item[1])
    print(f"Leave-one-date-out gain range: {float(low[1]):+.6f} ({low[0]}) "
          f"to {float(high[1]):+.6f} ({high[0]})")


if __name__ == "__main__":
    main()
