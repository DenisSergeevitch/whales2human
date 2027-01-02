"""Replay the frozen earlier-year calibration rule with exact arithmetic."""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from statistics import mean


SHA256 = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
PARENT = "17a427defdd6b1d084c02b253203027dbef7eb91"
DOMINICA = Fraction("171.962500")
NAMES = ("dominica", "earlier", "previous", "shape")


def intake(path):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != SHA256:
        raise ValueError("Wrong IDcall v2 digest")
    original = subprocess.check_output(
        ["git", "show", f"{PARENT}:experiments/watkins/aggregate.csv"], text=True
    )
    published = {
        row["calendar"]: int(row["scoreable"])
        for row in csv.DictReader(io.StringIO(original))
        if row["level"] == "day"
    }
    groups, seen = {}, {}
    by_year = defaultdict(lambda: defaultdict(list))
    short = 0
    for row in csv.DictReader(io.StringIO(content.decode("utf-8-sig"))):
        if row["recloc"] != "CAR" or int(row["year"]) > 1995:
            continue
        day = datetime.strptime(row["date"], "%m/%d/%Y").date()
        group, label = row["grpvar"], row["codanum"]
        key = day.isoformat(), group, label
        if not group or not label or day.year != int(row["year"]):
            raise ValueError("Malformed archive key")
        if groups.setdefault(group, day) != day:
            raise ValueError("A repertoire group spans dates")
        count = Fraction(row["nclicks"])
        if count < 1 or count.denominator != 1:
            raise ValueError("Invalid click count")
        marks = tuple(row[f"ICI{i}"] for i in range(1, 5))
        gaps = tuple(Fraction(value) * 1000 for value in marks) if count >= 5 else ()
        if any(gap <= 0 for gap in gaps):
            raise ValueError("Invalid first four gaps")
        fingerprint = count, gaps if gaps else marks
        if key in seen:
            if seen[key] != fingerprint:
                raise ValueError("Conflict at an annotation key")
            continue
        seen[key] = fingerprint
        if not gaps:
            short += 1
            continue
        g1, g2, g3, g4 = gaps
        by_year[day.year][key[0]].append((group, label, (g3 + g4) / 2, max(0, 2*g2-g1)))
    counts = {day: len(rows) for dates in by_year.values() for day, rows in dates.items()}
    years = {1981, 1983, 1984, 1987, 1990, 1994, 1995}
    if len(seen) != 1551 or short != 66 or sum(counts.values()) != 1485:
        raise ValueError("Archive intake differs from #44")
    if counts != published or len(counts) != 14 or by_year.keys() != years:
        raise ValueError("Archive date support differs from #44")
    return by_year


def weighted_median(archive, years, outcome):
    weighted = sorted(
        (outcome(late), Fraction(1, len(years) * len(archive[year]) * len(rows)))
        for year in years
        for rows in archive[year].values()
        for _, _, late, _ in rows
    )
    total = 0
    for index, (value, weight) in enumerate(weighted):
        total += weight
        if total == Fraction(1, 2):
            return (value + weighted[index + 1][0]) / 2
        if total > Fraction(1, 2):
            return value
    raise ValueError("No median available")


def panel(archive, outcome, omit=None, loss_writer=None):
    counts = {year: sum(map(len, dates.values())) for year, dates in archive.items()}
    results = {}
    for year, dates in sorted(archive.items()):
        if year == omit:
            continue
        prior = sorted(old for old, n in counts.items() if old < year and old != omit and n >= 20)
        if len(prior) < 2 or sum(counts[old] for old in prior) < 100:
            continue
        earlier = weighted_median(archive, prior, outcome)
        previous = weighted_median(archive, prior[-1:], outcome)
        date_errors = []
        wins = Counter()
        for day, rows in sorted(dates.items()):
            errors = []
            for group, label, late, shape in rows:
                observed = outcome(late)
                losses = tuple(abs(observed - p) for p in (DOMINICA, earlier, previous, shape))
                errors.append(losses)
                wins[(losses[1] > losses[0]) - (losses[1] < losses[0])] += 1
                if loss_writer is not None and losses[1] > losses[0]:
                    loss_writer.writerow((day, group, label, float(losses[0]), float(losses[1])))
            date_errors.append(tuple(mean(column) for column in zip(*errors)))
        results[year] = {
            "n": counts[year], "dates": len(dates), "earlier_ms": earlier,
            "previous_ms": previous, "mae": dict(zip(NAMES, map(mean, zip(*date_errors)))),
            "wins_ties_losses": [wins[i] for i in (-1, 0, 1)],
        }
    return results


def average(panel_by_year):
    return {name: mean(row["mae"][name] for row in panel_by_year.values()) for name in NAMES}


def gain(panel_by_year):
    scores = average(panel_by_year)
    return scores["dominica"] - scores["earlier"]


def report(archive, loss_writer):
    main = panel(archive, lambda value: value, loss_writer=loss_writer)
    if len(main) < 5 or sum(row["dates"] for row in main.values()) < 8:
        raise ValueError("Insufficient scoreable year or date support")
    largest = max(main, key=lambda year: (main[year]["n"], -year))
    omissions = {
        omitted: gain({year: row for year, row in main.items() if year != omitted})
        for omitted in main
    }
    scores = average(main)
    winning_years = sum(row["mae"]["earlier"] < row["mae"]["dominica"] for row in main.values())
    return {
        "scored": main, "average": scores, "gain": gain(main), "winning_years": winning_years,
        "omissions": omissions, "largest": largest,
        "refit_gain": gain(panel(archive, lambda value: value, omit=largest)),
        "rounded_gain": gain(panel(archive, lambda value: round(value / 5) * 5)),
        "passes": (gain(main) >= scores["dominica"] / 20
                   and winning_years >= 3 and omissions[largest] > 0),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--private-losses", type=Path)
    args = parser.parse_args()
    archive = intake(args.input)
    if args.private_losses is None:
        result = report(archive, None)
    else:
        with args.private_losses.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(("date", "group", "coda", "dominica_error_ms", "earlier_error_ms"))
            result = report(archive, writer)
    print(json.dumps(result, default=float, sort_keys=True))


if __name__ == "__main__":
    main()
