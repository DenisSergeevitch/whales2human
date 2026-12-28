import csv
import hashlib
import subprocess
from os import environ
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from math import gcd
from pathlib import Path

SOURCE = "305cbbe9e0d59452704299e1af1ae9032ba7a6b4:experiments/svalbard-clock/days.csv"
DIGEST = "76571829bd1309a6be59524aaf72cd6ddefd663df1a02db5ad48b4a2b77f6b22"
COLUMNS = ("recorder_year", "solar_day", "season", "block", "noon_heard",
           "noon_recorded", "midnight_heard", "midnight_recorded")
RANGES = (
    (1, "2016-08-24", "2016-10-21"),
    (1, "2017-02-20", "2017-04-18"),
    (2, "2018-09-08", "2018-10-21"),
    (2, "2019-02-21", "2019-04-18"),
)


@dataclass(frozen=True)
class Day:
    year: int
    day: date
    block: int
    noon_heard: int
    noon_recorded: int
    midnight_heard: int
    midnight_recorded: int

    @property
    def group(self):
        return self.year, self.block


def read_days(path):
    raw = Path(path).read_bytes() if path else subprocess.check_output(
        ["git", "show", SOURCE], env={**environ, "GIT_NO_LAZY_FETCH": "1"}
    )
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected daily table digest")
    reader = csv.DictReader(raw.decode("utf-8").splitlines())
    if tuple(reader.fieldnames or ()) != COLUMNS:
        raise ValueError("Unexpected daily table columns")
    expected = {
        (year, date.fromordinal(ordinal))
        for year, first, last in RANGES
        for ordinal in range(date.fromisoformat(first).toordinal(),
                             date.fromisoformat(last).toordinal() + 1)
    }
    eligible = {}
    for row in reader:
        year = int(row["recorder_year"])
        day = date.fromisoformat(row["solar_day"])
        key = year, day
        if key not in expected:
            continue
        if row["season"] != "day and night":
            raise ValueError(f"Unexpected season: {key}")
        if key in eligible:
            raise ValueError(f"Repeated date: {key}")
        a, n, c, m = (int(row[column]) for column in COLUMNS[4:])
        if not (0 <= a <= n <= 12 and 0 <= c <= m <= 12):
            raise ValueError(f"Invalid daily counts: {key}")
        eligible[key] = Day(year, day, int(row["block"]), a, n, c, m)
    if set(eligible) != expected or len(eligible) != 218:
        raise ValueError("Unexpected dated coverage")
    return [eligible[key] for key in sorted(eligible)]


def odds_terms(days, edits):
    numerator = denominator = Fraction(0)
    for day, (noon, midnight) in zip(days, edits, strict=True):
        a, c = day.noon_heard + noon, day.midnight_heard + midnight
        n, m = day.noon_recorded, day.midnight_recorded
        if not (0 <= noon <= n - day.noon_heard and 0 <= midnight <= m - day.midnight_heard):
            raise ValueError("Correction exceeds eligible negative windows")
        numerator += Fraction(a * (m - c), n + m)
        denominator += Fraction((n - a) * c, n + m)
    return numerator, denominator


def first_crossing(gains, difference, forced=None):
    counts = Counter()
    if forced is not None:
        gain, index, _ = forced
        counts[index] += 1
        difference += gain

    for slot in gains:
        if difference >= 0:
            break
        if slot == forced:
            continue
        gain, index, _ = slot
        counts[index] += 1
        difference += gain
    return counts if difference >= 0 else None


