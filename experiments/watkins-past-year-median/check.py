"""Independently verify archive forecasts with integer exposure weights."""

import argparse
import csv
import hashlib
import json
import math
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from statistics import mean


def independently_read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
    )
    with path.open(encoding="utf-8-sig", newline="") as stream:
        archive = [r for r in csv.DictReader(stream) if r["recloc"] == "CAR" and int(r["year"]) <= 1995]
    keys = {(row["date"], row["grpvar"], row["codanum"]) for row in archive}
    assert len(keys) == len(archive) == 1551
    dates = defaultdict(list)
    for row in archive:
        if Decimal(row["nclicks"]) >= 5:
            day = datetime.strptime(row["date"], "%m/%d/%Y").date()
            assert day.year == int(row["year"])
            a, b, c, d = [Decimal(row[f"ICI{i}"]) * 1000 for i in (1, 2, 3, 4)]
            assert min(a, b, c, d) > 0
            dates[day].append(((c + d) / 2, max(Decimal(0), 2*b-a)))
    assert len(dates) == 14 and sum(map(len, dates.values())) == 1485
    return dates


def median(dates, years):
    days_per_year = {year: sum(day.year == year for day in dates) for year in years}
    masses = {day: days_per_year[day.year] * len(rows)
              for day, rows in dates.items() if day.year in years}
    common = math.lcm(*masses.values())
    distribution = defaultdict(int)
    for day, divisor in masses.items():
        for late, _ in dates[day]:
            distribution[late] += common // divisor
    ranked = sorted(distribution)
    threshold = common * len(years)
    accumulated = 0
    for index, late in enumerate(ranked):
        accumulated += distribution[late]
        if 2 * accumulated == threshold:
            return (late + ranked[index + 1]) / 2
        if 2 * accumulated > threshold:
            return late
    raise AssertionError("Missing weighted median")


def run(dates, omit=None):
    results = {}
    years = sorted({day.year for day in dates} - {omit})
    for index, year in enumerate(years[2:], 2):
        fit = median(dates, years[:index])
        recent = median(dates, years[index-1:index])
        evaluation = [rows for day, rows in dates.items() if day.year == year]
        averages = []
        count = 0
        comparisons = [0, 0, 0]
        for rows in evaluation:
            error = []
            for late, shape in rows:
                loss = [abs(late - prediction) for prediction in (Decimal("171.962500"), fit, recent, shape)]
                error.append(loss)
                comparisons[1 + (loss[1] > loss[0]) - (loss[1] < loss[0])] += 1
                count += 1
            averages.append(list(map(mean, zip(*error))))
        scores = dict(zip(("dominica", "earlier", "previous", "shape"), map(mean, zip(*averages))))
        results[str(year)] = {
            "mae": scores, "n": count, "dates": len(evaluation),
            "earlier_ms": fit, "previous_ms": recent, "wins_ties_losses": comparisons,
        }
    return results


def assert_equal(actual, expected):
    if isinstance(expected, dict):
        assert actual.keys() == expected.keys(), (actual.keys(), expected.keys())
        for key in expected:
            assert_equal(actual[key], expected[key])
    elif isinstance(expected, Decimal):
        assert math.isclose(actual, float(expected), rel_tol=0, abs_tol=1e-10), (actual, expected)
    else:
        assert actual == expected, (actual, expected)


def gain(results):
    return mean(row["mae"]["dominica"] - row["mae"]["earlier"] for row in results.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    dates = independently_read(args.input)
    results = run(dates)
    assert all(sum(len(rows) for d, rows in dates.items() if d.year == y) >= 20
               for y in {d.year for d in dates})
    assert sum(len(rows) for d, rows in dates.items() if d.year < 1984) >= 100
    raw = subprocess.check_output(
        [sys.executable, "-I", str(Path(__file__).with_name("score.py")), str(args.input)], text=True
    )
    actual = json.loads(raw)
    largest = 1990
    assert largest == max(map(int, results), key=lambda year: (results[str(year)]["n"], -year))
    rounded = {day: [((late / 5).quantize(Decimal(1), rounding="ROUND_HALF_EVEN") * 5, shape)
                     for late, shape in rows] for day, rows in dates.items()}
    average = {name: mean(row["mae"][name] for row in results.values())
               for name in ("dominica", "earlier", "previous", "shape")}
    omissions = {year: gain({y: row for y, row in results.items() if y != year}) for year in results}
    wins = sum(row["mae"]["earlier"] < row["mae"]["dominica"] for row in results.values())
    assert_equal(actual, {
        "scored": results, "average": average, "gain": gain(results), "winning_years": wins,
        "omissions": omissions, "largest": largest, "refit_gain": gain(run(dates, omit=largest)),
        "rounded_gain": gain(run(rounded)),
        "passes": gain(results) >= average["dominica"] / 20 and wins >= 3 and omissions[str(largest)] > 0,
    })
    cases = sum(row["n"] for row in results.values())
    days = sum(row["dates"] for row in results.values())
    print(f"Independent match: {cases} codas, {days} dates, {len(results)} scored years")
    print(f"Earlier archive {average['earlier']:.6f} ms vs fixed Dominica {average['dominica']:.6f} ms")
    print(f"Gain {gain(results):+.6f} ms; earlier median wins in {wins}/{len(results)} years")


if __name__ == "__main__":
    main()
