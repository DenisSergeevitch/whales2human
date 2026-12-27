"""Score the frozen shared-recording caller comparison."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
from itertools import combinations
import json
from math import fsum, sqrt
from pathlib import Path
import re
from statistics import mean

from openpyxl import load_workbook


S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S82R = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
UNITS = {"F", "J", "U"}
MISSING_REC = {"", "0", "NA", "N/A", "NAN", "NULL", "NONE", "UNKNOWN"}
EPS = 1e-12
TYPE_ALIASES = {
    "4D": "1+3D", "7D1": "7D", "6i": "61", "7i": "7I", "8i": "8I",
    "9i": "9I", "10i": "10I", "6R": "62", "1+32": "1+31",
}


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected hash: {path}")


def parent_panel(rows):
    cells = Counter(
        (r["Unit"], r["IDN"], r["Date"])
        for r in rows
        if r["Clan"] == "EC1" and "NOISE" not in r["CodaType"].upper()
        and re.fullmatch("[0-9]{4}", r["IDN"]) and r["IDN"] not in {"0000", "9999"}
    )
    years = defaultdict(lambda: defaultdict(set))
    for (unit, caller, day), count in cells.items():
        if count >= 3:
            years[unit, day.year][caller].add(day)
    used = set()
    for (unit, late_year), late in years.items():
        for (early_unit, early_year), early in years.items():
            if early_unit != unit or late_year - early_year < 2 or len(early) < 2:
                continue
            returning = late.keys() & early.keys()
            if returning:
                used.update((unit, who, day) for who in early for day in early[who])
                used.update((unit, who, day) for who in returning for day in late[who])
    return cells, used


def gap_vector(row):
    try:
        count = int(row["nClicks"])
        if not 2 <= count <= 10:
            return None
        gaps = tuple(Decimal(row[f"ICI{n}"]) for n in range(1, count))
    except (InvalidOperation, ValueError):
        return None
    return gaps if all(x.is_finite() and x > 0 for x in gaps) else None


def load_inputs(catalogue, workbook, s01_types=False, crosswalk=False):
    verify(catalogue, S01)
    verify(workbook, S82R)
    with catalogue.open(encoding="utf-8-sig", newline="") as source:
        rows = [r for r in csv.DictReader(source) if 1 <= int(r["codaNUM2018"]) <= 4930]
    for row in rows:
        row["Date"] = datetime.strptime(row["Date"], "%d/%m/%Y").date()
        row["gaps"] = gap_vector(row)
    cells, parent = parent_panel(rows)
    panel = {cell for cell in parent if cell[0] in UNITS}
    repeats = Counter((r["Date"], r["gaps"]) for r in rows if r["gaps"])
    book = load_workbook(workbook, read_only=True, data_only=True)
    linked = defaultdict(list)
    try:
        values = book["allcodas"].values
        header = next(values)
        for values_row in values:
            item = dict(zip(header, values_row))
            key = item["codaNUM2018"]
            if key is not None and 1 <= int(key) <= 4930:
                linked[int(key)].append(item)
    finally:
        book.close()
    keep = defaultdict(list)
    rejects = Counter()
    type_disagreements_kept = 0
    aliases = Counter()
    different = Counter()
    for row in rows:
        cell = row["Unit"], row["IDN"], row["Date"]
        if cell not in panel or row["Clan"] != "EC1" or "NOISE" in row["CodaType"].upper():
            continue
        key = int(row["codaNUM2018"])
        if not row["gaps"] or not row["CodaType"].strip():
            rejects["invalid_s01"] += 1
        elif repeats[row["Date"], row["gaps"]] > 1:
            rejects["same_date_gap_duplicate"] += 1
        elif len(linked[key]) != 1:
            rejects["duplicate_key" if linked[key] else "missing_key"] += 1
        else:
            match = linked[key][0]
            problem = join_problem(row, match, s01_types or crosswalk)
            if not problem:
                s01, s82r = type_labels(row, match)
                if s01 != s82r:
                    label = f"{s01} / {s82r}"
                    if crosswalk and TYPE_ALIASES.get(s01) == s82r:
                        aliases[label] += 1
                    elif crosswalk:
                        different[label] += 1
                        problem = "type_mismatch"
                    elif not s01_types:
                        problem = "type_mismatch"
            if problem:
                rejects[problem] += 1
            else:
                if not type_agrees(row, match):
                    type_disagreements_kept += 1
                keep[cell].append((str(match["REC"]).strip(), row["CodaType"].strip(), int(row["nClicks"])))
    coverage = {
        "parent_dates": len({cell[2] for cell in parent}),
        "parent_cells": len(parent),
        "parent_calls": sum(cells[cell] for cell in parent),
        "panel_dates": len({cell[2] for cell in panel}),
        "panel_cells": len(panel),
        "linked_calls": sum(map(len, keep.values())),
        "exclusions": dict(rejects),
        "type_disagreements_kept": type_disagreements_kept,
        "crosswalk_aliases": dict(aliases),
        "remaining_label_disagreements": dict(different),
    }
    return keep, panel, coverage


def type_labels(row, match):
    tokens = str(match["ELKI2name"] or "").split()
    return row["CodaType"].strip(), tokens[-1] if tokens else "<missing>"


def type_agrees(row, match):
    s01, s82r = type_labels(row, match)
    return s01 == s82r


def join_problem(row, match, s01_types):
    if match["Date"] is None or row["Date"] != match["Date"].date():
        return "date_mismatch"
    if row["Unit"].strip() != str(match["Unit"]).strip():
        return "unit_mismatch"
    if int(row["IDN"]) != match["IDN"]:
        return "caller_mismatch"
    if int(row["nClicks"]) != match["nClicks"]:
        return "count_mismatch"
    if not s01_types and not type_agrees(row, match):
        return "type_mismatch"
    for i, gap in enumerate(row["gaps"], 1):
        try:
            observed = Decimal(str(match[f"ICI{i}"]))
        except InvalidOperation:
            return "invalid_workbook_gap"
        if not observed.is_finite() or observed <= 0:
            return "invalid_workbook_gap"
        if observed.quantize(Decimal(1).scaleb(gap.as_tuple().exponent)) != gap:
            return "gap_mismatch"
    if str(match["REC"] or "").strip().upper() in MISSING_REC:
        return "missing_rec"
    return None


def compare(calls, panel, count=None):
    profiles = defaultdict(lambda: defaultdict(Counter))
    for cell, rows in calls.items():
        for rec, kind, clicks in rows:
            if count is None or clicks == count:
                profiles[cell][rec][kind] += 1
    by_day = defaultdict(lambda: defaultdict(set))
    for unit, caller, day in panel:
        by_day[unit][day].add(caller)
    records = []
    for unit, days in sorted(by_day.items()):
        for early, late in combinations(sorted(days), 2):
            if late.year - early.year < 2:
                continue
            for a, b in combinations(sorted(days[early] & days[late]), 2):
                bundles = [profiles[unit, caller, day] for day in (early, late) for caller in (a, b)]
                common = [bundles[0].keys() & bundles[1].keys(), bundles[2].keys() & bundles[3].keys()]
                shared = [
                    {rec: bundle[rec] for rec in sorted(common[i // 2])}
                    for i, bundle in enumerate(bundles)
                ]
                sizes = lambda frames: [sum(sum(hist.values()) for hist in frame.values()) for frame in frames]
                full_n, shared_n = sizes(bundles), sizes(shared)
                has_full = min(full_n) >= 3
                has_common = min(shared_n) >= 3
                records.append({
                    "unit": unit, "callers": [a, b], "days": [str(early), str(late)],
                    "full": match_score(bundles) if has_full else None,
                    "pooled": match_score(bundles, pooled=True) if has_full else None,
                    "shared": match_score(shared) if has_common else None,
                    "full_calls": full_n, "shared_calls": shared_n,
                    "full_recordings": list(map(len, bundles)),
                    "shared_recordings": list(map(len, shared)),
                    "changed_profiles": changed_profiles(bundles, shared) if has_common else None,
                })
    return records


def changed_profiles(full, shared):
    return [
        any(abs(before[k] - after[k]) > EPS for k in before.keys() | after.keys())
        for before, after in zip(profiles_for(full), profiles_for(shared))
    ]


def profiles_for(bundles, pooled=False):
    profiles = []
    for bundle in bundles:
        p = Counter()
        total = sum(sum(hist.values()) for hist in bundle.values())
        for hist in bundle.values():
            denominator = total if pooled else len(bundle) * sum(hist.values())
            for label, n in hist.items():
                p[label] += n / denominator
        profiles.append(p)
    return profiles


def match_score(bundles, pooled=False):
    def distance(a, b):
        return sqrt(fsum((sqrt(a[k]) - sqrt(b[k])) ** 2 for k in sorted(a.keys() | b.keys())) / 2)

    ea, eb, la, lb = profiles_for(bundles, pooled)
    own = mean((distance(ea, la), distance(eb, lb)))
    swapped = mean((distance(ea, lb), distance(eb, la)))
    return [own, swapped, swapped - own]


def weighted(rows, arm):
    hierarchy = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for row in rows:
        hierarchy[row["unit"]][tuple(row["callers"])][tuple(d[:4] for d in row["days"])].append(row[arm])

    def means(values):
        return [mean(column) for column in zip(*values)]

    by_unit = {
        unit: means(means(means(values) for values in years.values()) for years in pairs.values())
        for unit, pairs in hierarchy.items()
    }
    return (means(by_unit.values()) if by_unit else None), by_unit


def summary(rows, arm):
    rows = [row for row in rows if row[arm] is not None]
    values, by_unit = weighted(rows, arm)
    counts = Counter(
        "win" if row[arm][2] > EPS else "miss" if row[arm][2] < -EPS else "tie"
        for row in rows
    )
    dates = {d for row in rows for d in row["days"]}
    pairs = {(row["unit"], *row["callers"]) for row in rows}
    names = {(u, a) for u, *pair in pairs for a in pair}
    return {
        "cases": len(rows), "dates": len(dates), "pairs": len(pairs), "names": len(names),
        "counts": {k: counts[k] for k in ("win", "tie", "miss")},
        "half_credit": (counts["win"] + counts["tie"] / 2) / len(rows) if rows else None,
        "weighted": values, "by_unit": by_unit,
        "cases_by_unit": dict(Counter(row["unit"] for row in rows)),
        "cases_by_year_pair": dict(Counter("/".join(d[:4] for d in row["days"]) for row in rows)),
        "cases_by_date": dict(sorted(Counter(d for row in rows for d in row["days"]).items())),
    }


def influence(rows):
    rows = [row for row in rows if row["shared"] is not None]
    groups = {
        "date": {d for row in rows for d in row["days"]},
        "caller": {f"{row['unit']}/{a}" for row in rows for a in row["callers"]},
        "unit": {row["unit"] for row in rows},
    }
    report = {}
    for name, ids in groups.items():
        result = {}
        for group in sorted(ids):
            keep = []
            for row in rows:
                row_groups = {"date": row["days"], "unit": [row["unit"]],
                              "caller": [f"{row['unit']}/{a}" for a in row["callers"]]}
                if group not in row_groups[name]:
                    keep.append(row)
            line, _ = weighted(keep, "shared")
            result[group] = line[2] if line else None
        report[name] = result
    return report


def summarize(rows):
    matched = [r for r in rows if r["shared"] is not None]
    return {
        "parent_eligible_cases": len(rows),
        "matched_cases_with_calls_removed": sum(r["full_calls"] != r["shared_calls"] for r in matched),
        "matched_cases_with_profiles_changed": sum(any(r["changed_profiles"]) for r in matched),
        "matched_cases_with_margin_changed": sum(abs(r["full"][2] - r["shared"][2]) > EPS for r in matched),
        "shared": summary(matched, "shared"),
        "matched_full": summary(matched, "full"),
        "matched_pooled": summary(matched, "pooled"),
        "all_full": summary(rows, "full"),
        "omissions": influence(matched),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--cases", type=Path, help="Private JSON output, including misses and abstentions")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--crosswalk", action="store_true", help="Review correction: reconcile specified type names")
    modes.add_argument("--s01-types", action="store_true", help="Exploratory: use S01 types without cross-release agreement")
    args = parser.parse_args()
    calls, panel, coverage = load_inputs(args.catalogue, args.workbook, args.s01_types, args.crosswalk)
    all_lengths = compare(calls, panel)
    five = compare(calls, panel, 5)
    five_keys = {
        (r["unit"], *r["callers"], *r["days"]) for r in five if r["shared"] is not None
    }
    all_lengths_on_five = [
        r for r in all_lengths if (r["unit"], *r["callers"], *r["days"]) in five_keys
    ]
    if args.cases:
        args.cases.write_text(json.dumps({"all": all_lengths, "five": five}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "coverage": coverage, "all_lengths": summarize(all_lengths), "five_click": summarize(five),
        "all_lengths_on_five": summarize(all_lengths_on_five),
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
