"""Independently recount support and Hellinger losses for the roster plan."""

import argparse
from collections import Counter
import csv
from datetime import date
from decimal import Decimal
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from math import sqrt
from pathlib import Path
from statistics import mean


DIGEST = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def read(path):
    with path.open("rb") as source:
        digest = hashlib.sha256(source.read()).hexdigest()
    if digest != DIGEST:
        raise ValueError("Incorrect source digest")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        historical = {
            int(row["codaNUM2018"]): row
            for row in csv.DictReader(stream)
            if 1 <= int(row["codaNUM2018"]) <= 4930
        }
    if historical.keys() != set(range(1, 4931)):
        raise ValueError("Missing historical keys")
    signatures = {
        key: (row["Date"], tuple(Decimal(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))))
        for key, row in historical.items()
    }
    multiplicity = Counter(signatures.values())
    records = {}
    for serial, row in historical.items():
        code = row["IDN"]
        if (row["Clan"] == "EC1" and len(code) == 4 and code.isdigit()
                and code not in ("0000", "9999") and "noise" not in row["CodaType"].casefold()):
            day, month, year = map(int, row["Date"].split("/"))
            key = (row["Unit"], code, date(year, month, day))
            payload = (row["CodaType"], int(row["nClicks"]), multiplicity[signatures[serial]] == 1)
            records.setdefault(key, []).append(payload)
    return records


def company(key, records, repeats=True):
    unit, focal, day = key
    return frozenset(
        caller for (group, caller, observed), codas in records.items()
        if group == unit and caller != focal and observed == day
        and (repeats or any(coda[2] for coda in codas))
    )


def reconstruct(records):
    rosters = {key: company(key, records) for key, codas in records.items() if len(codas) >= 3}
    rosters = {key: names for key, names in rosters.items() if names}
    scope, opportunities = set(), 0
    for a, first in rosters.items():
        mates = [(key, names) for key, names in rosters.items()
                 if key[:2] == a[:2] and key != a]
        for b, second in mates:
            if first != second:
                continue
            for c, third in mates:
                lag = Fraction(abs((a[2] - b[2]).days), abs((a[2] - c[2]).days))
                if first != third and Fraction(1, 2) <= lag <= 2:
                    scope.update((a, b, c))
                    opportunities += 1
    parent = {"callers": len({key[:2] for key in scope}), "dates": len({key[2] for key in scope}),
              "codas": sum(len(records[key]) for key in scope), "triples": opportunities}
    if tuple(parent.values()) != (7, 26, 772, 60) or {key[0] for key in scope} != {"F", "J", "U"}:
        raise ValueError(f"Parent counts disagree: {parent}")
    return scope, parent


def make_panel(records, scope, five=False, repeats=True):
    selected = {}
    for key in scope:
        names = company(key, records, repeats=repeats)
        types = [kind for kind, n_clicks, distinct in records[key]
                 if (repeats or distinct) and (not five or n_clicks == 5)]
        if names and len(types) >= 3:
            selected[key] = names, types
    return selected


def design(panel):
    blocks = {}
    for focal in sorted({key[:2] for key in panel}):
        days = {key[2]: payload[0] for key, payload in panel.items() if key[:2] == focal}
        rosters = sorted({tuple(sorted(roster)) for roster in days.values()})
        for first, second in combinations(rosters, 2):
            names = (frozenset(first), frozenset(second))
            years = {day.year for day, roster in days.items() if roster in names}
            for early, late in combinations(sorted(years), 2):
                blocks[(*focal, early, late, first, second)] = tuple(
                    sorted(day for day, roster in days.items() if day.year == year and roster == wanted)
                    for year in (early, late) for wanted in names
                )
    return blocks


def observed_coverage(blocks, size_match, gap):
    blocks = {
        k: cells for k, cells in blocks.items()
        if (not size_match or len(k[4]) == len(k[5])) and k[3] - k[2] >= gap
    }
    histogram = Counter(len([cell for cell in cells if cell]) for cells in blocks.values())
    complete = {k: cells for k, cells in blocks.items() if all(cells)}
    dates = set()
    for cells in complete.values():
        for days in cells:
            dates.update(days)
    unit_histograms = {}
    for unit in sorted({key[0] for key in blocks}):
        counts = Counter(sum(map(bool, cells)) for key, cells in blocks.items() if key[0] == unit)
        unit_histograms[unit] = [counts[i] for i in range(5)]
    counts = {
        "occupancy": [histogram[i] for i in range(5)],
        "occupancy_by_unit": unit_histograms,
        "complete": len(complete), "dates": len(dates),
        "callers": len({k[:2] for k in complete}),
        "units": len({k[0] for k in complete}),
        "year_pairs": len({k[2:4] for k in complete}),
        "roster_pairs": len({k[:2] + k[4:] for k in complete}),
    }
    return counts, complete


