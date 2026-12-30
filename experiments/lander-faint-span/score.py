from collections import Counter, defaultdict
import argparse
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import random
import subprocess

MERGE = "8b6cb948f132430710600914f8c938efa3b3da90"
TABLE = "experiments/whale-minutes/found.csv"
DIGEST = "d35dc3b7e2d525dd491daf484dfaddc26c6bace47f9aba18c7c728c94c310230"
LEVELS = (14, 16, 20)
CATEGORIES = ("shorter", "longer", "small", "low_only", "high_only", "neither")


def pairs():
    raw = subprocess.check_output(["git", "show", f"{MERGE}:{TABLE}"])
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected calibration bytes")
    trials = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        if (row["kind"], row["version"]) != ("fast", "all"):
            continue
        level = int(row["level"])
        if level not in LEVELS:
            continue
        owner = (row["recorder"], row["recording"])
        if level in trials[owner] or float(row["level_reached"]) != level:
            raise ValueError("Duplicate row or mismatched planted level")
        trials[owner][level] = row
    if len(trials) != 66:
        raise ValueError("Expected 66 intact fast donors")
    for rows in trials.values():
        if set(rows) != set(LEVELS):
            raise ValueError("Missing comparison level")
        for name in ("quiet_recording", "true_clicks"):
            if len({row[name] for row in rows.values()}) != 1 or not rows[20][name]:
                raise ValueError(f"Unmatched {name}")
    return trials


def qualifying_span(row):
    if row["found"] not in ("yes", "no"):
        raise ValueError("Invalid detector result")
    if row["found"] == "no":
        return None
    steady, uneven, fit = int(row["steady"]), float(row["uneven"]), float(row["fit"])
    if steady < 60 or not 0.5 <= uneven < 10 or fit < 70:
        return None
    span = int(row["seconds"])
    if span <= 0:
        raise ValueError("Expected positive qualifying span")
    return span


def classify(low, high):
    if low is None:
        return "neither" if high is None else "high_only"
    if high is None:
        return "low_only"
    if 10 * low <= 9 * high:
        return "shorter"
    if 10 * high <= 9 * low:
        return "longer"
    return "small"


def utc_date(stamp):
    return datetime.strptime(stamp[:8], "%Y%m%d").date()


def date_groups(trials):
    linked = {}
    for (_, stamp), rows in sorted(trials.items()):
        donor = utc_date(stamp)
        quiet = utc_date(rows[20]["quiet_recording"])
        dates = linked.get(donor, {donor}) | linked.get(quiet, {quiet})
        for date in dates:
            linked[date] = dates
    return {key: min(linked[utc_date(key[1])]) for key in trials}


def contrast(counts):
    short, long, stable, *_ = counts
    eligible = short + long + stable
    difference = short - long
    return (100 * difference / eligible if eligible else None, 100 * difference / sum(counts))


def interval(numbers):
    ordered = sorted(numbers)
    if not ordered:
        return None
    bounds = []
    for proportion in (0.025, 0.975):
        point = (len(ordered) - 1) * proportion
        lower = int(point)
        upper = min(lower + 1, len(ordered) - 1)
        bounds.append(ordered[lower] + (point - lower) * (ordered[upper] - ordered[lower]))
    return bounds


def summarize(trials, groups, level):
    outcomes = {
        key: classify(qualifying_span(rows[level]), qualifying_span(rows[20]))
        for key, rows in sorted(trials.items())
    }

    def vector(keys):
        counts = Counter(outcomes[key] for key in keys)
        return tuple(counts[name] for name in CATEGORIES)

    by_group = defaultdict(list)
    for key in outcomes:
        by_group[groups[key]].append(key)
    vectors = [vector(by_group[group]) for group in sorted(by_group)]
    rng = random.Random(2986)
    paired, overall = [], []
    for _ in range(10_000):
        draws = rng.choices(vectors, k=len(vectors))
        match, total = contrast(tuple(map(sum, zip(*draws))))
        if match is not None:
            paired.append(match)
        overall.append(total)

    receivers = sorted({recorder for recorder, _ in trials})
    omissions = [
        contrast(vector(key for key in outcomes if key[0] != recorder))
        for recorder in receivers
    ]
    counts = vector(outcomes)
    match, total = contrast(counts)
    return {
        "counts": dict(zip(CATEGORIES, counts)),
        "eligible": sum(counts[:3]),
        "donors": sum(counts),
        "date_groups": len(vectors),
        "largest_date_group": max(map(sum, vectors)),
        "recorders": len(receivers),
        "paired_net_pp": match,
        "all_net_pp": total,
        "paired_interval": interval(paired),
        "all_interval": interval(overall),
        "undefined_draws": 10_000 - len(paired),
        "omit_recorder_paired_range": range_of(value for value, _ in omissions),
        "omit_recorder_all_range": range_of(value for _, value in omissions),
    }, outcomes


def range_of(values):
    values = list(values)
    return None if any(value is None for value in values) else [min(values), max(values)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--misses", type=Path, help="Write a private list of pairs without contraction")
    args = parser.parse_args()
    trials = pairs()
    groups = date_groups(trials)
    results = {}
    misses = []
    for level in LEVELS[:-1]:
        results[str(level)], outcomes = summarize(trials, groups, level)
        for (recorder, stamp), outcome in outcomes.items():
            if outcome != "shorter":
                misses.append((level, recorder, stamp, outcome))
    primary = results["14"]
    supported = (
        primary["eligible"] >= 20
        and primary["paired_net_pp"] >= 10
        and primary["undefined_draws"] == 0
        and primary["paired_interval"][0] > 0
        and primary["all_interval"][0] > 0
        and primary["omit_recorder_paired_range"] is not None
        and primary["omit_recorder_paired_range"][0] > 0
    )
    results["verdict"] = "supported in calibration" if supported else "unresolved"
    if args.misses:
        with args.misses.open("w", newline="", encoding="utf-8") as stream:
            csv.writer(stream).writerows([("level", "recorder", "donor", "outcome"), *misses])
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
