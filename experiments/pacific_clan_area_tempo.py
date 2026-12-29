"""Exact-form tempo forecasts using different clan and area histories."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
import json
from math import isfinite, log
from pathlib import Path
from random import Random
from statistics import mean, median

DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "NA", "#N/A", "NaN"}
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}


def integer(value):
    try:
        return int(value)
    except ValueError:
        return None


def intervals(row, count):
    fields = [row[f"ICI{i}"].strip() for i in range(1, 31)]
    try:
        gaps = tuple(float(value) for value in fields[:count - 1])
        valid_tail = all(value in MISSING or float(value) == 0 for value in fields[count - 1:])
    except ValueError:
        return ()
    return gaps if valid_tail and all(isfinite(gap) and gap > 0 for gap in gaps) else ()


def cells_from(path, retain_repeats):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("Unexpected S02 digest")
    grouped, groups_by_year, seen = defaultdict(list), defaultdict(set), set()
    counts = Counter(dict.fromkeys(("input", "date", "labels", "count", "intervals", "repeat", "valid", "singleton"), 0))
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            counts["input"] += 1
            day = row["date"]
            try:
                observed = date.fromisoformat(day)
            except ValueError:
                observed = None
            if observed is None or day != observed.isoformat() or observed.year != integer(row["year"]):
                counts["date"] += 1
                continue
            clan, area, label, group = (row[name].strip() for name in ("clan_name", "loc", "coda_type", "grpvar"))
            if group not in MISSING:
                groups_by_year[day[:4]].add(group)
            if clan not in CLANS or {area, label, group} & MISSING:
                counts["labels"] += 1
                continue
            count = integer(row["nclicks"].strip())
            if count not in range(3, 11):
                counts["count"] += 1
                continue
            gaps = intervals(row, count)
            if not gaps:
                counts["intervals"] += 1
                continue
            repeat = day, gaps
            if repeat in seen and not retain_repeats:
                counts["repeat"] += 1
                continue
            seen.add(repeat)
            grouped[day, area, clan, count, label].append((line, group, log(mean(gaps))))
            counts["valid"] += 1
    cells = {}
    for key, calls in sorted(grouped.items()):
        groups = {group for _, group, _ in calls}
        if len(calls) == 1:
            counts["singleton"] += 1
            continue
        cells[key] = ([line for line, _, _ in calls], groups, median(x for _, _, x in calls))
    return cells, groups_by_year, counts


def profiles(cells, groups_by_year):
    by_form = defaultdict(list)
    for key, value in cells.items():
        by_form[key[3:]].append((key, value))
    for target, (locators, _, observed) in cells.items():
        day, area, clan, count, label = target
        year = int(day[:4])
        purged_days = {f"{year - 1:04d}-12-31", f"{year + 1:04d}-01-01"}
        nearest = ({}, {})
        for donor, (_, groups, tempo) in by_form[count, label]:
            donor_day, donor_area, donor_clan, _, _ = donor
            donor_year = donor_day[:4]
            if donor_year == day[:4] or donor_day in purged_days or groups & groups_by_year[day[:4]]:
                continue
            if donor_clan == clan and donor_area != area:
                arm = 0
            elif donor_area == area and donor_clan != clan:
                arm = 1
            else:
                continue
            offset = abs(season_day(donor_day) - season_day(day))
            candidate = (offset, donor, tempo)
            if donor_year not in nearest[arm] or candidate < nearest[arm][donor_year]:
                nearest[arm][donor_year] = candidate
        paired_years = sorted(nearest[0].keys() & nearest[1].keys())
        if not paired_years:
            continue
        selected = [[arm[year] for year in paired_years] for arm in nearest]
        a, b = [mean(tempo for _, _, tempo in library) for library in selected]
        yield {
            "key": target, "lines": locators, "observed": observed,
            "donors": [[key for _, key, _ in library] for library in selected],
            "forecast": [a, b, (a + b) / 2],
        }


def season_day(day):
    return date.fromisoformat("2000" + day[4:]).toordinal()


def loss(row):
    return tuple(abs(predicted - row["observed"]) for predicted in row["forecast"])


def dates(rows):
    losses_by_date = defaultdict(list)
    for row in rows:
        losses_by_date[row["key"][0]].append(loss(row))
    return {day: tuple(map(mean, zip(*losses))) for day, losses in losses_by_date.items()}


def errors(rows):
    return tuple(map(mean, zip(*dates(rows).values())))


def difference(rows):
    a, b, *_ = errors(rows)
    return b - a


def without(rows, subset):
    excluded = {row["key"] for row in subset}
    return [row for row in rows if row["key"] not in excluded]


def interval(by_date):
    by_year = defaultdict(list)
    for day, (clan, local, _) in sorted(by_date.items()):
        by_year[day[:4]].append(local - clan)
    years = [(sum(gains), len(gains)) for gains in by_year.values()]
    rng = Random(129817)
    draws = []
    for _ in range(10_000):
        sample = rng.choices(years, k=len(years))
        draws.append(sum(gain for gain, _ in sample) / sum(n for _, n in sample))
    draws.sort()
    return draws[249], draws[9749]


def summarize(rows, all_cells):
    print("Scored", len(rows), "of", all_cells, "cells, abstentions", all_cells - len(rows))
    if not rows:
        return
    by_date = dates(rows)
    years, areas, clans, forms = (set() for _ in range(4))
    partitions = {key: defaultdict(list) for key in ("year", "area", "clan")}
    for row in rows:
        day, area, clan, count, label = row["key"]
        years.add(day[:4])
        areas.add(area)
        clans.add(clan)
        forms.add((count, label))
        for key, value in zip(partitions, (day[:4], area, clan)):
            partitions[key][value].append(row)
    print("Dates, years, areas, clans, forms:", len(by_date), len(years), len(areas), len(clans), len(forms))
    print("Paired donor years (per-cell histogram):", sorted(Counter(len(row["donors"][0]) for row in rows).items()))
    print("Clan / local / midpoint loss:", *(f"{value:.9f}" for value in errors(rows)))
    ci = interval(by_date)
    print(f"Local minus clan gain: {difference(rows):+.9f}, interval [{ci[0]:+.9f}, {ci[1]:+.9f}]")
    for label, pairs in (("cells", map(loss, rows)), ("dates", by_date.values())):
        contests = Counter((local > clan) - (clan > local) for clan, local, _ in pairs)
        print(f"Clan/local/tie {label}:", contests[1], contests[-1], contests[0])
    for key, blocks in partitions.items():
        for value, subset in sorted(blocks.items()):
            outside = without(rows, subset)
            omitted = f"{difference(outside):+.9f}" if outside else "NA"
            print(key, value, "cells", len(subset), "dates", len(dates(subset)),
                  "losses", *(f"{e:.9f}" for e in errors(subset)), "without gain", omitted)
    sizes = Counter(row["key"][0] for row in rows)
    largest = min(sizes, key=lambda day: (-sizes[day], day))
    outside = [row for row in rows if row["key"][0] != largest]
    if outside:
        print(f"Without largest date {largest} ({sizes[largest]} cells): {difference(outside):+.9f}")
    verdict = "unresolved"
    if len(rows) >= 30 and len(by_date) >= 10 and len(years) >= 5 and len(clans) >= 3 and len(areas) >= 3:
        checks = [difference(outside)]
        for key in ("year", "area"):
            for subset in partitions[key].values():
                checks.append(difference(without(rows, subset)))
        clan, local, _ = errors(rows)
        if clan <= .95 * local and ci[0] > 0 and min(checks) > 0:
            verdict = "same clan elsewhere"
        if local <= .95 * clan and ci[1] < 0 and max(checks) < 0:
            verdict = "other clan locally"
    print("Frozen verdict:", verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--retain-repeats", action="store_true")
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    cells, groups_by_year, counts = cells_from(args.source, args.retain_repeats)
    rows = list(profiles(cells, groups_by_year))
    print("Row exclusions and singleton cells:", dict(sorted(counts.items())))
    summarize(rows, len(cells))
    print("Sensitivity: at least two paired donor years")
    summarize([row for row in rows if len(row["donors"][0]) >= 2], len(cells))
    if args.audit:
        payload = {
            "counts": counts, "cells": [[key, fields[0]] for key, fields in cells.items()],
            "rows": rows,
        }
        args.audit.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
