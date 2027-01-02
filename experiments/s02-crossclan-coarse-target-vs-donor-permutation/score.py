"""Cross donor and target exclusions in the T-680 retrospective comparison."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from itertools import permutations, product
from math import comb, fsum, log2
from pathlib import Path
from statistics import fmean

DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
ARMS = ("neither", "donors", "targets", "both")


def load(path, omit_conflict=False):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S02 v2 checksum mismatch")
    counts, groups, seen = Counter(), defaultdict(list), set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        gap_names = [key for key in reader.fieldnames if key.startswith("ICI") and key[3:].isdigit()]
        for row in reader:
            counts["source"] += 1
            try:
                day = date.fromisoformat(row["date"])
            except ValueError:
                counts["incomplete_date"] += 1
                continue
            key = day, row["grpvar"], row["coda_number"]
            if key in seen:
                raise ValueError("duplicate date, group, and coda ID")
            seen.add(key)
            if day.year != int(row["year"]):
                counts["year_conflict"] += 1
                if omit_conflict:
                    continue
            ms = [Decimal(row[name] or "0") * 1000 if row[name] != "NA" else Decimal(0)
                  for name in gap_names]
            positive = [value for value in ms if value > 0]
            coarse = (date(1992, 6, 1) <= day <= date(1993, 4, 30)
                      and bool(positive)
                      and all(abs(value - 5 * round(value / 5)) < Decimal(".051")
                              for value in positive))
            counts["coarse"] += coarse
            area, clan = row["loc"], row["clan_name"]
            if area in ("", "#N/A") or clan in ("", "#N/A"):
                counts["missing_label"] += 1
                continue
            if int(row["nclicks"]) < 5 or min(ms[:4]) <= 0:
                counts["short_or_incomplete"] += 1
                continue
            shape = 0
            for left, right in zip(ms[:3], ms[1:4]):
                shape = shape * 3 + (0 if 10 * right < 9 * left else 2 if 10 * right > 11 * left else 1)
            groups[area, clan, day.year].append((day.isoformat(), shape, coarse))
    return groups, dict(counts)


def screen(groups, remove_coarse):
    retained = {key: [(day, shape) for day, shape, coarse in rows
                      if not (remove_coarse and coarse)] for key, rows in groups.items()}
    return {key: rows for key, rows in retained.items() if len(rows) >= 20}


def cost(pool, n):
    size = sum(pool.values())
    denominator = comb(size, n)
    out = []
    for shape in range(27):
        hits = pool[shape]
        out.append(fsum(
            comb(hits, k) * comb(size - hits, n - k) / denominator
            * log2((n + 13.5) / (k + 0.5))
            for k in range(max(0, n - size + hits), min(n, hits) + 1)
        ))
    return out


def fit(donors, targets):
    histograms = {key: Counter(shape for _, shape in rows) for key, rows in donors.items()}
    forecasts = {}
    for key in sorted(targets):
        area, clan, year = key
        same_clan, local = Counter(), Counter()
        for (place, label, earlier_year), counts in histograms.items():
            if earlier_year >= year:
                continue
            if label == clan and place != area:
                same_clan.update(counts)
            if place == area and label != clan:
                local.update(counts)
        size = min(200, same_clan.total(), local.total())
        if size:
            forecasts[key] = (cost(same_clan, size), cost(local, size))
    return forecasts


def score_dates(targets, forecasts, cells):
    days = defaultdict(list)
    for cell in sorted(cells):
        clan, local = forecasts[cell]
        for day, shape in targets[cell]:
            days[day].append((clan[shape], local[shape]))
    daily = {day: [len(rows), *map(fmean, zip(*rows))] for day, rows in sorted(days.items())}
    means = [fmean(values) for values in zip(*(row[1:] for row in daily.values()))] if daily else []
    return {"cells": len(cells), "dates": len(daily), "calls": sum(row[0] for row in daily.values()),
            "means": means, "daily": daily}


def shuffle(targets, forecasts, cells, omit=None):
    blocks = defaultdict(list)
    for cell in sorted(cells):
        block = cell[0], cell[2]
        if block != omit:
            blocks[block].append(cell)
    blocks = {key: block for key, block in blocks.items() if len(block) >= 2}
    dates = Counter(day for block in blocks.values() for cell in block for day, _ in targets[cell])
    result = {"blocks": [[area, year, len(cells)] for (area, year), cells in blocks.items()],
              "cells": sum(map(len, blocks.values())), "dates": len(dates), "calls": dates.total()}
    if not blocks:
        return result
    possibilities = []
    for block in blocks.values():
        entries = {}
        for cell, label in product(block, repeat=2):
            clan, local = forecasts[label]
            entries[cell, label] = fsum(
                (local[shape] - clan[shape]) / dates[day] / len(dates)
                for day, shape in targets[cell]
            )
        possibilities.append([fsum(entries[pair] for pair in zip(block, order))
                              for order in permutations(block)])
    totals = [fsum(values) for values in product(*possibilities)]
    count = sum(value >= totals[0] - 1e-12 for value in totals)
    return dict(result, observed=totals[0], null=fmean(totals), numerator=count, denominator=len(totals),
                tail=count / len(totals))


def attribution(natural, shared):
    if any("tail" not in x for x in (*shared.values(), *natural.values())):
        return {}
    a, b, c, d = (shared[arm]["tail"] for arm in ARMS)
    donor = ((b - a) + (d - c)) / 2
    target = ((c - a) + (d - b)) / 2
    roster = (natural["both"]["tail"] - natural["neither"]["tail"]) - (d - a)
    values = {"donor": donor, "target": target, "roster": roster}
    magnitude = sum(map(abs, values.values()))
    return dict(values, dominant=next((key for key, value in values.items()
                                       if value >= .02 and value > magnitude / 2), "none"))


def analyze(path, omit_conflict=False):
    groups, counts = load(path, omit_conflict)
    full, clean = screen(groups, False), screen(groups, True)
    inputs = dict(zip(ARMS, [(full, full), (clean, full), (full, clean), (clean, clean)]))
    fitted = {arm: (targets, fit(donors, targets)) for arm, (donors, targets) in inputs.items()}
    shared_cells = set.intersection(*(set(forecasts) for _, forecasts in fitted.values()))
    natural, shared, daily = {}, {}, {}
    for arm, (targets, forecasts) in fitted.items():
        daily[arm] = score_dates(targets, forecasts, forecasts)
        natural[arm] = shuffle(targets, forecasts, forecasts)
        shared[arm] = shuffle(targets, forecasts, shared_cells)
    blocks = [tuple(row[:2]) for row in shared["neither"]["blocks"]]
    omissions = {f"{area} {year}": {
        "shared": {arm: shuffle(*fit_pair, shared_cells, (area, year)) for arm, fit_pair in fitted.items()},
        "natural": {arm: shuffle(*fit_pair, fit_pair[1], (area, year)) for arm, fit_pair in fitted.items()},
    } for area, year in blocks}
    for result in omissions.values():
        result["parts"] = attribution(result["natural"], result["shared"])
    return {"screen": counts, "natural": natural, "shared": shared, "daily": daily, "omissions": omissions,
            "parts": attribution(natural, shared), "supported": len(blocks) >= 3}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    print(json.dumps({"main": analyze(args.path), "conflict_removed": analyze(args.path, True)}, indent=2))


if __name__ == "__main__":
    main()
