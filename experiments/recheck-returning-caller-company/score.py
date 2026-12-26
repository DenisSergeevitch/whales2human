"""Score the crossed-roster plan from the pinned S01 catalogue."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
import hashlib
from itertools import combinations, permutations
import json
from math import sqrt
from pathlib import Path
from statistics import mean


SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
PARENT_COUNTS = {"callers": 7, "dates": 26, "codas": 772, "triples": 60}


def call_tables(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Incorrect S01 release")
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = [row for row in csv.DictReader(file) if 1 <= int(row["codaNUM2018"]) <= 4930]

    def repeat_key(row):
        gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"])))
        return row["Date"], gaps

    repeats = Counter(map(repeat_key, rows))
    full, distinct = defaultdict(list), defaultdict(list)
    for row in rows:
        whale = row["IDN"]
        if row["Clan"] != "EC1" or "NOISE" in row["CodaType"].upper():
            continue
        if not (len(whale) == 4 and whale.isdigit() and whale not in {"0000", "9999"}):
            continue
        day = datetime.strptime(row["Date"], "%d/%m/%Y").date()
        key = row["Unit"], whale, day
        coda = row["CodaType"], int(row["nClicks"])
        full[key].append(coda)
        if repeats[repeat_key(row)] == 1:
            distinct[key].append(coda)
    return full, distinct


def candidate_days(calls):
    contributors = defaultdict(set)
    for unit, whale, day in calls:
        contributors[unit, day].add(whale)
    return {
        (unit, whale, day): tuple(sorted(contributors[unit, day] - {whale}))
        for (unit, whale, day), codas in calls.items()
        if len(codas) >= 3 and len(contributors[unit, day]) >= 2
    }


def parent_scope(full, rosters):
    by_whale = defaultdict(list)
    for unit, whale, day in rosters:
        by_whale[unit, whale].append(day)
    scope, triples = set(), 0
    for whale, days in by_whale.items():
        for a, b, c in permutations(days, 3):
            ka, kb, kc = ((*whale, day) for day in (a, b, c))
            if rosters[ka] == rosters[kb] != rosters[kc]:
                near, far = abs((a - b).days), abs((a - c).days)
                if far <= 2 * near and near <= 2 * far:
                    scope.update((ka, kb, kc))
                    triples += 1
    counts = {
        "callers": len({key[:2] for key in scope}),
        "dates": len({key[2] for key in scope}),
        "codas": sum(len(full[key]) for key in scope),
        "triples": triples,
    }
    if counts != PARENT_COUNTS or {unit for unit, _, _ in scope} != {"F", "J", "U"}:
        raise ValueError(f"Unexpected parent panel: {counts}")
    return scope, counts


def panels(scope, calls, rosters, five=False):
    panel = {}
    for key in sorted(scope & rosters.keys()):
        kinds = [kind for kind, length in calls[key] if not five or length == 5]
        if len(kinds) >= 3:
            panel[key] = (rosters[key], kinds)
    return panel


def opportunities(panel):
    dates = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for (unit, whale, day), (roster, _) in sorted(panel.items()):
        dates[unit, whale][roster][day.year].append(day)
    for whale, by_roster in dates.items():
        for a, b in combinations(sorted(by_roster), 2):
            first, second = by_roster[a], by_roster[b]
            for early, late in combinations(sorted(first.keys() | second.keys()), 2):
                cells = tuple(tuple(source.get(year, ())) for year in (early, late)
                              for source in (first, second))
                yield (*whale, early, late, a, b), cells


def coverage(opps):
    histogram = [0] * 5
    units = defaultdict(lambda: [0] * 5)
    all_dates, callers, year_pairs, roster_pairs = set(), set(), set(), set()
    for (unit, whale, early, late, a, b), cells in opps:
        size = sum(bool(cell) for cell in cells)
        histogram[size] += 1
        units[unit][size] += 1
        if size == 4:
            all_dates.update(day for cell in cells for day in cell)
            callers.add((unit, whale))
            year_pairs.add((early, late))
            roster_pairs.add((unit, whale, a, b))
    return {
        "occupancy": histogram,
        "occupancy_by_unit": dict(sorted(units.items())),
        "complete": histogram[4],
        "dates": len(all_dates),
        "callers": len(callers),
        "units": len({unit for unit, _ in callers}),
        "year_pairs": len(year_pairs),
        "roster_pairs": len(roster_pairs),
    }


def profile(panel, caller, days):
    result = Counter()
    for day in days:
        kinds = panel[(*caller, day)][1]
        for kind, count in Counter(kinds).items():
            result[kind] += count / len(kinds) / len(days)
    return result


def distance(left, right):
    return sqrt(sum((sqrt(left[k]) - sqrt(right[k])) ** 2 for k in sorted(left | right)) / 2)


def score(panel, complete):
    comparisons = {}
    for key, cells in complete:
        a, b, c, d = [profile(panel, key[:2], days) for days in cells]
        same = mean((distance(a, c), distance(b, d)))
        crossed = mean((distance(a, d), distance(b, c)))
        comparisons[key] = (same, crossed)
    return comparisons


def summarize(comparisons):
    years = defaultdict(list)
    for key, losses in comparisons.items():
        years[key[:4]].append(losses)
    callers = defaultdict(list)
    for key, losses in years.items():
        callers[key[:2]].append(tuple(map(mean, zip(*losses))))
    if not callers:
        return {"complete": 0, "same": None, "crossed": None, "margin": None, "votes": [0, 0, 0]}
    individual = [tuple(map(mean, zip(*losses))) for losses in callers.values()]
    same, crossed = tuple(map(mean, zip(*individual)))
    margin = [crossed_loss - same_loss for same_loss, crossed_loss in comparisons.values()]
    wins = sum(value > 1e-12 for value in margin)
    misses = sum(value < -1e-12 for value in margin)
    return {
        "complete": len(comparisons), "same": same, "crossed": crossed, "margin": crossed - same,
        "votes": [wins, len(margin) - wins - misses, misses],
    }


def lag_ranges(cells):
    return [
        [min(lags), max(lags)]
        for early, late in ((0, 2), (1, 3), (0, 3), (1, 2))
        if (lags := [(b - a).days for a in cells[early] for b in cells[late]])
    ]


def analyze(panel, enable_scores=True, omit=True):
    all_opps = list(opportunities(panel))
    same_size = [(key, cells) for key, cells in all_opps if len(key[4]) == len(key[5])]
    primary = [(key, cells) for key, cells in same_size if key[3] - key[2] >= 2]
    complete = [(key, cells) for key, cells in primary if all(cells)]
    comparisons = score(panel, complete) if enable_scores else {}
    summary = {
        "panel_days": len(panel),
        "all_sizes_and_gaps": coverage(all_opps),
        "year_gap_only": coverage([(key, cells) for key, cells in all_opps if key[3] - key[2] >= 2]),
        "equal_size_only": coverage(same_size),
        "primary": coverage(primary),
        "loss": summarize(comparisons),
        "unit_losses": {
            unit: summarize({key: loss for key, loss in comparisons.items() if key[0] == unit})
            for unit in sorted({key[0] for key in comparisons})
        },
        "omissions": {},
    }
    if complete and enable_scores and omit:
        axes = {"date": 2, "caller": 1, "unit": 0}
        for label, i in axes.items():
            deleted = []
            for value in sorted({key[i] for key in panel}):
                filtered = {key: data for key, data in panel.items() if key[i] != value}
                deleted.append(analyze(filtered, omit=False)[0]["loss"])
            margins = [item["margin"] for item in deleted if item["margin"] is not None]
            counts = [item["complete"] for item in deleted]
            summary["omissions"][label] = {
                "deletions": len(deleted), "empty": len(deleted) - len(margins),
                "blocks": [min(counts), max(counts)],
                "margin": [min(margins), max(margins)] if margins else None,
            }
    detail = []
    for key, cells in all_opps:
        counts = [[len(panel[(*key[:2], day)][1]) for day in cell] for cell in cells]
        detail.append({
            "block": key, "dates": [list(cell) for cell in cells], "codas_per_date": counts,
            "eligible": len(key[4]) == len(key[5]) and key[3] - key[2] >= 2 and all(cells),
            "same_and_crossed": comparisons.get(key), "lag_days": lag_ranges(cells),
        })
    return summary, detail


def verdict(summary):
    coverage = summary["primary"]
    if not coverage["complete"]:
        return "no_crossed_support"
    if coverage["complete"] < 3 or coverage["callers"] < 3 or coverage["units"] < 2:
        return "descriptive_only"
    if summary["loss"]["margin"] <= 0:
        return "direction_not_supported"
    if all(not item["empty"] and item["margin"][0] > 0 for item in summary["omissions"].values()):
        return "exploratory_support"
    return "unstable"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path, help="Write a private case audit")
    args = parser.parse_args()
    full, distinct = call_tables(args.input)
    rosters = candidate_days(full)
    scope, counts = parent_scope(full, rosters)
    primary, detail = analyze(panels(scope, full, rosters))
    repeat, repeat_detail = analyze(
        panels(scope, distinct, candidate_days(distinct)), enable_scores=bool(primary["primary"]["complete"])
    )
    five, five_detail = analyze(
        panels(scope, full, rosters, five=True), enable_scores=bool(primary["primary"]["complete"])
    )
    print(json.dumps({
        "parent": counts, "primary": primary, "five_click": five, "without_repeats": repeat,
        "verdict": verdict(primary),
    }, indent=2, allow_nan=False))
    if args.cases:
        args.cases.write_text(json.dumps(
            {"primary": detail, "five_click": five_detail, "without_repeats": repeat_detail},
            indent=2, default=str,
        ) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
