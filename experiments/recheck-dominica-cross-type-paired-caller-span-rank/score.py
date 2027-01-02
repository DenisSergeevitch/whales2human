"""Score retrospective caller-code orderings on pinned Dominica records."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from itertools import combinations, product
from math import lcm
from pathlib import Path
from random import Random
from statistics import median
from typing import NamedTuple

import openpyxl


HASHES = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29",
)
DAYS = set("""
    2005-01-23 2005-02-03 2005-02-07 2005-02-17 2005-03-09 2007-02-15
    2008-03-23 2008-05-03 2008-05-04 2009-01-31 2009-02-09 2009-02-18
    2010-01-23 2010-01-24 2010-02-01 2010-02-02 2010-02-11 2010-02-12
    2010-03-04 2010-03-30 2010-04-13
""".split())
UNKNOWN = {"", "NA", "N/A", "NONE", "UNKNOWN", "NAN", "-"}
QUANTUM = Decimal("0.0000001")


class Call(NamedTuple):
    key: int
    day: str
    unit: str
    recording: str
    code: str
    count: int
    kind: str
    gaps: tuple


class Panel(NamedTuple):
    recording: str
    left: tuple
    right: tuple


def catalogue(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def workbook(path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book["allcodas"].values
        header = next(rows)
        for row in rows:
            yield dict(zip(header, row))
    finally:
        book.close()


def keyed(rows):
    output = {}
    for row in rows:
        raw_key = row["codaNUM2018"]
        if not re.fullmatch(r"[0-9]+", str(raw_key)):
            continue
        key = int(raw_key)
        if 1 <= key <= 4930:
            if key in output:
                raise ValueError(f"Duplicate historical key {key}")
            output[key] = row
    return output


def label(value):
    return "" if value is None else str(value).strip()


def sheet_day(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, (int, float)):
        return (date(1899, 12, 30) + timedelta(days=int(value))).isoformat()
    raise ValueError("Invalid workbook date")


def join(paths):
    for path, digest in zip(paths, HASHES):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input hash mismatch: {path.name}")
    codas, workbook_rows = keyed(catalogue(paths[0])), keyed(workbook(paths[1]))
    counts = Counter(s01_keys=len(codas), s82r_keys=len(workbook_rows))
    exclusions = defaultdict(list)
    joined = []
    for key in sorted(set(codas) | set(workbook_rows)):
        if key not in codas:
            exclusions["missing_s01"].append(key)
            continue
        coda = codas[key]
        try:
            day = datetime.strptime(coda["Date"].replace("-", "/"), "%d/%m/%Y").date().isoformat()
        except ValueError:
            exclusions["invalid_s01_date"].append(key)
            continue
        if day not in DAYS:
            counts["outside_frozen_dates"] += 1
            continue
        counts["in_scope_s01"] += 1
        row = workbook_rows.get(key)
        if row is None:
            exclusions["missing_s82r"].append(key)
            continue
        unit, code, recording = label(coda["Unit"]), label(coda["IDN"]), label(row["REC"])
        count = int(coda["nClicks"])
        if (day, unit, code, count) != (
            sheet_day(row["Date"]), label(row["Unit"]), label(row["IDN"]), row["nClicks"]
        ):
            exclusions["metadata_disagreement"].append(key)
            continue
        if not recording or not 2 <= count <= 10:
            exclusions["missing_recording_or_invalid_count"].append(key)
            continue
        try:
            first = tuple(Decimal(coda[f"ICI{i}"]) for i in range(1, count))
            second = tuple(Decimal(str(row[f"ICI{i}"])) for i in range(1, count))
        except InvalidOperation:
            exclusions["invalid_intervals"].append(key)
            continue
        if any(not v.is_finite() or v <= 0 for v in first + second):
            exclusions["invalid_intervals"].append(key)
            continue
        gaps = tuple(int(round(v / QUANTUM)) for v in first)
        if min(gaps) <= 0:
            exclusions["invalid_intervals"].append(key)
            continue
        if any(abs(x-y) > QUANTUM for x, y in zip(first, second)):
            exclusions["interval_disagreement"].append(key)
            continue
        joined.append(Call(key, day, unit, recording, code, count, label(coda["CodaType"]), gaps))
    repeats = Counter((call.day, call.gaps) for call in joined)
    clean = []
    for call in joined:
        if repeats[call.day, call.gaps] > 1:
            exclusions["exact_repeat"].append(call.key)
        else:
            clean.append(call)
    counts.update({reason: len(keys) for reason, keys in exclusions.items()})
    counts["joined"] = len(joined)
    counts["deduplicated"] = len(clean)
    return clean, dict(counts), exclusions


def named(calls):
    unit_sets = defaultdict(set)
    for call in calls:
        if re.fullmatch(r"[A-Z]", call.unit) and re.fullmatch(r"[0-9]{4}", call.code) and call.code != "0000":
            unit_sets[call.code].add(call.unit)
    included, excluded = [], defaultdict(list)
    for call in calls:
        if not re.fullmatch(r"[A-Z]", call.unit) or call.code not in unit_sets:
            excluded["invalid_unit_or_code"].append(call.key)
        elif len(unit_sets[call.code]) != 1:
            excluded["multi_unit_code"].append(call.key)
        else:
            included.append(call)
    return included, excluded


def known_type(kind):
    return kind.upper() not in UNKNOWN and "NOISE" not in kind.upper()


def panel_data(calls):
    stages = {name: set() for name in ("day", "shared_rec", "two_each", "five_each", "five_type_each")}
    day_codes, rec_codes, typed = defaultdict(set), defaultdict(Counter), defaultdict(lambda: defaultdict(list))
    for c in calls:
        day_codes[c.unit, c.day].add(c.code)
        rec_codes[c.unit, c.day, c.recording][c.code, "all"] += 1
        if c.count == 5:
            rec_codes[c.unit, c.day, c.recording][c.code, "five"] += 1
        if known_type(c.kind):
            typed[c.unit, c.day, c.recording, c.count, c.kind][c.code].append(c)
    for (unit, day), codes in day_codes.items():
        for left, right in combinations(sorted(codes), 2):
            stages["day"].add((unit, left, right, day))
    single_rec = set()
    for (unit, day, rec), counts in rec_codes.items():
        codes = sorted(code for code, mode in counts if mode == "all")
        if len(codes) == 1:
            single_rec.add((unit, day, rec))
        for left, right in combinations(codes, 2):
            panel = unit, left, right, day
            stages["shared_rec"].add(panel)
            if min(counts[left, "all"], counts[right, "all"]) >= 2:
                stages["two_each"].add(panel)
            if min(counts[left, "five"], counts[right, "five"]) >= 2:
                stages["five_each"].add(panel)
    panels = {}
    for (unit, day, rec, count, kind), by_code in typed.items():
        for left, right in combinations(sorted(code for code in by_code if len(by_code[code]) >= 2), 2):
            if count == 5:
                stages["five_type_each"].add((unit, left, right, day))
            key = unit, left, right, day, (count, kind)
            candidate = Panel(rec, tuple(by_code[left]), tuple(by_code[right]))
            if key not in panels or panel_priority(candidate) < panel_priority(panels[key]):
                panels[key] = candidate
    per_day = {
        day: {name: sum(row[-1] == day for row in rows) for name, rows in stages.items()}
        for day in sorted(DAYS)
    }
    summary = {
        "pair_days": {name: len(rows) for name, rows in stages.items()},
        "pair_days_by_date": per_day,
        "single_named_caller_rec_cells": len(single_rec),
        "unknown_type_calls_of_named": sum(not known_type(row.kind) for row in calls),
    }
    metadata = {"stage_cells": {k: sorted(v) for k, v in stages.items()},
                "single_named_caller_rec_cells": sorted(single_rec)}
    return panels, summary, metadata


def panel_priority(panel):
    left, right = len(panel.left), len(panel.right)
    return -min(left, right), -(left + right), panel.recording


def comparisons(panels):
    by_pair = defaultdict(lambda: defaultdict(set))
    for unit, left, right, day, kind in panels:
        by_pair[unit, left, right][day].add(kind)
    sets = {name: [] for name in ("cross", "same_five", "same_all")}
    for pair, by_day in sorted(by_pair.items()):
        for earlier, later in combinations(sorted(by_day), 2):
            for first, second in product(sorted(by_day[earlier]), sorted(by_day[later])):
                opportunity = (*pair, earlier, later, first, second)
                if first == second:
                    sets["same_all"].append(opportunity)
                    if first[0] == 5:
                        sets["same_five"].append(opportunity)
                elif first[0] == second[0] == 5:
                    sets["cross"].append(opportunity)
    return sets


def used_panels(opportunities):
    return {
        (*row[:3], day, form)
        for row in opportunities
        for day, form in ((row[3], row[5]), (row[4], row[6]))
    }


def coverage(panels, opportunities):
    used = used_panels(opportunities)
    return {
        "comparisons": len(opportunities),
        "date_pairs_within_caller_pairs": len({row[:5] for row in opportunities}),
        "dates": len({row[3] for row in used}),
        "pairs": len({row[:3] for row in used}),
        "units": len({row[0] for row in used}),
        "forms": len({row[4] for row in used}),
        "recordings": len({(row[3], panels[row].recording) for row in used}),
        "calls": len({c.key for row in used for c in panels[row].left + panels[row].right}),
        "opportunities_by_date": {day: sum(day in row[3:5] for row in opportunities) for day in sorted(DAYS)},
    }


def covered(counts):
    return counts["dates"] >= 8 and counts["pairs"] >= 3 and counts["units"] >= 2


def rank(panel):
    def twice_median(calls):
        spans = sorted(sum(call.gaps) for call in calls)
        middle = len(spans) // 2
        return spans[middle] + spans[(len(spans) - 1) // 2]

    first, second = twice_median(panel.left), twice_median(panel.right)
    return (first > second) - (first < second)


def weights(votes):
    # Each key is Unit, two codes, earlier and later date, earlier and later form.
    counts = Counter(row[:5] for row in votes)
    day_pairs = Counter(key[:3] for key in counts)
    code_pairs = Counter(key[0] for key in day_pairs)
    return {
        row: Fraction(1, counts[row[:5]] * day_pairs[row[:3]] * code_pairs[row[0]] * len(code_pairs))
        for row in votes
    }


def mean_vote(votes):
    return sum((votes[k] * w for k, w in weights(votes).items()), Fraction()) / 2


def tail(votes):
    dates = sorted({d for row in votes for d in row[3:5]})
    bit = {day: 1 << i for i, day in enumerate(dates)}
    by_dates = defaultdict(Fraction)
    for row, weight in weights(votes).items():
        by_dates[row[3:5]] += (votes[row] - 1) * weight
    scale = lcm(*(v.denominator for v in by_dates.values()))
    edges = [(bit[a], bit[b], int(w * scale)) for (a, b), w in by_dates.items() if w]
    observed = sum(w for _, _, w in edges)
    if len(dates) <= 16:
        draws = 1 << len(dates)
        masks = range(draws)
        add = 0
    else:
        draws = 19999
        rng = Random(261226)
        masks = (rng.getrandbits(len(dates)) for _ in range(draws))
        add = 1
    exceed = sum(
        sum(-w if bool(a & mask) != bool(b & mask) else w for a, b, w in edges) >= observed
        for mask in masks
    )
    return [exceed + add, draws + add]


def assess(panels, opportunities, enabled=True):
    counts = coverage(panels, opportunities)
    if not opportunities or not enabled:
        return {"coverage": counts, "score": None}, {"unscored": opportunities}
    votes = {}
    panel_ranks = {key: rank(panels[key]) for key in used_panels(opportunities)}
    for row in opportunities:
        pair = row[:3]
        earlier, later, first, second = row[3:]
        votes[row] = 1 + panel_ranks[(*pair, earlier, first)] * panel_ranks[(*pair, later, second)]
    omissions = {}
    for i, groups in ((0, {row[0] for row in votes}), (3, {d for row in votes for d in row[3:5]})):
        for group in sorted(groups):
            trial = {row: vote for row, vote in votes.items()
                     if (row[0] != group if i == 0 else group not in row[3:5])}
            omissions[group] = str(mean_vote(trial)) if trial else None
    estimable = [Fraction(value) for value in omissions.values() if value is not None]
    score = mean_vote(votes)
    summary = {
        "coverage": counts, "score": str(score), "wins": sum(v == 2 for v in votes.values()),
        "losses": sum(v == 0 for v in votes.values()), "ties": sum(v == 1 for v in votes.values()),
        "tail": tail(votes),
        "omission_range": [str(min(estimable)), str(max(estimable))] if estimable else None,
        "all_omissions_above_half": all(v is not None and Fraction(v) > Fraction(1, 2) for v in omissions.values()),
    }
    return summary, {"votes": [(*row, v) for row, v in votes.items()], "omissions": omissions}


def run_panels(calls, diagnostics=True):
    callers, exceptions = named(calls)
    panels, panel_counts, metadata = panel_data(callers)
    sets = comparisons(panels)
    enabled = covered(coverage(panels, sets["cross"]))
    reports, details = {}, {}
    for name, opportunities in sets.items():
        if diagnostics or name == "cross":
            reports[name], details[name] = assess(panels, opportunities, name != "cross" or enabled)
    summary = {**panel_counts, "named_calls": len(callers),
               "name_exclusions": {reason: len(keys) for reason, keys in exceptions.items()}}
    dates_per_pair = defaultdict(set)
    for unit, left, right, day, (count, _) in panels:
        if count == 5:
            dates_per_pair[unit, left, right].add(day)
    summary["five_typed_pairs_with_repeated_dates"] = sum(
        len(dates) >= 2 for dates in dates_per_pair.values())
    cross_keys, same_keys = ({row[:5] for row in sets[name]} for name in ("cross", "same_five"))
    both = cross_keys & same_keys
    summary["date_pair_opportunities"] = {"cross": len(cross_keys), "same_five": len(same_keys), "both": len(both)}
    if diagnostics:
        for name in ("cross", "same_five"):
            matched = [row for row in sets[name] if row[:5] in both]
            reports[f"common_{name}"], details[f"common_{name}"] = assess(panels, matched, enabled)
        equal_panels = {key: panel for key, panel in panels.items() if len(panel.left) == len(panel.right)}
        equal = comparisons(equal_panels)["cross"]
        reports["equal_counts"], details["equal_counts"] = assess(
            equal_panels, equal, covered(coverage(equal_panels, equal)))
    recorded = [
        (*key, panel.recording, [c.key for c in panel.left], [c.key for c in panel.right])
        for key, panel in sorted(panels.items())
    ]
    summary.update(reports)
    return summary, {**metadata, "panel_calls": recorded, "name_exclusions": exceptions, "results": details}


def near_repeats(calls):
    groups = defaultdict(list)
    for row in calls:
        groups[row.day, row.count].append(row)
    bad = set()
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.recording != b.recording and all(abs(x-y) <= 10100 for x, y in zip(a.gaps, b.gaps)):
                bad.update((a.key, b.key))
    return bad


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    calls, inventory, exclusions = join((args.catalogue, args.workbook))
    summary, cases = run_panels(calls)
    near = near_repeats(calls)
    sensitivity, sensitivity_cases = run_panels([c for c in calls if c.key not in near], diagnostics=False)
    summary["near_repeat_screen"] = {"removed": len(near), **sensitivity}
    summary["join"] = inventory
    primary = summary["cross"]
    if primary["score"] is None:
        summary["verdict"] = "insufficient_coverage"
    elif (Fraction(primary["score"]) >= Fraction(3, 5)
          and Fraction(*primary["tail"]) <= Fraction(1, 20) and primary["all_omissions_above_half"]):
        summary["verdict"] = "supported_exploratory"
    else:
        summary["verdict"] = "unsupported_on_this_archive"
    print(json.dumps(summary, sort_keys=True))
    if args.cases:
        args.cases.write_text(json.dumps({
            "exclusions": exclusions, "main": cases, "near_repeat_keys": sorted(near),
            "near_repeat_screen": sensitivity_cases,
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
