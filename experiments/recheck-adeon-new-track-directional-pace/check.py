"""Independently enumerate landmarks and replay the paired errors."""

import argparse
from collections import defaultdict
import csv
from datetime import date, datetime
import gzip
import hashlib
import itertools
import json
from math import ceil, floor, isclose, log
from pathlib import Path
import re
from statistics import fmean

HERE = Path(__file__).resolve().parent


def table(root, group, recorder):
    with gzip.open(root / f"experiments/whale-minutes/{group}/{recorder}.csv.gz",
                   "rt", newline="", encoding="utf-8") as stream:
        records = defaultdict(list)
        for row in csv.DictReader(stream):
            records[row["recording"]].append(row)
    return records


def angle(a, b):
    gap = abs(round(a * 10) - round(b * 10)) % 3600
    return min(gap, 3600 - gap) / 10


def moment(text):
    return datetime.strptime(text, "%Y%m%dT%H%M%SZ")


def prepare(root):
    manifest = (HERE / "inputs.sha256").read_text().splitlines()
    inputs = dict(line.split("  ", 1)[::-1] for line in manifest)
    for filename, digest in inputs.items():
        with (root / filename).open("rb") as source:
            actual = hashlib.file_digest(source, "sha256").hexdigest()
        if actual != digest:
            raise ValueError(f"Hash mismatch for {filename}")
    names = sorted(Path(p).name.removesuffix(".csv.gz") for p in inputs if "/recordings/" in p)
    used = defaultdict(set)
    with gzip.open(root / "experiments/start-stop/inputs-recordings.txt.gz", "rt") as stream:
        for line in stream:
            recorder, name = line.split()
            if recorder in names:
                used[recorder].add(re.search(r"[0-9]{8}T[0-9]{6}Z", name)[0])
    with (root / "experiments/whale-minutes/days.csv").open(newline="", encoding="utf-8") as source:
        other = {(row["recorder"], row["day"]) for row in csv.DictReader(source) if row["kind"] == "other"}
    return names, used, other


