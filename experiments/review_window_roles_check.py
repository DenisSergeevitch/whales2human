"""Independent arithmetic check for review_window_roles.py.

No import from the replay is used. Input hashes reuse forecast.checked; sensor
lengths come direct from the pinned MAT pressure arrays and release buffers.
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate
from pathlib import Path

from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "recipient"))

from forecast import checked  # noqa: E402

S = 10_000_000
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
           "106a": 30655, "106b": 32175, "114b": 23390,
           "119a": 33470, "119b": 31620}
FIELDS = ("available", "full", "expected", "fifth", "segments_with_prefix")


def ticks(value):
    result = Decimal(value) * S
    assert result == result.to_integral_value(), value
    return int(result)


def read_calls(root, tags):
    path = root / "S01/sperm-whale-dialogues.csv"
    checked(root, "S01/sperm-whale-dialogues.csv")
    result = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["REC"][2:6]
            if tag not in tags:
                continue
            fields = ["TsTo"] + [f"ICI{i}" for i in range(1, int(row["nClicks"]))]
            times = tuple(accumulate(int(Decimal(row[k]) * S) for k in fields))
            result[tag].append((int(row["Whale"]), times))
    return result


def sensor_limit(root, filename, tag):
    name = "S06/" + filename
    path = root / name
    checked(root, name)
    data = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    fs = float(data["fs"])
    pressure = data["p"]
    if tag in RELEASE:
        pressure = pressure[:int((RELEASE[tag] - 30) * fs)]
    return len(pressure) * round(S / fs)


def audit(calls, cuts, limit):
    ranges = [(max(a, 0), min(b, limit)) for a, b in cuts if b > 0 and a < limit]
    starts = [(times[0], times[4]) for _, times in calls
              if len(times) >= 5 and times[0] >= 0 and times[4] < limit]
    full = sum(any(a <= u and v < b for a, b in ranges) for u, v in starts)
    fifth = sum(any(a <= v < b for a, b in ranges) for _, v in starts)
    clips = sum(any(a <= u and v < b for u, v in starts) for a, b in ranges)
    shifted = sum(max(0, (b - a) - (v - u)) for u, v in starts for a, b in ranges)
    return {"available": len(starts), "full": full,
            "expected": float(Fraction(shifted, limit)), "fifth": fifth,
            "segments_with_prefix": clips}


def roles(calls, cuts, limit, role_calls=None):
    role_calls = calls if role_calls is None else role_calls
    groups = {"all": calls, "wearer": [c for c in role_calls if c[0] == 1],
              "other": [c for c in role_calls if c[0] > 1]}
    return {name: audit(group, cuts, limit) for name, group in groups.items()}


def sensitivity(calls, cuts, limit):
    groups = defaultdict(list)
    for call in calls:
        groups[call[1][0], len(call[1])].append(call)
    unique = [group[0] for group in groups.values()]
    safe = [group[0] for group in groups.values() if len({c[0] for c in group}) == 1]
    result = roles(unique, cuts, limit, safe)
    result["conflicting_groups"] = sum(len({c[0] for c in group}) > 1
                                       for group in groups.values())
    return result


def compare(actual, expected, label):
    for role in ("all", "wearer", "other"):
        for field in FIELDS:
            got, want = actual[role][field], expected[role][field]
            if field == "expected":
                if abs(got - want) > 1e-9 * max(1, abs(want)):
                    raise AssertionError(f"{label} {role} {field}: {got} != {want}")
            elif got != want:
                raise AssertionError(f"{label} {role} {field}: {got} != {want}")


def main(root, replay_path):
    replay = json.loads(replay_path.read_text())
    windows = defaultdict(list)
    with (HERE / "recipient/windows.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            windows[row["tag"]].append(row)
    tags = {row["tag"] for row in replay["tags"]}
    calls = read_calls(root, tags)
    assert tags == {tag for tag in windows if tag != "103a"}
    for row in replay["tags"]:
        tag = row["tag"]
        source = windows[tag]
        cuts = [(ticks(r["start_seconds"]), ticks(r["end_seconds_exclusive"])) for r in source]
        limit = sensor_limit(root, source[0]["sensor_file"], tag)
        assert limit / S == row["sensor_seconds"], tag
        tag_calls = calls[tag]
        compare(roles(tag_calls, cuts, limit), row["primary"], tag + " primary")
        compare(sensitivity(tag_calls, cuts, limit), row["deduplicated"], tag + " deduplicated")
        no_tail = [(ticks(r["start_seconds"]), ticks(r["end_seconds_exclusive"]))
                   for r in source if not int(r["check_tail"])]
        compare(roles(tag_calls, no_tail, limit), row["no_tail"], tag + " no-tail")
        print(tag, "OK", row["primary"]["all"]["full"], "/", row["primary"]["all"]["expected"])
    print("Independent check passed for", len(tags), "tags; S01 and S06 hashes verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("replay", type=Path)
    args = parser.parse_args()
    main(args.inputs, args.replay)
