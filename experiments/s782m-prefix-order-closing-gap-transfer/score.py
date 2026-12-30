"""Score the frozen opposing-region predictions from the pinned table."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from itertools import combinations
from math import log
from pathlib import Path
from random import Random
from statistics import median, mean

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
SECOND = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039),
          2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
AREAS = ("BAL", "HEL")


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S782M digest")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for raw in csv.DictReader(stream):
            try:
                day = date(*(int(raw[k]) for k in ("year", "month", "day")))
            except ValueError:
                day = None
            count = int(raw["nclicks"])
            try:
                gaps = tuple(Decimal(raw[f"ICI{i}"]) for i in range(1, count)) if 3 <= count <= 10 else ()
            except InvalidOperation:
                gaps = ()
            if not all(g.is_finite() and g > 0 for g in gaps):
                gaps = ()
            yield (day, raw["loc"], raw["grpvar"], raw["file"], raw["codatype"],
                   count, gaps, raw["codacontam"], int(raw["codanum"]))


def prior_dates(rows, four_only):
    cells = defaultdict(lambda: defaultdict(Counter))
    qualifying = [r for r in rows if all(r[:5]) and r[6] and (not four_only or r[5] == 4)]
    duplicates = Counter((r[0], r[1], r[6]) for r in qualifying)
    for day, area, rep, file, label, count, gaps, clean, _ in qualifying:
        if duplicates[day, area, gaps] == 1 and (not four_only or clean == "clean"):
            cells[day, area, rep][file][label, count] += 1
    minimum = 2 if four_only else 1
    return {day for (day, _, _), files in cells.items()
            if any(sum(a[key] >= minimum and b[key] >= minimum for key in a.keys() & b.keys()) >= 2
                   for a, b in combinations(files.values(), 2))}


def eligible(rows, spent):
    areas = defaultdict(set)
    for day, area, *_ in rows:
        areas[day].add(area)
    retained, excluded = defaultdict(list), defaultdict(list)
    seen = set()
    for day, area, rep, file, _, count, gaps, clean, key in sorted(rows, key=lambda r: r[-1]):
        vector = (area, day, gaps)
        if day not in spent:
            reason = "outside_used_dates"
        elif area not in AREAS or set(AREAS) <= areas[day]:
            reason = "invalid_or_cross_area"
        elif count != 4:
            reason = "other_click_count"
        elif not (rep.strip() and file.strip() and gaps and min(gaps) >= Decimal(".015")):
            reason = "metadata_or_gaps"
        elif clean.strip().casefold() != "clean":
            reason = "flagged"
        elif key in SECOND:
            reason = "known_second_mark"
        elif vector in seen:
            reason = "remaining_exact_repeat"
        else:
            seen.add(vector)
            a, b, y = (log(float(g)) for g in gaps)
            retained[area].append((day, (rep, file), key, (a + b) / 2, b - a, y))
            continue
        excluded[reason].append(key)
    return retained, excluded


def nearest(days, pace, tilt, ordered):
    q = tilt if ordered else abs(tilt)
    nearest_days = []
    for day, calls in days.items():
        distance, key, y = min((abs(pace - p) + abs(q - (d if ordered else abs(d))) / 2, key, y)
                               for _, _, key, p, d, y in calls)
        nearest_days.append((distance, day, key, y))
    return sorted(nearest_days)[:6]


def summarize(cases, omit=None, close=False):
    files = defaultdict(list)
    for day, file, _, y, ordered, baseline in cases:
        if day == omit:
            continue
        first, second = ([r for r in model if r[1] != omit][:5] for model in (ordered, baseline))
        if close and max(first[-1][0], second[-1][0]) > log(1.25):
            continue
        a, b = (abs(y - median(r[3] for r in model)) for model in (first, second))
        files[day, file].append((a, b))
    days = defaultdict(list)
    for (day, _), errors in files.items():
        days[day].append(tuple(map(mean, zip(*errors))))
    day_errors = {day: tuple(map(mean, zip(*errors))) for day, errors in sorted(days.items())}
    result = {"calls": sum(map(len, files.values())), "files": len(files), "days": len(days),
              "years": len({d.year for d in days})}
    if days:
        result["ordered"], result["baseline"] = map(mean, zip(*day_errors.values()))
        result["gain"] = result["baseline"] - result["ordered"]
    return result, day_errors


def interval(day_errors):
    years = defaultdict(list)
    for day, (a, b) in day_errors.items():
        years[day.year].append(b - a)
    groups = list(years.values())
    rng = Random(78253)
    estimates = sorted(mean(gain for _ in groups for gain in groups[rng.randrange(len(groups))])
                       for _ in range(10_000))
    return estimates[249], estimates[9749]


def run(path):
    rows = list(read(path))
    prior, nested = (prior_dates(rows, flag) for flag in (False, True))
    if len(prior) != 57 or len(nested) != 22 or not nested <= prior:
        raise ValueError("Spent-date inventory disagrees with #3956")
    calls, excluded = eligible(rows, prior)
    days = {area: defaultdict(list) for area in AREAS}
    for area in AREAS:
        for call in calls[area]:
            days[area][call[0]].append(call)
    summary = {"input_calls": len(rows), "prior_dates": [len(prior), len(nested)],
               "exclusions": {k: len(v) for k, v in excluded.items()}}
    private = {"exclusions": excluded, "prior_dates": sorted(prior), "nested_dates": sorted(nested)}
    if any(len(group) < 8 or len({d.year for d in group}) < 5 for group in days.values()):
        summary["verdict"] = "INSUFFICIENT_COVERAGE"
        return summary, private
    busiest = {area: min(group, key=lambda d: (-len(group[d]), d)) for area, group in days.items()}
    comparisons = []
    for source, target in (AREAS, AREAS[::-1]):
        cases = [(day, file, key, y, nearest(days[source], p, d, True),
                  nearest(days[source], p, d, False)) for day, file, key, p, d, y in calls[target]]
        result, day_errors = summarize(cases)
        result["interval"] = interval(day_errors)
        result["omissions"] = {area: summarize(cases, omit)[0] for area, omit in busiest.items()}
        result["close"] = summarize(cases, close=True)[0]
        result["wins"] = sum(a < b for a, b in day_errors.values())
        direction = f"{source}_to_{target}"
        private[direction] = {"cases": cases, "day_errors": list(day_errors.items()),
                              "busiest": list(busiest.items())}
        summary[direction] = result
        comparisons.append(result)
    if all(r["gain"] >= .015 and r["interval"][0] > 0 and
           all(v["gain"] > 0 for v in r["omissions"].values()) for r in comparisons):
        verdict = "SUPPORTED_ON_REUSED_DATES"
    elif any(r["interval"][1] < .015 for r in comparisons):
        verdict = "BILATERAL_TARGET_FAILED"
    else:
        verdict = "INCONCLUSIVE"
    summary["verdict"] = verdict
    return summary, private


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path, help="private case inventory")
    args = parser.parse_args()
    summary, private = run(args.input)
    if args.cases:
        args.cases.write_text(json.dumps(private, default=str) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