def rows_at_landmarks(tracks, minute, seconds, sustained):
    bearings = {k: float(r["bearing"]) for k, r in minute.items() if r["bearing"] and int(r["clicks"])}
    eligible = {k: r for k, r in minute.items() if k in bearings and int(r["clicks"]) >= 20
                and r["interval"] and .35 <= float(r["interval"]) <= 2.00}

    def clear(k):
        return k in eligible and float(eligible[k]["loud"] or "-inf") >= 15

    for issue_bin in range(3, (seconds // 60) - 1):
        if sustained and issue_bin > 7:
            return
        for a, b in itertools.permutations(sorted(tracks), 2):
            start_a = float(tracks[a]["first"])
            if sustained:
                prev = issue_bin - 2
                if any((a, j) not in eligible for j in range(issue_bin - 3, issue_bin + 1)):
                    continue
            else:
                if start_a - 30 < 60 or ceil(start_a / 60) != issue_bin:
                    continue
                prev = floor((start_a - 30) / 60) - 1
            if prev < 1 or float(tracks[b]["first"]) - 30 > 60 * (prev - 1):
                continue
            if not all(clear(k) for k in ((a, issue_bin), (b, issue_bin), (b, prev), (b, prev - 1))):
                continue
            b_chain = [(b, j) for j in range(prev - 1, issue_bin + 1)]
            if any(key not in eligible for key in b_chain):
                continue
            track_bearings = [bearings[key] for key in b_chain]
            if max(angle(u, v) for u, v in itertools.pairwise(track_bearings)) > 15:
                continue
            alpha, beta = bearings[a, issue_bin], bearings[b, issue_bin]
            if angle(alpha, beta) < 30:
                continue
            others = tracks.keys() - {a, b}
            if any(min(angle(alpha, bearings[k]), angle(beta, bearings[k])) < 30
                   for k in ((q, issue_bin) for q in others) if k in bearings):
                continue
            if not sustained and any(angle(alpha, bearings[k]) <= 15
                                     for k in ((q, issue_bin - 1) for q in others) if k in bearings):
                continue
            y_key = b, issue_bin + 1
            status, observed = "measured", None
            if y_key not in eligible:
                status = "target_pace_missing"
            elif float(tracks[b]["last"]) + 30 < 60 * (issue_bin + 2):
                status = "target_support_short"
            elif angle(beta, bearings[y_key]) > 15:
                status = "target_bearing_change"
            else:
                observed = log(float(eligible[y_key]["interval"]))
            return (a, b, issue_bin, prev, observed, status,
                    *(log(float(eligible[k]["interval"])) for k in
                      ((a, issue_bin), (b, issue_bin), (b, prev), (b, prev - 1))),
                    float(eligible[a, issue_bin]["loud"]))
    return None


def rebuild(root):
    names, used, other = prepare(root)
    groups = defaultdict(set)
    panels = [[], []]
    for name in names:
        records = table(root, "recordings", name)
        tracks = table(root, "whales", name)
        minutes = table(root, "minutes", name)
        for stamp in sorted(records.keys() & used[name]):
            groups[name[:3]].add(stamp[:8])
            record, = records[stamp]
            if not record["fit"] or float(record["fit"]) < 70 or (name, stamp[:8]) in other:
                continue
            whale = {int(r["whale"]): r for r in tracks.get(stamp, ())}
            if len(whale) < 2:
                continue
            minute = {(int(r["whale"]), int(r["minute"])): r for r in minutes[stamp]}
            for family, result in enumerate(panels):
                candidate = rows_at_landmarks(whale, minute, int(record["seconds"]), bool(family))
                if candidate is None:
                    continue
                keys = ("source", "recipient", "a", "p", "y", "status",
                        "cue", "x", "pre", "pre_prev", "level")
                result.append(dict(zip(keys, candidate), stamp=stamp, recorder=name,
                                   seconds=int(record["seconds"])))
    sessions = {}
    for site, dates in groups.items():
        previous = date.min
        for day in sorted(dates):
            current = datetime.strptime(day, "%Y%m%d").date()
            if (current - previous).days > 2:
                first = current.isoformat()
            sessions[site, day] = first
            previous = current
    return panels, sessions


def replay(rows, sessions):
    daily = defaultdict(list)
    for row in rows:
        daily[row["recorder"], row["stamp"][:8]].append(row)
    error_groups = defaultdict(list)
    all_groups = defaultdict(list)
    for (name, day), cases in daily.items():
        encounter = (name[:3], sessions[name[:3], day])
        for row in cases:
            row["group"] = encounter[1]
            begin = moment(row["stamp"])
            x, cue = row["x"], row["cue"]
            eligible = []
            for other in cases:
                age = (begin - moment(other["stamp"])).total_seconds()
                if not other["seconds"] <= age <= other["seconds"] + 10800:
                    continue
                if abs(row["a"] - other["a"]) > 1:
                    continue
                dlevel = abs(row["level"] - other["level"])
                dgap = abs(abs(other["cue"] - x) - abs(cue - x))
                if dlevel <= 6 and dgap <= .10:
                    eligible.append((dgap, dlevel, age, other["stamp"], other["cue"]))
            if eligible:
                *_, row["donor"], row["false"] = min(eligible)
            if row["y"] is None:
                continue
            pre_delta = row["pre"] - row["pre_prev"]
            trend = sorted((-log(1.10), pre_delta, log(1.10)))[1]
            actual = row["y"] - x - trend
            true_gap = sorted((-log(1.25), cue - x, log(1.25)))[1]
            true = abs(actual - true_gap / 4)
            all_groups[encounter].append((abs(actual), true))
            if eligible:
                decoy = row["false"]
                false_gap = sorted((-log(1.25), decoy - x, log(1.25)))[1]
                false = abs(actual - false_gap / 4)
                lead = pre_delta * (direction(cue - row["pre"]) - direction(decoy - row["pre"]))
                lag = actual * (direction(cue - x) - direction(decoy - x))
                error_groups[encounter].append((abs(actual), true, false, lead, lag))
    return summarize(all_groups), summarize(error_groups)


def direction(x):
    if x == 0:
        return 0
    return 1 if x > 0 else -1


def summarize(groups):
    return {"cases": sum(map(len, groups.values())), "groups": len(groups),
            "means": [fmean(fmean(column) for column in columns)
                      for columns in zip(*(zip(*vectors) for vectors in groups.values()))]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input_root", type=Path)
    cli.add_argument("--match-cases", type=Path)
    args = cli.parse_args()
    panels, sessions = rebuild(args.input_root)
    expected = json.loads(args.match_cases.read_text(encoding="utf-8")) if args.match_cases else None
    for family, rows in zip(("new", "continuing"), panels, strict=True):
        overall, paired = replay(rows, sessions)
        if expected is not None:
            for actual, original in zip(rows, expected[family], strict=True):
                for key in set(actual) | ({"donor", "false"} & original.keys()):
                    check_value = actual[key]
                    score_value = original[key]
                    if isinstance(check_value, float):
                        if not isclose(check_value, score_value, rel_tol=1e-12, abs_tol=1e-12):
                            raise ValueError(f"{family}: {key} differs at {actual['stamp']}")
                    elif check_value != score_value:
                        raise ValueError(f"{family}: {key} differs at {actual['stamp']}")
        print(json.dumps({"family": family, "landmarks": len(rows),
                          "all_own_true": overall, "paired_own_true_false_lead_lag": paired}))


if __name__ == "__main__":
    main()
