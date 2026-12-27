"""Audit transitions indexed by exact within-file UTC timestamps."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import re

PINS = {
    "BLE3": ("ADEON3_2018-11_BLE.csv", 56, "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047"),
    "SAV3": ("ADEON3_2018-11_SAV.csv", 52, "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960"),
    "BLE4": ("ADEON4_2019-10_BLE.csv", 57, "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b"),
    "SAV4": ("ADEON4_2019-10_SAV.csv", 53, "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b"),
}
FLAGS = ("0", "1")
HOUR = timedelta(hours=1)
ANCHOR = datetime(2018, 11, 5).date()


def read_sheet(path, minute, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        header = next(reader)
        auto = [name for name in header if name.startswith("AutomatedSpermWhale(")]
        if len(auto) != 1 or any(header.count(name) != 1 for name in ("Time(UTC)", "ValidatedSpermWhale")):
            raise ValueError(f"Unexpected header: {path.name}")
        time_col, auto_col, manual_col = map(header.index, ("Time(UTC)", auto[0], "ValidatedSpermWhale"))
        rows = {}
        for row in reader:
            if len(row) != len(header) or not re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{1,2}:\d{2}", row[time_col]):
                raise ValueError(f"Malformed row: {path.name}:{reader.line_num}")
            time = datetime.strptime(row[time_col], "%Y-%m-%d %H:%M")
            if time.minute != minute or time in rows:
                raise ValueError(f"Unexpected phase or duplicate: {path.name}:{reader.line_num}")
            manual = row[manual_col] if row[manual_col] in FLAGS else "?"
            rows[time] = (row[auto_col], manual, reader.line_num)
    return rows


def transitions(sheets):
    station_hours = Counter(
        (deployment[:3], time.replace(minute=0))
        for deployment, rows in sheets.items() for time in rows
    )
    totals = {}
    eligible = []
    for deployment, rows in sheets.items():
        kept = {time: row for time, row in rows.items()
                if station_hours[deployment[:3], time.replace(minute=0)] == 1}
        flow = Counter(dict(rows=len(rows), overlap=len(rows) - len(kept)))
        for time, (auto, manual, line) in sorted(kept.items()):
            previous = kept.get(time - HOUR)
            if previous is None:
                flow["gap"] += 1
                continue
            prior_auto, prior_mark, prior_line = previous
            if auto not in FLAGS or prior_auto not in FLAGS:
                flow["unreadable_auto"] += 1
            elif prior_auto == "1":
                flow["prior_auto_one"] += 1
            else:
                flow["eligible"] += 1
                eligible.append((deployment, time, auto, prior_mark, manual, prior_line, line))
        totals[deployment] = {key: flow[key] for key in (
            "rows", "overlap", "gap", "unreadable_auto", "prior_auto_one", "eligible")}
        if flow["rows"] != sum(value for key, value in totals[deployment].items() if key != "rows"):
            raise ValueError(f"Exclusion flow mismatch: {deployment}")
    return totals, eligible


def counts(rows):
    table = Counter((auto, current, prior) for _, _, auto, prior, current, _, _ in rows)
    return {auto: {current: {prior: table[auto, current, prior] for prior in "01?"}
                   for current in "01?"} for auto in FLAGS}


def matched(rows):
    cells = defaultdict(Counter)
    for deployment, time, auto, prior, _, _, _ in rows:
        cells[deployment, time.date(), time.hour // 6][auto, prior == "1"] += 1
    mixed = []
    for key, cell in sorted(cells.items()):
        starts = cell["1", True] + cell["1", False]
        controls = cell["0", True] + cell["0", False]
        if starts and controls:
            mixed.append((key, starts, controls, cell["1", True], Fraction(starts * cell["0", True], controls)))
    return mixed


def values(cells):
    n = sum(cell[1] for cell in cells)
    n_control = sum(cell[2] for cell in cells)
    u = sum(cell[3] for cell in cells)
    expected = sum((cell[4] for cell in cells), Fraction())
    return {
        "starts": n, "controls": n_control, "cells": len(cells),
        "dates": len({cell[0][1] for cell in cells}), "marked_starts": u,
        "reference_count": str(expected),
        "observed_per_100": float(Fraction(100 * u, n)) if n else None,
        "reference_per_100": float(100 * expected / n) if n else None,
        "difference": float(100 * (u - expected) / n) if n else None,
    }


def influence(cells, key):
    groups = defaultdict(list)
    for cell in cells:
        groups[key(cell)].append(cell)
    influence = {}
    for name in sorted(groups):
        omitted = [cell for cell in cells if key(cell) != name]
        influence[str(name)] = values(omitted)["difference"]
    return groups, influence


def audit(totals, rows):
    primary = matched(rows)
    score = values(primary)
    by_deployment, deployment_deletions = influence(primary, lambda cell: cell[0][0])
    _, day_deletions = influence(primary, lambda cell: cell[0][1])
    by_block, block_deletions = influence(primary, lambda cell: (cell[0][1] - ANCHOR).days // 28)
    block_totals = [(sum(cell[1] for cell in pack), sum(cell[3] - cell[4] for cell in pack))
                    for _, pack in sorted(by_block.items())]
    rng = random.Random(115260)
    draws = []
    for _ in range(2000 if block_totals else 0):
        draw = rng.choices(block_totals, k=len(block_totals))
        draws.append(100 * sum(diff for _, diff in draw) / sum(n for n, _ in draw))
    draws.sort()
    interval = [float(draws[49]), float(draws[1949])] if draws else None
    support = score["starts"] >= 30 and len(by_block) >= 8 and len(by_deployment) >= 2
    verdict = "unresolved"
    if support and interval[0] > 0 and all(delta > 0 for delta in block_deletions.values()):
        verdict = "positive worksheet excess"
    elif support and interval[1] <= 0:
        verdict = "excess failed"
    influence_day = None
    day_changes = [(abs(delta - score["difference"]), day) for day, delta in day_deletions.items()
                   if delta is not None]
    if day_changes:
        change, day = max(day_changes)
        influence_day = [day, change]
    return {
        "flow": totals,
        "marks": {"all": counts(rows), **{dep: counts([r for r in rows if r[0] == dep]) for dep in totals}},
        "primary": score,
        "matched_by_deployment": {dep: values(by_deployment.get(dep, [])) for dep in totals},
        "unmatched_starts": sum(row[2] == "1" for row in rows) - score["starts"],
        "prior_v_binary": values(matched([row for row in rows if row[3] in FLAGS])),
        "current_v_zero": values(matched([row for row in rows if row[4] == "0"])),
        "blocks": len(by_block),
        "date_deletion": day_deletions,
        "block_deletion": block_deletions,
        "deployment_deletion": deployment_deletions,
        "most_influential_date": influence_day,
        "interval": interval,
        "support": support,
        "verdict": verdict,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--ledger", type=Path, help="Optional private transition-locator CSV")
    args = parser.parse_args()
    sheets = {dep: read_sheet(args.inputs / filename, minute, digest)
              for dep, (filename, minute, digest) in PINS.items()}
    totals, rows = transitions(sheets)
    report = audit(totals, rows)
    if args.ledger:
        with args.ledger.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("deployment", "current_utc", "current_auto", "prior_manual",
                             "current_manual", "prior_line", "current_line"))
            writer.writerows(rows)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
