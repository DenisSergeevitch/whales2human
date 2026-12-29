"""Independently reconstruct donor pair locators and decisive score summaries."""
import argparse
import csv
import gzip
import json
import math
import subprocess
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, groupby
from pathlib import Path
from random import Random
from statistics import mean

BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
PREFIX = "experiments/whale-minutes"
REC = ("BLE2018-384", "BLE2019-705", "SAV2018-509", "SAV2019-679")
BEGIN, END = date(2019, 10, 28), date(2019, 11, 16)


def table(folder, path):
    identity = next(line.split()[0] for line in Path(__file__).with_name("plan.md")
                    .read_text(encoding="utf-8").splitlines() if line.endswith("  " + path))
    source = folder / path
    raw = source.read_bytes() if source.exists() else subprocess.run(
        ["git", "-C", str(folder), "show", BASE + ":" + path], capture_output=True, check=True
    ).stdout
    if sha256(raw).hexdigest() != identity:
        raise ValueError("Input bytes differ: " + path)
    raw = gzip.decompress(raw) if path.endswith(".gz") else raw
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def allowed_dates(folder, roster):
    by_site = defaultdict(list)
    for row in table(folder, "experiments/adeon-trains/dates.csv"):
        by_site[row["site"]].append((date.fromisoformat(row["date"]), row["part"]))
    excluded = set()
    for entries in by_site.values():
        component, contains_hold = [], False
        for day, part in sorted(entries):
            if component and day > component[-1] + timedelta(days=2):
                if contains_hold:
                    excluded.update(component)
                component, contains_hold = [], False
            contains_hold |= part == "held"
            component.append(day)
        if contains_hold:
            excluded.update(component)
    if roster:
        excluded |= set(map(date.fromisoformat, filter(None, roster.read_text(encoding="utf-8").splitlines())))
    return excluded


