"""Independently recount the worksheet audit from sorted rows and rational weights."""
import argparse
from collections import Counter
import csv
from datetime import date
from fractions import Fraction
import hashlib
from itertools import groupby
import json
from pathlib import Path
import random
import re

PHASE = {"BLE3": 56, "SAV3": 52, "BLE4": 57, "SAV4": 53}
CLOCK = re.compile(r"(\d{4})-(\d\d)-(\d\d) (\d{1,2}):(\d\d)")
BASE = date(2018, 11, 5).toordinal()
BINARY = ("0", "1")
STATES = "01?"


def intake(directory):
    """Use plan pins directly. Convert clock strings to integer ordinal hours."""
    plan = Path(__file__).with_name("plan.md").read_text(encoding="utf-8-sig")
    pins = re.findall(r"^\| (ADEON([34])_\d{4}-\d\d_(BLE|SAV)\.csv) \| ([0-9a-f]{64}) \|$", plan, re.M)
    result = {}
    for filename, campaign, site, pin in pins:
        key = site + campaign
        file = directory / filename
        if key in result or hashlib.sha256(file.read_bytes()).hexdigest() != pin:
            raise ValueError(f"Invalid source pin: {filename}")
        with file.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle, strict=True)
            names = reader.fieldnames
            fields = ("Time(UTC)", "ValidatedSpermWhale")
            auto = [name for name in names if name.startswith("AutomatedSpermWhale(")]
            if len(auto) != 1 or any(names.count(name) != 1 for name in fields):
                raise ValueError(f"Invalid fields: {filename}")
            rows = []
            for row in reader:
                if None in row or None in row.values():
                    raise ValueError(f"Malformed row: {filename}:{reader.line_num}")
                parts = CLOCK.fullmatch(row["Time(UTC)"])
                if parts is None:
                    raise ValueError(f"Invalid clock: {filename}:{reader.line_num}")
                year, month, day, hour, minute = map(int, parts.groups())
                if hour >= 24 or minute != PHASE[key]:
                    raise ValueError(f"Invalid hour or phase: {filename}:{reader.line_num}")
                nominal = 24 * date(year, month, day).toordinal() + hour
                validated = row["ValidatedSpermWhale"]
                rows.append((nominal, row[auto[0]], validated if validated in BINARY else "?", reader.line_num))
            rows.sort()
            if any(left[0] == right[0] for left, right in zip(rows, rows[1:])):
                raise ValueError(f"Duplicate hour: {filename}")
            result[key] = rows
    if result.keys() != PHASE.keys():
        raise ValueError("The plan does not provide all four pins")
    return result


