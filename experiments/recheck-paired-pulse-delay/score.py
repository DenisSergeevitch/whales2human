"""Replay the published group summaries and audit the two interpretations."""
import csv
from collections import Counter, defaultdict
import gzip
from hashlib import sha1
import io
import json
from pathlib import PurePosixPath
import subprocess
import sys

REVISION = "cc40391037d70d749363df322d04c7b249490ee9"
DIRECTORY = "experiments/head-and-direction/"
BLOBS = {
    "rule.md": "2bf5004e6f2747e6727fb8ef221785115df09b6d",
    "dirs.py": "80a214992b7a6e5fef3c76548d10125be8411adb",
    "score.py": "9160acb70ecfd0d432e82c80f9a95d0f3c6fdd17",
    "read.py": "734e743e94dcac7187ca2a2fb8ff45589ea79f31",
    "check.py": "26c2b6a14838b87611c10b8c34b9f0ca256d1c62",
    "groups.csv.gz": "e2fcac822a7d5431b88b39b1f5698a3c401773f9",
    "closed_groups.csv.gz": "0740676c666d3b21dd2cb279d779b4f80eeb50f3",
    "minutes.csv.gz": "bd49cbb3226eafb8ed9c3691bd40b4b3c708eebc",
    "whale_clicks.csv.gz": "f99832878b069f1965abb7828ce037f758e6e460",
}
SIZE = 457
BAR = 3.5
WINDOWS = ((60, 228), (252, 420))
WHALE_KINDS = ("whale", "whale, mixed")


def snapshot(revision):
    if revision != REVISION:
        raise ValueError("Use the pinned source revision from the plan.")
    tables = {}
    for name, blob in BLOBS.items():
        data = subprocess.check_output(["git", "show", revision + ":" + DIRECTORY + name])
        if sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != blob:
            raise ValueError(f"Wrong input blob for {name}")
        if name.endswith(".csv.gz"):
            with io.TextIOWrapper(io.BytesIO(gzip.decompress(data)), encoding="utf-8-sig") as stream:
                reader = csv.DictReader(stream)
                tables[name] = (reader.fieldnames, list(reader))
    return tables


def reflected_index(index):
    if index < 0:
        return -index - 1
    if index >= SIZE:
        return 2 * SIZE - index - 1
    return index


def window_score(rear, front, low, high):
    """Archive's first maximum of the minimum of the two dilated curves."""
    grid = {}
    for centre in range(low, high + 1):
        nearby = [reflected_index(centre + shift) for shift in range(-2, 3)]
        grid[centre] = min(max(rear[i] for i in nearby), max(front[i] for i in nearby))
    centre = max(grid, key=grid.__getitem__)
    return grid[centre], centre


def strict_pass(rear, front, low, high):
    for a in range(low, high + 1):
        near_b = range(max(low, a - 2), min(high, a + 2) + 1)
        if rear[a] > BAR and any(front[b] > BAR for b in near_b):
            return True
    return False


def curves(a, b, front_score=4):
    rear = [0] * SIZE
    front = [0] * SIZE
    rear[a] = 4
    front[b] = front_score
    return rear, front


def synthetic_cases():
    results = []
    for low, high in WINDOWS:
        placements = [
            (f"interior_{distance}", low + 10, low + 10 + distance, 4)
            for distance in range(6)
        ]
        placements += [
            ("low_in", low, low + 2, 4),
            ("low_out", low - 1, low + 1, 4),
            ("high_in", high - 2, high, 4),
            ("high_out", high - 1, high + 1, 4),
            ("bar", low + 10, low + 10, BAR),
            ("missing", low + 10, low + 10, 0),
        ]
        for case, a, b, height in placements:
            for swapped in (False, True):
                rear, front = curves(a, b, height)
                if swapped:
                    rear, front = front, rear
                loose, centre = window_score(rear, front, low, high)
                results.append([low, high, case, swapped, loose, centre, strict_pass(rear, front, low, high)])
    # The archived score and its first maximizing centre agree for these two fixtures.
    a, b = curves(99, 103), curves(101, 103)
    pair = [window_score(*q, *WINDOWS[0]) for q in (a, b)]
    assert pair[0] == pair[1]
    assert not strict_pass(*a, *WINDOWS[0]) and strict_pass(*b, *WINDOWS[0])
    return {"cases": results, "same_summary": {"bins": [[99, 103], [101, 103]], "score_centre": list(pair[0])}}