def as_float(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return math.nan
    return result


def duration_days(stamp, seconds):
    start = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
    finish = start + timedelta(seconds=seconds, microseconds=-1)
    return {date.fromordinal(ordinal) for ordinal in range(start.date().toordinal(),
                                                           finish.date().toordinal() + 1)}


def earliest(tracks, recording_bins, offsets):
    for first in range(recording_bins - max(offsets)):
        visible = {track: [values.get(first + offset) for offset in offsets] for track, values in tracks.items()}
        complete = sorted(track for track, block in visible.items() if all(row is not None for row in block))
        for a, b in combinations(complete, 2):
            gaps = [abs(x[0] - y[0]) for x, y in zip(visible[a], visible[b])]
            if all(15 <= gap <= 345 for gap in gaps):
                return first, (a, b), visible[a], visible[b]
    return None


def take_pairs(folder, roster):
    days = defaultdict(list)
    for row in table(folder, f"{PREFIX}/days.csv"):
        days[row["recorder"], row["day"]].append(row["kind"])
    held = allowed_dates(folder, roster)
    panels = {5: {}, 3: {}}
    for recorder in REC:
        subset = {}
        records = sorted(table(folder, f"{PREFIX}/recordings/{recorder}.csv.gz"), key=lambda row: row["recording"])
        for stamp, row_set in groupby(records, key=lambda row: row["recording"]):
            views = list(row_set)
            if len(views) != 1 or days[recorder, stamp[:8]] != ["sperm"]:
                continue
            seconds, fit = as_float(views[0]["seconds"]), as_float(views[0]["fit"])
            if not (math.isfinite(seconds) and seconds > 0 and math.isfinite(fit) and fit >= 70):
                continue
            span = duration_days(stamp, seconds)
            if not (span & held):
                subset[stamp] = (int(seconds // 60), span)
        per_stamp = defaultdict(lambda: defaultdict(dict))
        possible = defaultdict(list)
        for row in table(folder, f"{PREFIX}/minutes/{recorder}.csv.gz"):
            if row["recording"] in subset:
                possible[row["recording"], int(row["whale"]), int(row["minute"])].append(row)
        for (stamp, track, minute), entries in possible.items():
            if len(entries) != 1:
                continue
            row = entries[0]
            bearing, interval, loud, clicks = (as_float(row[k]) for k in ("bearing", "interval", "loud", "clicks"))
            if math.isfinite(bearing) and 0.35 <= interval <= 2 and math.isfinite(clicks) and clicks >= 20:
                per_stamp[stamp][track][minute] = Decimal(row["bearing"]), math.log(interval), loud
        for stamp, (bins, span) in subset.items():
            for size, offsets in ((5, (0, 1, 3, 4)), (3, (0, 2))):
                selected = earliest(per_stamp[stamp], bins, offsets)
                if selected is not None:
                    panels[size][recorder, stamp] = (span, selected)
    return panels, len(held)


def groups_by_day(panel):
    view_days = defaultdict(set)
    site_days = defaultdict(set)
    ble = set()
    for key, (days, _) in panel.items():
        site = key[0][:3]
        for day in days:
            view_days[day].add(key)
            site_days[site, day].add(key)
            if site == "BLE" and BEGIN <= day <= END:
                ble.add(key)
    available = set(panel)
    assigned = {}
    while available:
        group = min(available)
        frontier = {group}
        while frontier:
            key = frontier.pop()
            if key not in available:
                continue
            available.remove(key)
            assigned[key] = group
            for day in panel[key][0]:
                frontier.update(view_days[day] & available)
                for step in range(-2, 3):
                    frontier.update(site_days[key[0][:3], day + timedelta(days=step)] & available)
            if key in ble:
                frontier.update(ble & available)
    return assigned


def offset_difference(samples, field):
    mid = len(samples[0]) // 2
    early, late = zip(*[(row[:mid], row[mid:]) for row in samples])

    def cost(order):
        differences = []
        for a, b in enumerate(order):
            prior = early[a]
            posterior = late[b]
            if field == 0:
                velocity = math.remainder(prior[-1][0] - prior[0][0], 360) if mid == 2 else 0
                differences.extend(abs(math.remainder(float(row[0] - prior[-1][0]) - dt * velocity, 360))
                                   for dt, row in enumerate(posterior, 2))
            else:
                differences.append(abs((math.fsum(row[field] for row in prior)
                                        - math.fsum(row[field] for row in posterior)) / mid))
        return math.fsum(differences) / len(differences)

    return cost((0, 1)) - cost((1, 0))


def winner(margin):
    if abs(margin) <= 1e-12:
        return None
    return int(margin > 0)


def choices(selected):
    first, tracks, a, b = selected
    samples = a, b
    mid = len(a) // 2
    ici = offset_difference(samples, 1) / math.log(1.10)
    loud = offset_difference(samples, 2) / 3 if all(math.isfinite(row[2]) for row in a + b) else None
    direction = offset_difference(samples, 0) / 3
    natural = {"angle": winner(direction), "ici": winner(direction + ici)}
    if loud is not None:
        natural["loud"] = winner(direction + loud)
    # Identical bearing observations in both worlds give same-side minus crossing
    # residual differences of 3 degrees per mark (two windows) or 2 (one window).
    geometric_margin = 1.0 if mid == 2 else -2 / 3
    planted = {}
    for swap in (0, 1):
        sign = 1 - 2 * swap
        row = {"angle": winner(geometric_margin), "ici": winner(geometric_margin + sign * ici),
               "ici_only": winner(sign * ici), "ici_margin": -ici * math.log(1.10)}
        if loud is not None:
            row["loud"] = winner(geometric_margin + sign * loud)
        planted[str(swap)] = row
    return {"start": first, "tracks": list(tracks), "planted": planted, "natural": natural}


def pair_credit(row, expected, model):
    choice = row[model]
    return 0.5 if choice is None else float(choice == expected)


def check_saved(actual, recorded):
    assert len(actual) == len(recorded), "Case total mismatch"
    for here, there in zip(actual, recorded):
        locator = (here["recorder"], here["recording"])
        for field in ("recorder", "recording", "start", "tracks", "group", "natural"):
            assert here[field] == there[field], (locator, field)
        for case, predictions in here["planted"].items():
            other = there["planted"][case]
            assert predictions.keys() == other.keys(), (locator, case, "features")
            for model, prediction in predictions.items():
                agree = (math.isclose(prediction, other[model], rel_tol=0, abs_tol=1e-12)
                         if model == "ici_margin" else prediction == other[model])
                assert agree, (locator, case, model)


def summarise(cases, modes, natural=False):
    cells = defaultdict(list)
    counts = defaultdict(Counter)
    for case in cases:
        section = {"0": case["natural"]} if natural else case["planted"]
        for world, row in section.items():
            for model in modes:
                if model in row:
                    credit = pair_credit(row, int(world), model)
                    counts[model][credit] += 1
                    cells[model, tuple(case["group"])].append(credit)
    return {model: {"correct": counts[model][1.0], "wrong": counts[model][0.0], "tie": counts[model][0.5],
                    "group_accuracy": mean(mean(value) for (name, _), value in cells.items() if name == model)}
            for model in modes if counts[model]}


def recount(cases):
    measured = defaultdict(list)
    for case in cases:
        net = sum(pair_credit(row, int(world), "ici") - pair_credit(row, int(world), "angle")
                  for world, row in case["planted"].items()) / 2
        measured[tuple(case["group"])].append(net)
    if not measured:
        return {}
    ordered = sorted(measured)
    date_means = [math.fsum(measured[key]) / len(measured[key]) for key in ordered]
    actual = math.fsum(date_means) / len(date_means)
    rng = Random(841227)
    draws = [math.fsum(date_means[int(rng.random() * len(ordered))] for _ in ordered) /
             len(ordered) for _ in range(10000)]
    draws.sort()
    rng = Random(841226)
    independent_weights = []
    for case in cases:
        group = tuple(case["group"])
        paired_credit = [pair_credit(row, int(world), "ici") - pair_credit(row, int(world), "angle")
                         for world, row in case["planted"].items()]
        independent_weights.append(sum(paired_credit) / (2 * len(measured[group]) * len(ordered)))
    random_values = [math.fsum(weight * (1 if rng.random() >= .5 else -1) for weight in independent_weights)
                     for _ in range(999)]
    prominent = min(ordered, key=lambda key: (-len(measured[key]), key))
    return {"gain": actual, "bootstrap_95": [draws[249], draws[9749]],
            "permutation_ge_observed": sum(value >= actual - 1e-12 for value in random_values),
            "without_largest": mean(date_means[i] for i, key in enumerate(ordered) if key != prominent)
            if len(ordered) > 1 else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--roster", type=Path)
    parser.add_argument("--cases", type=Path, help="compare with score.py's private case ledger")
    arguments = parser.parse_args()
    panels, excluded = take_pairs(arguments.inputs, arguments.roster)
    saved = json.loads(arguments.cases.read_text(encoding="utf-8")) if arguments.cases else None
    report = {"held_dates": excluded, "cases_compared": 0}
    for width, panel in panels.items():
        groups = groups_by_day(panel)
        result = []
        for key, (_, selected) in sorted(panel.items()):
            result.append({"recorder": key[0], "recording": key[1], "group": list(groups[key]), **choices(selected)})
        if saved is not None:
            check_saved(result, saved[str(width)])
            report["cases_compared"] += len(result)
        report[str(width)] = {"pairs": len(panel), "groups": len(set(groups.values())),
                              "planted": summarise(result, ("angle", "ici", "ici_only", "loud"))}
        if width == 5:
            report[str(width)].update(recount(result))
        else:
            report[str(width)]["natural"] = summarise(result, ("angle", "ici", "loud"), natural=True)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