def direction_minimum(days, numerator, denominator):
    if numerator == denominator == 0:
        return None, None, None
    gains = sorted(
        (
            (Fraction(day.midnight_recorded, day.noon_recorded + day.midnight_recorded),
             index, window)
            for index, day in enumerate(days)
            for window in range(day.noon_recorded - day.noon_heard)
        ),
        key=lambda slot: (-slot[0], slot[1], slot[2]),
    )
    counts = first_crossing(gains, numerator - denominator)
    if counts is None:
        return None, None, None
    after = odds_terms(days, [(counts[i], 0) for i in range(len(days))])
    if after == (0, 0):
        # If A starts at zero, any valid completion must include a noon edit
        # on a date with a negative midnight window. Forcing one such slot
        # and maximizing the remaining gains covers all valid completions.
        candidates = []
        for slot in gains:
            _, index, window = slot
            day = days[index]
            if window == 0 and day.midnight_heard < day.midnight_recorded:
                candidate = first_crossing(gains, numerator - denominator, forced=slot)
                if candidate is not None:
                    candidates.append(candidate)
        if not candidates:
            return None, None, None
        counts = min(candidates, key=lambda candidate: candidate.total())
        after = odds_terms(days, [(counts[i], 0) for i in range(len(days))])
    if not after[0] or after[0] < after[1]:
        raise ValueError("Invalid pooled witness")
    cost = counts.total()
    before = None if not cost else (
        numerator - denominator + sum(slot[0] for slot in gains[:cost - 1])
    )
    return cost, after, before


def equal_minimum(days):
    noon = midnight = 0
    for day in days:
        a, n = day.noon_heard, day.noon_recorded
        c, m = day.midnight_heard, day.midnight_recorded
        divisor = gcd(n, m)
        step_noon, step_midnight = n // divisor, m // divisor
        common = max(-(-a // step_noon), -(-c // step_midnight))
        completed_noon, completed_midnight = common * step_noon, common * step_midnight
        if not (a <= completed_noon <= n and c <= completed_midnight <= m
                and completed_noon * m == completed_midnight * n):
            raise ValueError("Invalid date-equality witness")
        noon += completed_noon - a
        midnight += completed_midnight - c
    return noon, midnight


def describe(days):
    numerator, denominator = odds_terms(days, [(0, 0)] * len(days))
    cost, after, before = direction_minimum(days, numerator, denominator)
    noon, midnight = equal_minimum(days)
    return {
        "dates": len(days),
        "informative": sum(
            0 < day.noon_heard + day.midnight_heard < day.noon_recorded + day.midnight_recorded
            for day in days
        ),
        "windows": tuple(sum(getattr(day, field) for day in days) for field in COLUMNS[4:]),
        "odds": ratio(numerator, denominator),
        "cost": cost,
        "lower_budget_gap": before,
        "completed_odds": ratio(*after) if after else None,
        "equal": (noon, midnight),
    }


def ratio(numerator, denominator):
    if denominator:
        return numerator / denominator
    return "infinite" if numerator else None


def show(value):
    if isinstance(value, Fraction):
        return f"{value} ({float(value):.6f})"
    return str(value)


def main(path):
    all_days = read_days(path)
    days = [day for day in all_days if day.noon_recorded and day.midnight_recorded]
    print(f"Excluded dates with one uncovered half: {len(all_days) - len(days)}")
    subsets = {
        "All dates": days,
        "2016/17": [day for day in days if day.year == 1],
        "2018/19": [day for day in days if day.year == 2],
        "Both autumns": [day for day in days if day.day.month >= 8],
        "Complete dates": [day for day in days if day.noon_recorded == day.midnight_recorded == 12],
    }
    for label, subset in subsets.items():
        print(label)
        for key, value in describe(subset).items():
            print(f"  {key}: {show(value)}")
    print("Partial coverage date-equality expenses:")
    for day in days:
        if day.noon_recorded != 12 or day.midnight_recorded != 12:
            print(f"  {day.day}: {equal_minimum([day])}")
    counts = Counter()
    first_dates = {}
    for day in days:
        counts[day.group] += day.noon_heard + day.midnight_heard
        first_dates.setdefault(day.group, day.day)
    busiest = min(counts, key=lambda group: (-counts[group], first_dates[group]))
    print("Deleted blocks (recorder-year, block; observed detections; pooled minimum; equality minimum)")
    for group in sorted(counts):
        subset = [day for day in days if day.group != group]
        result = describe(subset)
        marker = " [most detections]" if group == busiest else ""
        print(f"  {group}; {counts[group]}; {result['cost']}; {sum(result['equal'])}{marker}")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("Usage: score.py [daily-table.csv]")
    main(sys.argv[1] if len(sys.argv) == 2 else None)