def key(row):
    return row["minute"], row["line"]


def slow(row):
    return float(row["gap_s"]) >= 0.2


def published_line(rows):
    delays = sorted(
        float(row["head_ms"])
        for row in rows
        if slow(row) and float(row["head_score"]) > BAR
    )
    return any(b - a <= 0.2 + 1e-9 for a, b in zip(delays, delays[1:]))


def counts(lines):
    by_day = defaultdict(Counter)
    for (minute, _), rows in lines.items():
        scores = [float(row["head_score"]) for row in rows]
        uncertain = [row for row in rows if float(row["head_score"]) >= BAR]
        day = by_day[minute[:13]]
        day.update(
            lines=1,
            groups=len(rows),
            slow_groups=sum(map(slow, rows)),
            could=sum(map(slow, rows)) >= 2,
            published=published_line(rows),
            strict_group_fail=sum(score < BAR for score in scores),
            strict_group_pass=0,
            strictly_unresolved_groups=len(uncertain),
            strict_boundary_groups=scores.count(BAR),
            unresolved_lines=sum(map(slow, uncertain)) >= 2,
        )
    total = sum_counters(by_day)
    total["days"] = len(by_day)
    total["eligible_days"] = sum(day["could"] > 0 for day in by_day.values())
    total["published_days"] = sum(day["published"] > 0 for day in by_day.values())
    total["unresolved_days"] = sum(day["unresolved_lines"] > 0 for day in by_day.values())
    largest = min(by_day, key=lambda day: (-by_day[day]["groups"], day))
    return {
        "total": total,
        "dates": dict(sorted(by_day.items())),
        "largest_group_date": largest,
        "omit_largest_group_date": sum_counters({day: row for day, row in by_day.items() if day != largest}),
    }


def sum_counters(by_day):
    totals = {}
    for counts_for_date in by_day.values():
        for name, value in counts_for_date.items():
            totals[name] = totals.get(name, 0) + value
    return totals


def lines_by_class(rows, is_whale):
    lines = {"whale": defaultdict(list), "other": defaultdict(list)}
    for row in rows:
        lines["whale" if is_whale(row) else "other"][key(row)].append(row)
    return lines


def main(revision):
    tables = snapshot(revision)
    fields, large = tables["groups.csv.gz"]
    closed_fields, closed = tables["closed_groups.csv.gz"]
    for header in (fields, closed_fields):
        assert not {"front", "rear", "front_ms", "rear_ms"}.intersection(header)
    large_lines = lines_by_class(large, lambda row: "Sperm whale" in row["seen"])
    unmixed = [row for row in closed if row["mixed_directions"] == "0"]
    closed_lines = lines_by_class(unmixed, lambda row: row["kind"] in WHALE_KINDS)
    control = [row for row in closed if row["kind"] in WHALE_KINDS]
    direction_control = {}
    for flag, fields in (("0", ("head_score", "window_score")), ("1", ("head_score",))):
        rows = [row for row in control if row["mixed_directions"] == flag]
        for field in fields:
            direction_control[flag + "_" + field] = [sum(float(row[field]) > BAR for row in rows), len(rows)]
    historical = {k for k, rows in large_lines["whale"].items() if published_line(rows)}
    harvest = tables["whale_clicks.csv.gz"][1]
    harvest_keys = {key(row) for row in harvest}
    manifest = tables["minutes.csv.gz"][1]
    manifest_ids = {PurePosixPath(row["archive_name"]).stem for row in manifest if row["used_before"] == "0"}
    recorded = {row["minute"] for row in large}
    result = {
        "synthetic": synthetic_cases(),
        "large": {name: counts(lines) for name, lines in large_lines.items()},
        "closed": {name: counts(lines) for name, lines in closed_lines.items()},
        "closed_control": direction_control,
        "manifest": {
            "entries": len(manifest),
            "unused_in_original_practice": len(manifest_ids),
            "with_groups": len(manifest_ids & recorded),
            "manifest_without_groups": len(manifest_ids - recorded),
            "groups_outside_scored_manifest": len(recorded - manifest_ids),
        },
        "harvest": {
            "clicks": len(harvest),
            "keys": len(harvest_keys),
            "missing": len(historical - harvest_keys),
            "extra": len(harvest_keys - historical),
        },
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
