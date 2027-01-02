"""Recount observed eligible opportunities and errors without importing the scorer."""
from collections import Counter
from datetime import datetime, timedelta
from decimal import Decimal
from fractions import Fraction
import gzip
import json
from math import isclose, log
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
SEASONS = (2022, 2023, 2024)


def load():
    trains = {}
    count = 0
    for season in SEASONS:
        path = f"experiments/slow-click-beat/trains-{season}.csv.gz"
        text = gzip.decompress(subprocess.check_output(["git", "show", f"{BASE}:{path}"])).decode()
        header, *lines = text.splitlines()
        columns = header.split(",")
        for line in lines:
            count += 1
            fields = line.split(",")
            recording = fields[columns.index("recording")]
            marks = tuple(Decimal(value) for value in fields[columns.index("slow_clicks")].split())
            trains.setdefault((recording, marks), season)
    return trains, count


def recount(trains, restrict):
    records = {}
    for (recording, marks), season in trains.items():
        differences = [end - start for start, end in zip(marks, marks[1:])]
        if len(differences) < 5 or any(gap <= 0 for gap in differences):
            continue
        if restrict and any(abs(2 * middle - start - end) <= Decimal(".0002")
                            for start, middle, end in zip(marks, marks[1:], marks[2:])):
            continue
        day = datetime.strptime(recording.split(".")[1][:8], "%Y%m%d").date()
        week = day - timedelta(days=day.weekday())
        rows = []
        for i in range(len(differences) - 4):
            a, b, c, recent, actual = differences[i:i + 5]
            past = sorted((a, b, c))
            four = sorted((a, b, c, recent))
            # Ratios yield the same log losses through a different calculation.
            pace = float(past[1])
            deviation = (float(recent) / pace) ** .5
            predictions = pace / deviation, pace * deviation, pace, float(four[1] * four[2]) ** .5
            rows.append([abs(log(float(actual) / prediction)) for prediction in predictions])
        records[recording, marks] = season, day, week, rows
    return records


def measure(records):
    week_days = Counter({(row[2], row[1]): 1 for row in records.values()})
    day_records = Counter({(row[1], key[0]): 1 for key, row in records.items()})
    days_per_week = Counter(week for week, _ in week_days)
    recordings_per_day = Counter(day for day, _ in day_records)
    trains_per_record = Counter(key[0] for key in records)
    errors = [0.] * 4
    opportunities = Counter()
    misses = 0
    for (name, _), (_, day, week, rows) in records.items():
        opportunities[week] += len(rows)
        scale = Fraction(1, len(days_per_week) * days_per_week[week] *
                         recordings_per_day[day] * trains_per_record[name] * len(rows))
        for row in rows:
            misses += row[0] > min(row[1:])
            for index, error in enumerate(row):
                errors[index] += scale * error
    counts = {"trains": len(records), "opportunities": sum(opportunities.values()),
              "recordings": len(trains_per_record), "days": len(recordings_per_day),
              "weeks": len(days_per_week)}
    return counts, errors, opportunities, misses


def confirm(records, expected):
    counts, errors, opportunities, misses = measure(records)
    assert all(expected[key] == value for key, value in counts.items()), counts
    if records:
        assert all(isclose(a, b, abs_tol=1e-12) for a, b in zip(errors, expected["errors"])), errors
        assert isclose(min(errors[1:]) - errors[0], expected["gain"], abs_tol=1e-12)
        largest = min(opportunities, key=lambda w: (-opportunities[w], w))
        assert largest.isoformat() == expected["largest_week"]
        assert opportunities[largest] == expected["largest_week_opportunities"]
        rest = {key: row for key, row in records.items() if row[2] != largest}
        if rest:
            _, errors, _, _ = measure(rest)
            assert isclose(min(errors[1:]) - errors[0], expected["gain_without_largest"], abs_tol=1e-12)
        for season, result in expected["seasons"].items():
            subset = {key: row for key, row in records.items() if row[0] == int(season)}
            season_counts, season_errors, _, _ = measure(subset)
            assert all(result[key] == value for key, value in season_counts.items())
            assert isclose(min(season_errors[1:]) - season_errors[0], result["gain"], abs_tol=1e-12)
    return counts, misses


def main():
    expected = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
    trains, rows = load()
    assert expected["inputs"] == {"listener_rows": rows, "unique_trains": len(trains)}
    primary, misses = confirm(recount(trains, restrict=True), expected["primary"])
    confirm(recount(trains, restrict=False), expected["with_possible_fill"])
    assert misses == expected["primary_misses"]
    print(f"Observed errors and counts independently checked for {primary['opportunities']} primary opportunities.")


if __name__ == "__main__":
    main()