def loss(panel, key, cells):
    profiles = []
    for cell in cells:
        counts = Counter()
        for day in cell:
            marks = panel[(*key[:2], day)][1]
            counts.update({kind: Fraction(amount, len(marks) * len(cell))
                           for kind, amount in Counter(marks).items()})
        profiles.append(counts)

    def hellinger(a, b):
        if a == b:
            return 0.0
        overlap = sum(sqrt(a[label] * b[label]) for label in sorted(a.keys() & b.keys()))
        return sqrt(max(0, 1 - overlap))

    a, b, c, d = profiles
    return mean((hellinger(a, c), hellinger(b, d))), mean((hellinger(a, d), hellinger(b, c)))


def aggregate(losses):
    if not losses:
        return {"complete": 0, "same": None, "crossed": None, "margin": None, "votes": [0, 0, 0]}
    profiles = Counter(k[:4] for k in losses)
    focal_years = Counter(k[:2] for k in profiles)
    weights = {key: Fraction(1, len(focal_years) * focal_years[key[:2]] * profiles[key[:4]])
               for key in losses}
    same, crossed = (sum(weights[key] * pair[column] for key, pair in losses.items())
                     for column in (0, 1))
    differences = [b - a for a, b in losses.values()]
    wins = sum(value > 1e-12 for value in differences)
    misses = sum(value < -1e-12 for value in differences)
    return {"complete": len(losses), "same": same, "crossed": crossed, "margin": crossed - same,
            "votes": [wins, len(losses) - wins - misses, misses]}


def tally(panel, enable_scores, omissions=True):
    blocks = design(panel)
    covered, complete = observed_coverage(blocks, True, 2)
    losses = {k: loss(panel, k, cells) for k, cells in complete.items()} if enable_scores else {}
    summary = {
        "panel_days": len(panel),
        "all_sizes_and_gaps": observed_coverage(blocks, False, 1)[0],
        "year_gap_only": observed_coverage(blocks, False, 2)[0],
        "equal_size_only": observed_coverage(blocks, True, 1)[0],
        "primary": covered,
        "loss": aggregate(losses),
        "unit_losses": {unit: aggregate({k: v for k, v in losses.items() if k[0] == unit})
                        for unit in sorted({k[0] for k in losses})},
        "omissions": {},
    }
    if omissions and losses:
        for label, i in (("date", 2), ("caller", 1), ("unit", 0)):
            counts, margins = [], []
            for value in {key[i] for key in panel}:
                kept = {key: data for key, data in panel.items() if key[i] != value}
                deleted = tally(kept, True, omissions=False)["loss"]
                counts.append(deleted["complete"])
                if deleted["margin"] is not None:
                    margins.append(deleted["margin"])
            summary["omissions"][label] = {
                "deletions": len(counts), "empty": len(counts) - len(margins),
                "blocks": [min(counts), max(counts)],
                "margin": [min(margins), max(margins)] if margins else None,
            }
    return summary


def compare_independent(primary):
    support = primary["primary"]
    if support["complete"] == 0:
        return "no_crossed_support"
    if min(support["complete"], support["callers"]) < 3 or support["units"] < 2:
        return "descriptive_only"
    if primary["loss"]["margin"] <= 0:
        return "direction_not_supported"
    for estimate in primary["omissions"].values():
        if estimate["empty"] or estimate["margin"][0] <= 0:
            return "unstable"
    return "exploratory_support"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    records = read(args.input)
    scope, parent = reconstruct(records)
    primary = tally(make_panel(records, scope), True)
    score_alternatives = primary["primary"]["complete"] > 0
    print(json.dumps({
        "parent": parent, "primary": primary,
        "five_click": tally(make_panel(records, scope, five=True), score_alternatives),
        "without_repeats": tally(make_panel(records, scope, repeats=False), score_alternatives),
        "verdict": compare_independent(primary),
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
