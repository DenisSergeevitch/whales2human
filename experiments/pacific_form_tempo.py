"""Cross-clan S02 form-pair forecasts. See pacific-form-tempo-plan.md."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite, log
from pathlib import Path
from random import Random
from statistics import mean, median

HASH = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
MISSING = {"", "NA", "#N/A", "NaN"}


def read(path, retain_repeats):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise SystemExit("Unexpected S02 digest")
    groups, copies, counts = defaultdict(list), set(), Counter()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            counts["input"] += 1
            day = row["date"]
            try:
                valid_day = date.fromisoformat(day).year == int(row["year"])
            except ValueError:
                valid_day = False
            clan, place, label = (row[name].strip() for name in ("clan_name", "loc", "coda_type"))
            count = int(row["nclicks"])
            if not valid_day:
                counts["date"] += 1
                continue
            if clan not in CLANS or place in MISSING or label in MISSING:
                counts["labels"] += 1
                continue
            if not 3 <= count <= 10:
                counts["count"] += 1
                continue
            fields = tuple(row[f"ICI{i}"].strip() for i in range(1, 31))
            try:
                gaps = tuple(float(value) for value in fields[:count - 1])
            except ValueError:
                gaps = ()
            extra_gaps = any(value not in MISSING and float(value) != 0 for value in fields[count - 1:])
            if len(gaps) != count - 1 or any(not isfinite(g) or g <= 0 for g in gaps) or extra_gaps:
                counts["intervals"] += 1
                continue
            copy = day, gaps
            if copy in copies and not retain_repeats:
                counts["repeat"] += 1
                continue
            copies.add(copy)
            groups[day, clan, place, (count, label)].append((line, log(mean(gaps))))
            counts["valid"] += 1
    return groups, counts


def contrasts(groups, counts):
    contexts = defaultdict(list)
    for (day, clan, place, form), calls in sorted(groups.items()):
        if len(calls) < 2:
            counts["singleton_forms"] += 1
            continue
        center = median(value for _, value in calls)
        contexts[day, clan, place].append((form, center, [line for line, _ in calls]))
    for (day, clan, place), forms in sorted(contexts.items()):
        for (short, a, a_lines), (long, b, b_lines) in combinations(forms, 2):
            if short[0] == long[0]:
                continue
            scale = log(long[0] - 1) - log(short[0] - 1)
            yield (day, clan, place, short, long), scale, b - a, (a_lines, b_lines)


def pair_forecast(donors, year, clan, same_clan):
    days = {day for day, group in donors if day[:4] != year and (group == clan) == same_clan}
    if len(days) < 3 or len({day[:4] for day in days}) < 2:
        return None
    by_clan = defaultdict(list)
    for (day, group), values in donors.items():
        if day in days and (group == clan) == same_clan:
            by_clan[group].append(mean(values))
    return mean(mean(values) for values in by_clan.values())


def forecasts(values):
    pair_cells = defaultdict(lambda: defaultdict(list))
    context_sums = defaultdict(Counter)
    for (day, clan, _, short, long), scale, y, _ in values:
        pair_cells[short, long][day, clan].append(y)
        context_sums[day, clan].update(xy=scale * y, xx=scale**2, n=1)
    years = {key[0][:4] for key, *_ in values}
    slope = {}
    for year in sorted(years):
        for excluded in sorted(CLANS):
            by_day = defaultdict(Counter)
            for (day, clan), sums in context_sums.items():
                if day[:4] != year and clan != excluded:
                    by_day[day].update(sums)
            xx = sum(value["xx"] / value["n"] for value in by_day.values())
            if xx:
                slope[year, excluded] = sum(value["xy"] / value["n"] for value in by_day.values()) / xx
    scored = []
    for key, scale, y, locators in values:
        day, clan, _, short, long = key
        year = day[:4]
        donor = pair_cells[short, long]
        transfer = pair_forecast(donor, year, clan, False)
        if transfer is not None:
            local = pair_forecast(donor, year, clan, True)
            scored.append((key, y, transfer, scale * slope[year, clan], local, locators))
    return scored


def date_losses(rows):
    grouped = defaultdict(list)
    for (day, *_), y, transfer, length, _, _ in rows:
        grouped[day].append((abs(y - transfer), abs(y - length), abs(y)))
    return {day: tuple(map(mean, zip(*loss))) for day, loss in grouped.items()}


def losses(rows):
    return tuple(map(mean, zip(*date_losses(rows).values())))


def intervals(rows):
    by_year = defaultdict(list)
    for day, (pair, length, zero) in date_losses(rows).items():
        by_year[day[:4]].append((length - pair, zero - pair))
    bins = [tuple(map(sum, zip(*days))) + (len(days),) for _, days in sorted(by_year.items())]
    rng, bootstrap = Random(129806), []
    for _ in range(10_000):
        length, zero, count = map(sum, zip(*rng.choices(bins, k=len(bins))))
        bootstrap.append((length / count, zero / count))
    return [(sorted(draws)[249], sorted(draws)[9749]) for draws in zip(*bootstrap)]


def report(rows, counts, candidates):
    print("screen", dict(counts), "eligible contrasts", candidates, "unsupported", candidates - len(rows))
    if not rows:
        print("No supported targets")
        return
    dates = Counter(key[0] for key, *_ in rows)
    clans = Counter(key[1] for key, *_ in rows)
    years = Counter(key[0][:4] for key, *_ in rows)
    pairs = Counter(key[3:] for key, *_ in rows)
    print("coverage", len(rows), len(dates), len(years), len(clans), len(pairs))
    primary = losses(rows)
    ci = intervals(rows)
    print("losses transfer, length, zero", primary, "gain intervals", ci)
    signs = Counter(((y > 0) - (y < 0), (p > 0) - (p < 0)) for _, y, p, *_ in rows)
    print("signs observed, predicted", sorted(signs.items()))
    for title, group, levels in (
        ("clan", lambda key: key[1], clans),
        ("year", lambda key: key[0][:4], years),
        ("pair", lambda key: key[3:], pairs),
    ):
        print(title, [(key, n, losses([r for r in rows if group(r[0]) == key])) for key, n in sorted(levels.items())])
    biggest_day = max(dates, key=lambda key: (dates[key], key))
    biggest_pair = max(pairs, key=lambda key: (pairs[key], key))
    omissions = [
        ("largest date", [r for r in rows if r[0][0] != biggest_day]),
        ("largest pair", [r for r in rows if r[0][3:] != biggest_pair]),
        *((f"year {year}", [r for r in rows if r[0][0][:4] != year]) for year in sorted(years)),
    ]
    omitted_losses = [(name, len(panel), losses(panel)) for name, panel in omissions if panel]
    print("omissions", omitted_losses)
    local_cells = defaultdict(list)
    for key, y, p, _, local, _ in rows:
        if local is not None:
            local_cells[key[0]].append((abs(y - p), abs(y - local)))
    if local_cells:
        totals = [tuple(map(mean, zip(*values))) for values in local_cells.values()]
        print("same-clan control", sum(map(len, local_cells.values())), len(local_cells), tuple(map(mean, zip(*totals))))
    supported = all(a >= b for a, b in zip(
        (len(rows), len(dates), len(years), len(clans), len(pairs)), (30, 10, 5, 3, 5)
    ))
    stable = len(omitted_losses) == len(omissions) and all(a < min(b, c) for _, _, (a, b, c) in omitted_losses)
    if supported and primary[0] <= 0.95 * min(primary[1:]) and all(lo > 0 for lo, _ in ci) and stable:
        print("decision: supports transfer")
    elif supported and any(hi <= 0 for _, hi in ci):
        print("decision: evidence against useful transfer")
    else:
        print("decision: inconclusive")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--audit", type=Path, help="private scores and derived source row locators")
    parser.add_argument("--retain-repeats", action="store_true")
    args = parser.parse_args()
    groups, counts = read(args.input, args.retain_repeats)
    values = list(contrasts(groups, counts))
    rows = forecasts(values)
    report(rows, counts, len(values))
    if args.audit:
        args.audit.write_text(json.dumps(rows), encoding="utf-8")


if __name__ == "__main__":
    main()