def classify(sheets):
    flow = {}
    events = []
    for key, rows in sorted(sheets.items()):
        other = key[:3] + ("4" if key[3] == "3" else "3")
        repeats = {row[0] for row in sheets[other]}
        kept = [row for row in rows if row[0] not in repeats]
        tally = dict(rows=len(rows), overlap=len(rows) - len(kept), gap=int(bool(kept)),
                     unreadable_auto=0, prior_auto_one=0, eligible=0)
        for left, right in zip(kept, kept[1:]):
            prior_time, prior_auto, before, prior_line = left
            time, current_auto, current_mark, line = right
            if time != prior_time + 1:
                tally["gap"] += 1
            elif prior_auto not in BINARY or current_auto not in BINARY:
                tally["unreadable_auto"] += 1
            elif prior_auto != "0":
                tally["prior_auto_one"] += 1
            else:
                day, hour = divmod(time, 24)
                events.append(((key, day, hour // 6), current_auto, before, current_mark, hour, prior_line, line))
                tally["eligible"] += 1
        flow[key] = tally
    return flow, events


def matched_cells(events):
    cells = []
    for key, group in groupby(sorted(events), key=lambda event: event[0]):
        counts = Counter((auto, prior) for _, auto, prior, *_ in group)
        n, m = (sum(counts[flag, state] for state in STATES) for flag in ("1", "0"))
        if n and m:
            equivalent = sum((Fraction(n, m) for _ in range(counts["0", "1"])), Fraction())
            cells.append((key, n, m, counts["1", "1"], equivalent))
    return cells


def summarize(cells):
    n = sum(n for _, n, _, _, _ in cells)
    hit = sum(hit for _, _, _, hit, _ in cells)
    null = sum((null for _, _, _, _, null in cells), Fraction())
    return {
        "starts": n, "controls": sum(row[2] for row in cells), "cells": len(cells),
        "dates": len({key[1] for key, *_ in cells}), "marked_starts": hit,
        "reference_count": str(null),
        "observed_per_100": None if not n else float(100 * Fraction(hit, n)),
        "reference_per_100": None if not n else float(100 * null / n),
        "difference": None if not n else float(100 * (hit - null) / n),
    }


def mark_table(events):
    def count(auto, current, prior):
        return sum((row[1], row[3], row[2]) == (auto, current, prior) for row in events)
    return {auto: {current: {prior: count(auto, current, prior) for prior in STATES}
                   for current in STATES} for auto in BINARY}


def bootstrap(cells, blocks):
    rng = random.Random(115260)
    n_blocks = len(blocks)
    proposals = []
    for _ in range(2000 if blocks else 0):
        selection = Counter(blocks[int(rng.random() * n_blocks)] for _ in blocks)
        total = numerator = 0
        for (_, day, _), n, _, hit, null in cells:
            weight = selection[(day - BASE) // 28]
            total += weight * n
            numerator += weight * (hit - null)
        proposals.append(100 * numerator / total)
    proposals.sort()
    return [float(proposals[49]), float(proposals[1949])] if proposals else None


def build(flow, events):
    primary = matched_cells(events)
    full = summarize(primary)
    day_set = sorted({key[1] for key, *_ in primary})
    block_set = sorted({(day - BASE) // 28 for day in day_set})
    deploy_set = sorted({key[0] for key, *_ in primary})
    by_date = {date.fromordinal(day).isoformat(): summarize(
        [cell for cell in primary if cell[0][1] != day])["difference"] for day in day_set}
    by_block = {str(block): summarize(
        [cell for cell in primary if (cell[0][1] - BASE) // 28 != block])["difference"] for block in block_set}
    by_deploy = {dep: summarize(
        [cell for cell in primary if cell[0][0] != dep])["difference"] for dep in deploy_set}
    interval = bootstrap(primary, block_set)
    support = full["starts"] >= 30 and len(block_set) >= 8 and len(deploy_set) >= 2
    if support and interval[0] > 0 and min(by_block.values()) > 0:
        verdict = "positive worksheet excess"
    elif support and interval[1] <= 0:
        verdict = "excess failed"
    else:
        verdict = "unresolved"
    change, day = max(((abs(full["difference"] - value), key) for key, value in by_date.items()
                      if value is not None), default=(None, None))
    return {
        "flow": flow,
        "marks": {"all": mark_table(events), **{dep: mark_table([row for row in events if row[0][0] == dep])
                                               for dep in flow}},
        "primary": full,
        "matched_by_deployment": {dep: summarize([cell for cell in primary if cell[0][0] == dep])
                                  for dep in flow},
        "unmatched_starts": sum(event[1] == "1" for event in events) - full["starts"],
        "prior_v_binary": summarize(matched_cells([row for row in events if row[2] in BINARY])),
        "current_v_zero": summarize(matched_cells([row for row in events if row[3] == "0"])),
        "blocks": len(block_set),
        "date_deletion": by_date,
        "block_deletion": by_block,
        "deployment_deletion": by_deploy,
        "most_influential_date": [day, change] if day is not None else None,
        "interval": interval,
        "support": support,
        "verdict": verdict,
    }


def compare_ledger(path, events):
    expected = set()
    for (dep, day, _), auto, prior, current, hour, prior_line, line in events:
        timestamp = f"{date.fromordinal(day)} {hour:02}:{PHASE[dep]:02}:00"
        expected.add((dep, timestamp, auto, prior, current, str(prior_line), str(line)))
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file)
        fields = next(reader)
        if fields != ["deployment", "current_utc", "current_auto", "prior_manual",
                      "current_manual", "prior_line", "current_line"]:
            raise ValueError("Unexpected ledger header")
        remaining = expected.copy()
        extra = []
        for row in reader:
            entry = tuple(row)
            if entry in remaining:
                remaining.remove(entry)
            else:
                extra.append(entry)
    if extra or remaining:
        raise ValueError(f"Transition ledger differences: {len(extra)} extra, {len(remaining)} missing")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--verify-ledger", type=Path)
    parser.add_argument("--against", type=Path, help="Optional JSON report to compare field by field")
    args = parser.parse_args()
    flow, events = classify(intake(args.inputs))
    report = build(flow, events)
    if args.verify_ledger:
        compare_ledger(args.verify_ledger, events)
    if args.against:
        actual = json.loads(args.against.read_text(encoding="utf-8-sig"))
        differences = [key for key in sorted(report.keys() | actual.keys())
                       if key not in report or key not in actual or report[key] != actual[key]]
        if differences:
            raise ValueError(f"Different report fields: {', '.join(differences)}")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
