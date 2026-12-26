"""Independently reconstruct dusk support and moments by exact date-pair arithmetic."""

import csv
import hashlib
import io
import json
import math
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from itertools import combinations
from pathlib import Path

SOURCE = "81602e3ff7b26fbbbe691744db5477ea72607e67"
HERE = Path(__file__).resolve().parent
DEPTHS = {
    "dep01_s1": 1413, "dep02_s1": 1413, "dep03_s1": 2148,
    "dep01_s3": 712, "dep02_s3": 712, "dep03_s3": 1375, "dep04_s3": 1375,
    "dep01_s6": 685, "dep02_s6": 685, "dep03_s6": 685, "dep04_s6": 685,
    "dep02_s9_2": 1067, "dep03_s9": 1526, "dep04_s9": 1526,
}
SLOTS = {Decimal(value) for value in ("0", ".15", ".30", ".45", "1.45", "2.05")}


def read_tables():
    dates = defaultdict(list)
    coverage = {}
    pins = {path: digest for digest, path in (
        line.split() for line in (HERE / "inputs.sha256").read_text().splitlines()
    )}
    paths = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", SOURCE, "--", "experiments/dusk/pieces"],
        text=True,
    ).splitlines()
    if set(paths) != pins.keys() or {Path(p).stem for p in paths} != DEPTHS.keys():
        raise ValueError("source manifest mismatch")
    for path in paths:
        dep = Path(path).stem
        raw = subprocess.check_output(["git", "show", f"{SOURCE}:{path}"])
        if hashlib.sha256(raw).hexdigest() != pins[path]:
            raise ValueError(f"different source bytes: {path}")
        by_date = defaultdict(list)
        reader = csv.reader(io.StringIO(raw.decode()))
        header = next(reader)
        columns = [header.index(name) for name in ("date", "offset_h", "sec", "sperm")]
        for row in reader:
            day, time, seconds, clicks = (row[index] for index in columns)
            by_date[day].append((Decimal(time), seconds, clicks))
        stats = dict.fromkeys(("complete", "cutoff", "missing", "duplicate", "invalid"), 0)
        for day, rows in by_date.items():
            if dep == "dep04_s9" and day >= "2020-04-01":
                stats["cutoff"] += 1
                continue
            selected = [(time, sec, hits) for time, sec, hits in rows if time in SLOTS]
            if {time for time, _, _ in selected} != SLOTS:
                stats["missing"] += 1
            elif len(selected) != 6:
                stats["duplicate"] += 1
            else:
                try:
                    measured = [(t, Decimal(s), Decimal(c)) for t, s, c in selected]
                    if not all(
                        s.is_finite() and s > 0 and c.is_finite() and c >= 0
                        and c == c.to_integral_value()
                        for _, s, c in measured
                    ):
                        raise InvalidOperation
                except InvalidOperation:
                    stats["invalid"] += 1
                    continue
                late = sum(hits >= 3 for time, _, hits in measured if time > 1)
                middle = sum(hits >= 3 for time, _, hits in measured if time < 1)
                dates[day].append((dep, 50 * late - 25 * middle))
                stats["complete"] += 1
        coverage[dep] = dict(stats, represented=len(by_date))
    return dates, coverage


def recount(dates, omit_s6):
    cells = defaultdict(list)
    for day, detections in dates.items():
        shallow = sorted((dep, change) for dep, change in detections
                         if DEPTHS[dep] < 1100 and not (omit_s6 and DEPTHS[dep] == 685))
        deep = sorted((dep, change) for dep, change in detections if DEPTHS[dep] > 1300)
        if not (shallow and deep):
            continue
        week = tuple(date.fromisoformat(day).isocalendar()[:2])
        station_sets = tuple(tuple(dep for dep, _ in band) for band in (shallow, deep))
        x, y = (Fraction(sum(c for _, c in band), len(band)) for band in (shallow, deep))
        cells[week, station_sets].append((x, y))

    dates_used = 0
    weeks = set()
    sums = [0, 0, 0, 0]
    signs = Counter()
    support = defaultdict(list)
    for (week, station_sets), pairs in cells.items():
        count = len(pairs)
        if count < 2:
            continue
        dates_used += count
        weeks.add(week)
        for dep in sum(station_sets, ()):
            support[dep].append((week, count))
        for x, y in pairs:
            sums[0] += x
            sums[1] += y
            sums[2] += x - y
            signs[("+" if x > 0 else "-" if x < 0 else "0") +
                  ("+" if y > 0 else "-" if y < 0 else "0")] += 1
        # The sum of centered products equals the cross-date difference sum divided by n.
        sums[3] += sum((x1 - x2) * (y1 - y2) for (x1, y1), (x2, y2) in combinations(pairs, 2)) / count

    return {
        "dates": dates_used,
        "weeks": len(weeks),
        "common_dates": sum(map(len, cells.values())),
        "singleton_cells": sum(len(values) == 1 for values in cells.values()),
        "estimates": [float(s / dates_used) for s in sums] if dates_used else [],
        "sign_counts": dict(signs),
        "deployment_support": {
            dep: {"dates": sum(n for _, n in observations),
                  "weeks": len({week for week, _ in observations})}
            for dep, observations in support.items()
        },
    }


def main():
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / "score.json"
    reference = json.loads(path.read_text(encoding="utf-8"))
    dates, coverage = read_tables()
    if coverage != reference["input_coverage"]:
        raise ValueError("coverage disagreement")
    for label, omit_s6 in (("all", False), ("without_s6", True)):
        values = recount(dates, omit_s6)
        expected = reference[label]
        for key, value in values.items():
            if key == "estimates":
                if len(value) != len(expected[key]) or not all(
                    math.isclose(a, b, rel_tol=0, abs_tol=1e-10)
                    for a, b in zip(value, expected[key])
                ):
                    raise ValueError(f"{label} moments differ: {value} vs {expected[key]}")
            elif value != expected[key]:
                raise ValueError(f"{label} {key} differs: {value} vs {expected[key]}")
        print(f"{label}: {values['dates']} dates, {values['weeks']} weeks, moments {values['estimates']}")
    print("Independent eligibility, coverage, signs and exact pairwise moments match.")


if __name__ == "__main__":
    main()
