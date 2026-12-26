"""Audit the published acoustic guard at common times using exact fractions."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import json
from pathlib import Path
from statistics import median
import subprocess


PIN = "cc40391037d70d749363df322d04c7b249490ee9"
BLOBS = {
    "files": "b2cd695ec4c2268902806f50fbfb821817bd98e8",
    "margins": "4bdc7e184d367c92c1205876591bafa91eba0df8",
    "crossings": "27bcfafcde8e241d9673ac4db04b50917d968b15",
}
TIME_UNIT_HALF = Fraction("0.0000005")
DELAY_UNIT_HALF = Fraction("0.00005")


def read(name):
    spec = f"{PIN}:experiments/motion-memory/{name}.csv"
    blob = subprocess.check_output(["git", "rev-parse", spec], text=True).strip()
    if blob != BLOBS[name]:
        raise ValueError(f"Unexpected version of {name}: {blob}")
    raw = subprocess.check_output(["git", "show", spec])
    return list(csv.DictReader(raw.decode("utf-8").splitlines()))


def key(row):
    return row["pair"], int(row["axis"])


def separate(branches, cutoff, boundary_sensitivity, *, short=False):
    windows = []
    for start, end, before in [(-24, -1, True), (1, cutoff, False)]:
        def eligible(time):
            edges = (start, end) if before else (start, end, 24)
            if boundary_sensitivity and min(abs(time - edge) for edge in edges) <= TIME_UNIT_HALF:
                return False
            if before:
                return start <= time < end
            # The decision may be a click rounded to six decimal places in the export.
            upper = min(24, end + TIME_UNIT_HALF) if short else end
            return start < time <= upper

        windows.append([[(t, d) for t, d in branch if eligible(t)] for branch in branches])
    return windows


def medians(windows):
    gaps = []
    coverage = True
    for left, right in windows:
        gap = median([d for t, d in left]) - median([d for t, d in right]) if left and right else None
        gaps.append(gap)
        coverage &= all(len(branch) >= 4 and branch[-1][0] - branch[0][0] >= 3 for branch in (left, right))
    passed = coverage and all(abs(gap) >= Fraction(3, 2) for gap in gaps) and gaps[0] * gaps[1] > 0
    return gaps, passed


def scan_side(branches, orientation):
    out = {"counts": [len(branch) for branch in branches]}
    if not orientation:
        return dict(out, issue="full guard did not reproduce")
    samples = []
    for branch in branches[::orientation]:
        by_time = dict(branch)
        if any(by_time[t] != d for t, d in branch):
            return dict(out, issue="conflicting duplicate timestamp")
        points = sorted(by_time.items())
        if len(points) < 2:
            return dict(out, issue="fewer than two times on a branch")
        samples.append(tuple(zip(*points)))
    (high_t, high_d), (low_t, low_d) = samples
    start, stop = max(high_t[0], low_t[0]), min(high_t[-1], low_t[-1])
    if start >= stop:
        return dict(out, issue="no positive common duration")
    knots = sorted({start, stop} | {t for t in high_t + low_t if start < t < stop})

    def bracket(time, times):
        return min(bisect_right(times, time), len(times) - 1) - 1

    def interpolate(time, times, delays):
        j = bracket(time, times)
        return delays[j] + (time - times[j]) * (delays[j + 1] - delays[j]) / (times[j + 1] - times[j])

    linear = min((interpolate(t, high_t, high_d) - interpolate(t, low_t, low_d), t) for t in knots)
    ranges = []
    lengths = []
    for start_knot, end_knot in zip(knots, knots[1:]):
        high_i, low_i = bracket(start_knot, high_t), bracket(start_knot, low_t)
        high_range = high_d[high_i:high_i + 2]
        low_range = low_d[low_i:low_i + 2]
        ranges.append((min(high_range) - max(low_range), start_knot, end_knot,
                       max(high_range) - min(low_range)))
        lengths.extend([high_t[high_i + 1] - high_t[high_i], low_t[low_i + 1] - low_t[low_i]])
    lowest = min(ranges)
    opposite = [item[1:3] for item in ranges if item[3] < 0]
    return dict(out, issue=None, duration=stop - start, linear=linear[0], linear_time=linear[1],
                lower=lowest[0], lower_interval=lowest[1:3], max_bracket=max(lengths),
                opposite_intervals=opposite)


def audit(windows, orientation):
    sides = [scan_side(branches, orientation) for branches in windows]
    covered = [side for side in sides if side["issue"] is None]
    allowance = None
    if any(side["linear"] < 0 for side in covered):
        decision = "opposite knot"
    elif len(covered) < 2:
        decision = "uncovered"
    else:
        lower = min(side["lower"] for side in sides)
        if lower > 0:
            decision = "range certified"
            allowance = lower / 2
        else:
            decision = "covered unresolved"
    return dict(label=decision, sides=sides, delay_allowance=allowance,
                survives_printed_delay=allowance is not None and allowance > DELAY_UNIT_HALF)


def load():
    files = {row["file"] for row in read("files")}
    all_rows = read("margins")
    by_key = {key(row): row for row in all_rows}
    if len(by_key) != len(all_rows) or any(r["file"] not in files for r in all_rows):
        raise ValueError("Duplicate margin key or unknown file")
    if any(axis not in (0, 1) for pair, axis in by_key):
        raise ValueError("Unknown delay axis")
    tracks = defaultdict(lambda: [[], []])
    clicks = set()
    for row in read("crossings"):
        if row["phase"] != "track":
            continue
        item = key(row)
        original = by_key[item]
        branch = int(row["branch"])
        locator = (item, branch, int(row["click"]))
        if (original["fitted"] != "1" or branch not in (0, 1) or locator in clicks or
                any(row[f] != original[f] for f in ("file", "array", "epoch")) or
                row["train"] != original[("i", "j")[branch]]):
            raise ValueError(f"Inconsistent click locator {locator}")
        clicks.add(locator)
        tracks[item][branch].append((Fraction(row["offset_s"]) - Fraction(original["mid_s"]),
                                      Fraction(row[f"d{1 - item[1]}_ms"])))
    return files, by_key, tracks


def take(row, tracks, sensitivity):
    full = separate(tracks, 24, sensitivity)
    short = separate(tracks, min(24, Fraction(row["decision_s"])), sensitivity, short=True)
    full_gaps, original_guard = medians(full)
    short_gaps, short_guard = medians(short)
    orientation = (1 if full_gaps[0] > 0 else -1) if original_guard else 0
    return dict(original_guard=original_guard, short_guard=short_guard, full_gaps=full_gaps,
                short_gaps=short_gaps, full=audit(full, orientation), short=audit(short, orientation))


def summarize(details):
    return dict(
        counts=Counter(item["short"]["label"] for item in details),
        full_counts=Counter(item["full"]["label"] for item in details),
        original_guard=sum(item["original_guard"] for item in details),
        short_guard=sum(item["short_guard"] for item in details),
        short_disagreements=sum(item["short_wrong"] for item in details),
        learned_disagreements=sum(item["learned_wrong"] for item in details),
        fitted=len(details),
    )


def run():
    files, by_key, tracks = load()
    details = []
    for item, row in sorted(by_key.items()):
        if row["fitted"] != "1":
            continue
        branches = [sorted(branch) for branch in tracks[item]]
        result = take(row, branches, False)
        sensitivity = take(row, branches, True)
        details.append(dict(result, pair=item[0], axis=item[1], date=row["date"], array=row["array"],
                            epoch=int(row["epoch"]), branches=[row["i"], row["j"]],
                            short_wrong=Fraction(row["short"]) < 0,
                            learned_wrong=Fraction(row["acoustic"]) < 0,
                            changed_at_printed_boundary=any(result[window]["label"] != sensitivity[window]["label"]
                                                           for window in ("short", "full")),
                            sensitivity_labels=[sensitivity[w]["label"] for w in ("short", "full")],
                            sensitivity_short_guard=sensitivity["short_guard"],
                            observed=row["observed"] == "1", updated=row["updated"] == "1"))
    dates = sorted({row["date"] for row in by_key.values()})
    subsets = {
        "all_fitted": details,
        "range_certified": [r for r in details if r["short"]["label"] == "range certified"],
        "observed": [r for r in details if r["observed"]],
        "updated": [r for r in details if r["updated"]],
        "without_dec_7": [r for r in details if r["date"] != "2023-12-07"],
    }
    return dict(inventory=dict(files=len(files), rows=len(by_key), pairs=len({k[0] for k in by_key}),
                               updated=sum(r["updated"] == "1" for r in by_key.values()),
                               dates=Counter(r["date"] for r in by_key.values())),
                summaries={label: summarize(groups) for label, groups in subsets.items()},
                by_date={date: summarize([r for r in details if r["date"] == date]) for date in dates},
                omit_date={date: summarize([r for r in details if r["date"] != date]) for date in dates},
                rows=details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, help="Optional JSON destination")
    output = parser.parse_args().output
    report = json.dumps(run(), default=str, indent=2) + "\n"
    if output is None:
        print(report, end="")
    else:
        output.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
