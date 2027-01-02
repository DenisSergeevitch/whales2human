"""Independently replay the coda timing stress test with integer mark units."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
import io
import json
from math import lcm
from pathlib import Path
import random

HASH = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
MOVES = ((1, -1, 0), (0, 1, -1), (1, 0, -1))


def inventory(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HASH:
        raise ValueError("Wrong version of the S782M table")
    groups = defaultdict(list)
    skipped = {}
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    for index, entry in enumerate(reader, start=2):
        try:
            clicks = int(entry["nclicks"])
        except ValueError:
            skipped[str(index)] = "invalid_click_count"
            continue
        if clicks != 4:
            skipped[str(index)] = "other_click_count"
            continue
        try:
            y, m, d = (int(entry[field]) for field in ("year", "month", "day"))
            day = datetime(y, m, d).date().isoformat()
            decimal_gaps = [Decimal(entry["ICI" + str(i)]) for i in (1, 2, 3)]
            gaps = tuple(Fraction(value) for value in decimal_gaps)
        except (InvalidOperation, OverflowError, ValueError):
            skipped[str(index)] = "invalid_date_or_gap"
            continue
        region = entry["loc"].strip()
        file = entry["file"].strip()
        label = entry["codatype"].strip()
        if region not in ("BAL", "HEL") or not file or not label or any(g <= 0 for g in gaps):
            skipped[str(index)] = "invalid_metadata_or_gap"
            continue
        clean = entry["codacontam"].strip() == "clean"
        groups[region, day, gaps].append((index, file, label, clean))

    rows = []
    units = 2000
    for (region, day, gaps), copies in groups.items():
        if len(copies) != 1:
            skipped.update((str(index), "duplicate_vector") for index, *_ in copies)
            continue
        index, file, label, clean = copies[0]
        units = lcm(units, *(2 * gap.denominator for gap in gaps))
        rows.append((index, day, region, file, label, clean, gaps))
    blocks = defaultdict(list)
    for index, day, region, file, label, clean, gaps in sorted(rows):
        scaled = tuple(int(gap * units) for gap in gaps)
        blocks[region, day[:4]].append((index, day, region, file, label, clean, scaled))
    return blocks, skipped, units


def midpoint(values):
    values = sorted(values)
    left = values[(len(values) - 1) // 2]
    right = values[len(values) // 2]
    return (left + right) // 2


def centers_for(region, year, blocks, file_ids):
    removed = Counter()
    by_label = defaultdict(list)
    for (candidate_region, candidate_year), rows in blocks.items():
        if candidate_region != region or candidate_year == year:
            continue
        for _, _, _, file, label, clean, gaps in rows:
            if clean and file in file_ids:
                removed[file] += 1
            elif clean:
                by_label[label].append(gaps)
    return {label: tuple(map(midpoint, zip(*items))) for label, items in by_label.items()
            if len(items) >= 10}, removed


def lines(centers, gaps, move):
    return {
        label: (sum(c * (c - 2 * g) for c, g in zip(center, gaps)),
                -2 * sum(c * direction for c, direction in zip(center, move)))
        for label, center in centers.items()
    }


def winner(models, point):
    return min((intercept + slope * point, label)
               for label, (intercept, slope) in models.items())[1]


def span(models, target, bound):
    """The target can change winner status only where its line meets a rival."""
    intercept, slope = models[target]
    points = {-bound, bound}
    for other_intercept, other_slope in models.values():
        if other_slope == slope:
            continue
        crossing = Fraction(other_intercept - intercept, slope - other_slope)
        if -bound < crossing < bound:
            points.add(crossing)
    sorted_points = sorted(points)
    matching = Fraction(0)
    for start, stop in zip(sorted_points, sorted_points[1:]):
        middle = (Fraction(start) + stop) / 2
        if winner(models, middle) == target:
            matching += stop - start
    return matching / (2 * bound)


def replay(path):
    blocks, skipped, units = inventory(path)
    bound, small_bound = units // 100, units // 1000
    cases = []
    fold_info = {}
    for (region, year), test in blocks.items():
        file_ids = {item[3] for item in test}
        centers, removed = centers_for(region, year, blocks, file_ids)
        fold_info[region + ":" + year] = {"types": sorted(centers),
                                          "shared_file_removals": dict(removed)}
        for index, day, _, file, label, clean, gaps in test:
            if len(centers) < 2:
                skipped[str(index)] = "insufficient_fold_templates"
            elif label not in centers:
                skipped[str(index)] = "unsupported_target"
            elif min(gaps) <= bound:
                skipped[str(index)] = "short_gap"
            else:
                models = [lines(centers, gaps, move) for move in MOVES]
                cases.append({
                    "row": index, "date": day, "area": region, "file": file,
                    "target": label, "clean": clean, "original": winner(models[0], 0),
                    "retention": [str(span(model, label, bound)) for model in models],
                    "at_1ms": [[winner(model, -small_bound), winner(model, small_bound)]
                               for model in models],
                    "at_10ms": [[winner(model, -bound), winner(model, bound)]
                                for model in models],
                })
    return {"excluded": skipped, "cases": sorted(cases, key=lambda item: item["row"]),
            "folds": fold_info}


def compute_daily(rows):
    grouped = defaultdict(list)
    for row in rows:
        axis_2, axis_3, joint = tuple(map(Fraction, row["retention"]))
        single = (axis_2 + axis_3) / 2
        baseline = int(row["target"] == row["original"])
        grouped[row["date"]].append((single, joint, single - joint, baseline))
    values = {}
    for day, items in sorted(grouped.items()):
        values[day] = tuple(sum(Fraction(value) for value in col) / len(items) for col in zip(*items))
    return values


def aggregate(daily):
    if daily:
        return {key: float(sum(values) / len(daily))
                for key, values in zip(("single", "joint", "gain", "as_marked"), zip(*daily.values()))}
    return None


def interval(daily):
    blocks = defaultdict(list)
    for day, (_, _, gain, _) in daily.items():
        blocks[day[:4]].append(gain)
    if not blocks:
        return None
    years = sorted(blocks)
    gains = [float(sum(blocks[year])) for year in years]
    counts = [len(blocks[year]) for year in years]
    rng = random.Random(782)
    draws = []
    for _ in range(10_000):
        indices = Counter(rng.randrange(len(years)) for _ in years)
        total = sum(gains[i] * n for i, n in indices.items())
        count = sum(counts[i] * n for i, n in indices.items())
        draws.append(total / count)
    draws.sort()
    return [draws[249], draws[9749]]


def reconcile(expected, actual):
    for field in ("folds", "excluded"):
        if actual[field] != expected[field]:
            raise ValueError(f"Case file mismatch in {field}")
    if len(actual["cases"]) != len(expected["cases"]):
        raise ValueError("Different number of scored case rows")
    for observed, saved in zip(actual["cases"], expected["cases"]):
        if observed != saved:
            raise ValueError(f"Case mismatch for CSV row {observed['row']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", type=Path, help="Verify against the scorer's private case list.")
    args = parser.parse_args()
    result = replay(args.source)
    if args.cases is not None:
        reconcile(json.loads(args.cases.read_text(encoding="utf-8")), result)
        print("Case-by-case verification passed for all folds, exclusions and scored rows.")
    wide = result["cases"]
    primary = [row for row in wide if row["clean"] and row["target"] == row["original"]]
    daily = compute_daily(primary)
    counts = Counter(row["date"][:4] for row in primary)
    largest = min(counts, key=lambda year: (-counts[year], year)) if counts else None
    kept = {day: rates for day, rates in daily.items() if day[:4] != largest}
    omitted = aggregate(kept)
    wide_daily = compute_daily(wide)
    print(json.dumps({
        "primary": {"calls": len(primary), "dates": len(daily), **(aggregate(daily) or {})},
        "wide": {"calls": len(wide), "dates": len(wide_daily), **(aggregate(wide_daily) or {})},
        "excluded": len(result["excluded"]), "ci95": interval(daily),
        "omitted_year": largest, "omitted_year_gain": omitted["gain"] if omitted else None,
    }, indent=2))


if __name__ == "__main__":
    main()
