"""Measure exact catalogue-label retention over three matched timing shifts."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import random
from statistics import median

DIGEST = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
LIMIT = Fraction(1, 100)
AXES = ((1, -1, 0), (0, 1, -1), (1, 0, -1))
AREAS = ("BAL", "HEL")


@dataclass(frozen=True)
class Coda:
    number: int
    day: date
    area: str
    file: str
    label: str
    clean: bool
    gaps: tuple


def read(path, excluded):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != DIGEST:
        raise ValueError("S782M SHA-256 mismatch")
    codas = []
    for number, row in enumerate(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))), 2):
        try:
            count = int(row["nclicks"])
        except ValueError:
            excluded[number] = "invalid_click_count"
            continue
        if count != 4:
            excluded[number] = "other_click_count"
            continue
        try:
            day = date(*(int(row[key]) for key in ("year", "month", "day")))
            gaps = tuple(Fraction(Decimal(row[f"ICI{i}"])) for i in (1, 2, 3))
        except (InvalidOperation, OverflowError, ValueError):
            excluded[number] = "invalid_date_or_gap"
            continue
        area, file, label = (row[key].strip() for key in ("loc", "file", "codatype"))
        if area not in AREAS or not file or not label or min(gaps) <= 0:
            excluded[number] = "invalid_metadata_or_gap"
            continue
        codas.append(Coda(number, day, area, file, label, row["codacontam"].strip() == "clean", gaps))
    counts = Counter((coda.area, coda.day, coda.gaps) for coda in codas)
    kept = []
    for coda in codas:
        if counts[coda.area, coda.day, coda.gaps] == 1:
            kept.append(coda)
        else:
            excluded[coda.number] = "duplicate_vector"
    return kept


def fit(rows, area, year):
    held_files = {row.file for row in rows if row.area == area and row.day.year == year}
    samples = defaultdict(list)
    removed = Counter()
    for row in rows:
        if row.area == area and row.day.year != year and row.clean:
            if row.file in held_files:
                removed[row.file] += 1
            else:
                samples[row.label].append(row.gaps)
    centers = {
        label: tuple(median(coordinate) for coordinate in zip(*gaps))
        for label, gaps in samples.items()
        if len(gaps) >= 10
    }
    return centers, removed


def nearest(centers, gaps):
    return min(centers, key=lambda label: (
        sum((gap - center) ** 2 for gap, center in zip(gaps, centers[label])), label
    ))


def retention(centers, target, gaps, axis):
    low, high = -LIMIT, LIMIT
    center = centers[target]
    for label, rival in centers.items():
        if label == target:
            continue
        constant = sum((g - c) ** 2 - (g - r) ** 2 for g, c, r in zip(gaps, center, rival))
        slope = 2 * sum(d * (r - c) for d, c, r in zip(axis, center, rival))
        if slope > 0:
            high = min(high, -constant / slope)
        elif slope < 0:
            low = max(low, -constant / slope)
        elif constant > 0 or (constant == 0 and label < target):
            return Fraction(0)
        if low >= high:
            return Fraction(0)
    return (high - low) / (2 * LIMIT)


def diagnostic(centers, row, axis, width):
    labels = []
    for sign in (-1, 1):
        perturbed = tuple(g + sign * width * d for g, d in zip(row.gaps, axis))
        labels.append(nearest(centers, perturbed))
    return labels


def evaluate(rows, excluded):
    fits = {(area, year): fit(rows, area, year)
            for area, year in sorted({(row.area, row.day.year) for row in rows})}
    cases = []
    for row in rows:
        centers, _ = fits[row.area, row.day.year]
        if len(centers) < 2:
            excluded[row.number] = "insufficient_fold_templates"
            continue
        if row.label not in centers:
            excluded[row.number] = "unsupported_target"
            continue
        if min(row.gaps) <= LIMIT:
            excluded[row.number] = "short_gap"
            continue
        original = nearest(centers, row.gaps)
        cases.append({
            "row": row.number, "date": row.day.isoformat(), "area": row.area, "file": row.file,
            "target": row.label, "clean": row.clean, "original": original,
            "retention": [str(retention(centers, row.label, row.gaps, axis)) for axis in AXES],
            "at_1ms": [diagnostic(centers, row, axis, Fraction(1, 1000)) for axis in AXES],
            "at_10ms": [diagnostic(centers, row, axis, LIMIT) for axis in AXES],
        })
    folds = {
        f"{area}:{year}": {"types": sorted(centers), "shared_file_removals": dict(removed)}
        for (area, year), (centers, removed) in fits.items()
    }
    return {"excluded": {str(row): reason for row, reason in excluded.items()},
            "cases": cases, "folds": folds}


def date_rates(cases):
    day_rows = defaultdict(list)
    for case in cases:
        second, third, joint = map(Fraction, case["retention"])
        at_endpoints = []
        for key in ("at_1ms", "at_10ms"):
            values = [Fraction(labels.count(case["target"]), 2) for labels in case[key]]
            at_endpoints.extend(((values[0] + values[1]) / 2, values[2]))
        day_rows[case["date"]].append((Fraction(case["original"] == case["target"]),
                                      second, third, joint, (second + third) / 2 - joint,
                                      *at_endpoints))
    return {day: tuple(float(sum(column) / len(rows)) for column in zip(*rows))
            for day, rows in sorted(day_rows.items())}


def group_summary(cases):
    daily = date_rates(cases)
    dates = len(daily)
    summary = {"calls": len(cases), "dates": dates,
               "files": len({(case["area"], case["date"], case["file"]) for case in cases}),
               "area_dates": len({(case["area"], case["date"]) for case in cases})}
    if dates == 0:
        return summary
    names = ("as_marked", "second", "third", "joint", "gain",
             "single_1ms", "joint_1ms", "single_10ms", "joint_10ms")
    summary.update({name: sum(column) / dates for name, column in zip(names, zip(*daily.values()))})
    summary["single"] = (summary["second"] + summary["third"]) / 2
    summary["single_accuracy_change"] = summary["single"] - summary["as_marked"]
    summary["joint_accuracy_change"] = summary["joint"] - summary["as_marked"]
    return summary


def paired_interval(primary):
    by_year = defaultdict(list)
    for day, rates in date_rates(primary).items():
        by_year[day[:4]].append(rates[4])
    if not by_year:
        return None, None, None, 0
    years = [(sum(gains), len(gains)) for _, gains in sorted(by_year.items())]
    rng = random.Random(782)
    draws = []
    for _ in range(10_000):
        selected = [years[rng.randrange(len(years))] for _ in years]
        draws.append(sum(gain for gain, _ in selected) / sum(count for _, count in selected))
    draws.sort()
    counts = Counter(case["date"][:4] for case in primary)
    largest = min(counts, key=lambda year: (-counts[year], year))
    kept = [case for case in primary if not case["date"].startswith(largest)]
    return [draws[249], draws[9749]], largest, group_summary(kept).get("gain"), len(years)


def summarize(result):
    cases = result["cases"]
    primary = [case for case in cases if case["clean"] and case["original"] == case["target"]]
    estimate = group_summary(primary)
    area_summary = {area: group_summary([case for case in primary if case["area"] == area])
                    for area in AREAS}
    bounds, largest, omit_gain, years = paired_interval(primary)
    enough = (estimate["calls"] >= 100 and estimate["dates"] >= 20 and years >= 8
              and all(item["dates"] >= 6 for item in area_summary.values()))
    verdict = "inconclusive"
    if enough and bounds[1] < 0.02:
        verdict = "gain_below_target"
    if (enough and estimate["gain"] >= 0.02 and bounds[0] > 0 and omit_gain > 0
            and all(item["gain"] > 0 for item in area_summary.values())):
        verdict = "directional_candidate"
    daily = date_rates(primary)
    axis_switches = [sum(case["retention"][axis] != "1"
                         or any(label != case["target"] for label in case["at_10ms"][axis])
                         for case in primary) for axis in range(len(AXES))]
    return {
        "primary_axis_switch_counts": axis_switches,
        "exclusions": dict(Counter(result["excluded"].values())),
        "primary_excluded_flagged": sum(not case["clean"] for case in cases),
        "primary_excluded_clean_disagreement": sum(
            case["clean"] and case["original"] != case["target"] for case in cases
        ),
        "primary": estimate, "primary_by_area": area_summary,
        "primary_by_year": {year: group_summary(
            [case for case in primary if case["date"].startswith(year)]
        ) for year in sorted({case["date"][:4] for case in primary})},
        "primary_by_type": {label: group_summary(
            [case for case in primary if case["target"] == label]
        ) for label in sorted({case["target"] for case in primary})},
        "primary_date_signs": dict(Counter((values[4] > 0) - (values[4] < 0)
                                           for values in daily.values())),
        "primary_years": years, "ci95": bounds, "omitted_year": largest,
        "omitted_year_gain": omit_gain, "support": enough, "verdict": verdict,
        "wide": group_summary(cases),
        "wide_clean": group_summary([case for case in cases if case["clean"]]),
        "wide_flagged": group_summary([case for case in cases if not case["clean"]]),
        "wide_originally_correct": group_summary(
            [case for case in cases if case["original"] == case["target"]]
        ),
        "wide_originally_wrong": group_summary(
            [case for case in cases if case["original"] != case["target"]]
        ),
        "repeated_file_fold_count": sum(bool(fold["shared_file_removals"])
                                        for fold in result["folds"].values()),
        "repeated_training_rows_over_folds": sum(
            sum(fold["shared_file_removals"].values()) for fold in result["folds"].values()
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", type=Path, help="Write the complete private replay case list.")
    parser.add_argument("--by-date", action="store_true", help="Include primary rates for each date.")
    args = parser.parse_args()
    excluded = {}
    result = evaluate(read(args.source, excluded), excluded)
    if args.cases is not None:
        args.cases.write_text(json.dumps(result, sort_keys=True) + "\n", encoding="utf-8")
    summary = summarize(result)
    if args.by_date:
        primary = [case for case in result["cases"]
                   if case["clean"] and case["original"] == case["target"]]
        summary["by_date"] = {
            day: group_summary([case for case in primary if case["date"] == day])
            for day in date_rates(primary)
        }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
