#!/usr/bin/env python3
"""Exact comparison of observed and recombined opening intervals in S02."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import random
import re

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = {"REG", "SH", "FP"}
MISSING = {"", "na", "nan", "#n/a"}
FLOW = ("not_panel", "bad_date", "bad_key", "bad_gaps", "coarse", "eligible")
MIN_GAP = Fraction("0.015")
DUP = Fraction("0.002")


def number(value):
    try:
        parsed = Decimal(value)
    except InvalidOperation:
        return None
    return Fraction(parsed) if parsed.is_finite() else None


def classify(row):
    if row["clan_name"] not in CLANS or number(row["nclicks"]) != 5:
        return "not_panel", None
    when = row["date"]
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", when):
        return "bad_date", None
    try:
        calendar_day = date.fromisoformat(when)
    except ValueError:
        return "bad_date", None
    if number(row["year"]) != calendar_day.year:
        return "bad_date", None
    key = tuple(row[column] for column in ("date", "loc", "grpvar", "clan_name", "coda_type"))
    label = key[-1].casefold()
    if any(value.casefold() in MISSING for value in key) or label in {"i", "noise"} or label.endswith("-noise"):
        return "bad_key", None
    opening = tuple(number(row[f"ICI{i}"]) for i in range(1, 5))
    tail = (row[f"ICI{i}"] for i in range(5, 31))
    if any(gap is None or gap < MIN_GAP for gap in opening) or any(
        value.casefold() not in MISSING and number(value) != 0 for value in tail
    ):
        return "bad_gaps", None
    if "1992-06-01" <= when <= "1993-04-30" and all(
        abs(gap * 200 - round(gap * 200)) < Fraction("0.0102") for gap in opening
    ):
        return "coarse", None
    return "eligible", (key, opening)


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("unexpected S02 SHA-256")
    groups = defaultdict(list)
    flow = dict.fromkeys(FLOW, 0)
    with path.open(newline="", encoding="utf-8-sig") as source:
        for raw in csv.DictReader(source):
            tag, result = classify({key: value.strip() for key, value in raw.items()})
            flow[tag] += 1
            if result is not None:
                key, gaps = result
                groups[key].append(gaps)
    if sum(flow.values()) != 24237:
        raise ValueError("unexpected S02 row count")
    return flow, groups


def midranks(frequencies):
    """Use twice the centered midrank, an integer even when ranks tie."""
    total = frequencies.total()
    occupied = 0
    ranks = {}
    for value, frequency in sorted(frequencies.items()):
        ranks[value] = 2 * occupied + frequency - total
        occupied += frequency
    return ranks


def rank_correlation(pairs):
    x_freq = Counter()
    y_freq = Counter()
    for (x, y), weight in pairs.items():
        x_freq[x] += weight
        y_freq[y] += weight
    x_rank = midranks(x_freq)
    y_rank = midranks(y_freq)
    xx = sum(x_freq[key] * rank * rank for key, rank in x_rank.items())
    yy = sum(y_freq[key] * rank * rank for key, rank in y_rank.items())
    xy = sum(weight * x_rank[x] * y_rank[y] for (x, y), weight in pairs.items())
    return xy / math.sqrt(xx * yy) if xx and yy else None


def share_and_span(pairs):
    scores = Counter()
    for (first, rest), weight in pairs.items():
        span = first + rest
        scores[Fraction(first, span), span] += weight
    return scores


def cell_metrics(rows):
    scale = math.lcm(*(gap.denominator for row in rows for gap in row))
    real = Counter((int(row[0] * scale), int(sum(row[1:]) * scale)) for row in rows)
    opening = Counter()
    remainder = Counter()
    for (first, rest), count in real.items():
        opening[first] += count
        remainder[rest] += count
    product = Counter({
        (first, rest): first_count * rest_count
        for first, first_count in opening.items()
        for rest, rest_count in remainder.items()
    })
    return (
        rank_correlation(share_and_span(real)),
        rank_correlation(share_and_span(product)),
        rank_correlation(real),
    )


def remove_near_duplicates(rows):
    retained = []
    for row in rows:
        if not any(all(abs(a - b) <= DUP for a, b in zip(row, prior)) for prior in retained):
            retained.append(row)
    return retained


def date_metrics(cells):
    count = sum(cell[0] for cell in cells)
    observed = math.fsum(n * actual for n, actual, _, _ in cells) / count
    control = math.fsum(n * synthetic for n, _, synthetic, _ in cells) / count
    defined = [(n, rho) for n, _, _, rho in cells if rho is not None]
    covered = sum(n for n, _ in defined)
    diagnostic = math.fsum(n * rho for n, rho in defined) / covered if covered else None
    return {
        "marks": count, "strata": len(cells), "observed": observed, "control": control,
        "contrast": observed - control, "disjoint": diagnostic,
        "disjoint_missing_strata": len(cells) - len(defined),
        "disjoint_missing_marks": count - covered,
    }


def interval(values):
    generator = random.Random(20261229)
    n = len(values)
    draws = sorted(
        math.fsum(values[generator.randrange(n)] for _ in range(n)) / n
        for _ in range(10000)
    )
    limits = []
    for p in (0.025, 0.975):
        position = (len(draws) - 1) * p
        lower = math.floor(position)
        limits.append(draws[lower] + (position - lower) * (draws[lower + 1] - draws[lower]))
    return limits


def decision(n, bounds, deletion):
    if n < 12:
        return "inconclusive"
    low, high = min(bounds[0], deletion[0]), max(bounds[1], deletion[1])
    if high < -0.05:
        return "extra_negative"
    if low > 0.05:
        return "attenuation"
    if low >= -0.05 and high <= 0.05:
        return "within_margin"
    return "inconclusive"


def summarize(groups, deduplicate=False):
    by_date = defaultdict(list)
    flow = dict.fromkeys(
        ("removed_duplicates", "sparse_strata", "sparse_marks", "degenerate_strata", "degenerate_marks"),
        0,
    )
    for key, original in sorted(groups.items()):
        rows = remove_near_duplicates(original) if deduplicate else original
        count = len(rows)
        flow["removed_duplicates"] += len(original) - count
        if count < 6:
            flow["sparse_strata"] += 1
            flow["sparse_marks"] += count
            continue
        actual, control, diagnostic = cell_metrics(rows)
        if actual is None or control is None:
            flow["degenerate_strata"] += 1
            flow["degenerate_marks"] += count
            continue
        by_date[key[0]].append((count, actual, control, diagnostic))
    dates = {day: date_metrics(cells) for day, cells in sorted(by_date.items())}
    values = [day["contrast"] for day in dates.values()]
    n = len(values)
    mean = math.fsum(values) / n if n else None
    bounds = interval(values) if n else None
    deletion = None
    largest = None
    largest_omitted = None
    if n > 1:
        without = [(math.fsum(values) - value) / (n - 1) for value in values]
        deletion = [min(without), max(without)]
        largest = min(dates, key=lambda day: (-dates[day]["marks"], day))
        largest_omitted = without[list(dates).index(largest)]
    diagnostic = [day["disjoint"] for day in dates.values() if day["disjoint"] is not None]
    return {
        "flow": flow, "dates": dates, "n_dates": n,
        "n_marks": sum(day["marks"] for day in dates.values()),
        "n_strata": sum(day["strata"] for day in dates.values()),
        "observed": math.fsum(day["observed"] for day in dates.values()) / n if n else None,
        "control": math.fsum(day["control"] for day in dates.values()) / n if n else None,
        "contrast": mean, "interval": bounds, "leave_one_out": deletion,
        "largest_date": largest, "without_largest": largest_omitted,
        "positive_dates": sum(value > 0 for value in values),
        "negative_dates": sum(value < 0 for value in values),
        "zero_dates": sum(value == 0 for value in values),
        "disjoint": math.fsum(diagnostic) / len(diagnostic) if diagnostic else None,
        "disjoint_missing_dates": n - len(diagnostic),
        "disjoint_missing_strata": sum(day["disjoint_missing_strata"] for day in dates.values()),
        "disjoint_missing_marks": sum(day["disjoint_missing_marks"] for day in dates.values()),
        "decision": decision(n, bounds, deletion),
    }


def self_test():
    # A constant opening gives a mechanically perfect negative correlation.
    rows = [(Fraction(1, 10), Fraction(k, 100), Fraction(1, 10), Fraction(1, 10))
            for k in (5, 5, 10, 10, 15, 15)]
    assert cell_metrics(rows) == (-1, -1, None)
    assert len(remove_near_duplicates(rows)) == 3

    # Exclude a row outside the named-clan panel before reading any outcomes.
    assert classify({"clan_name": "PALI"}) == ("not_panel", None)
    assert decision(11, [-0.2, -0.1], [-0.2, -0.1]) == "inconclusive"
    print("SELF_TEST_PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.data is None or args.output is None:
        parser.error("--data and --output are required")
    flow, groups = load(args.data)
    payload = {
        "sha256": SHA, "flow": flow, "primary": summarize(groups),
        "deduplicate": summarize(groups, deduplicate=True),
    }
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    for name in ("primary", "deduplicate"):
        result = payload[name]
        print(f"{name}: {result['n_marks']} marks, {result['n_strata']} strata, "
              f"{result['n_dates']} dates, observed={result['observed']}, "
              f"control={result['control']}, contrast={result['contrast']}, "
              f"95% interval={result['interval']}, {result['decision']}")


if __name__ == "__main__":
    main()
