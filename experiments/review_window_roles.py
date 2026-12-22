"""Compare complete-prefix coverage by S01 local role in published windows."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "recipient"))

from forecast import Call, SEC as S, dialogues, sensor  # noqa: E402
from selection import audit_tag  # noqa: E402

FIELDS = ("available", "full", "expected", "fifth", "segments_with_prefix")


def ticks(value):
    result = Decimal(value) * S
    if result != result.to_integral_value():
        raise ValueError(f"Non-integral tick value: {value}")
    return int(result)


def read_windows(path):
    result = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            result[row["tag"]].append({
                "start": ticks(row["start_seconds"]),
                "end": ticks(row["end_seconds_exclusive"]),
                "tail": int(row["check_tail"]),
                "date": row["recording_date"],
            })
    return result


def onset_key(call):
    return call.tag, call.times[0], len(call.times)


def deduplicate(calls):
    groups = defaultdict(list)
    for call in calls:
        groups[onset_key(call)].append(call)
    unique, conflicts = [], 0
    for group in groups.values():
        unique.append(group[0])
        conflicts += len({call.role for call in group}) > 1
    return unique, conflicts


def role_audit(calls, cuts, limit, role_calls=None):
    role_calls = calls if role_calls is None else role_calls
    selected = {
        "all": calls,
        "wearer": [call for call in role_calls if call.role == 1],
        "other": [call for call in role_calls if call.role > 1],
    }
    return {name: {key: audit_tag(group, cuts, limit, False)[key] for key in FIELDS}
            for name, group in selected.items()}


def sensitivity(calls, cuts, limit):
    unique, conflicts = deduplicate(calls)
    groups = defaultdict(list)
    for call in calls:
        groups[onset_key(call)].append(call)
    role_safe = [group[0] for group in groups.values()
                 if len({call.role for call in group}) == 1]
    result = role_audit(unique, cuts, limit, role_safe)
    result["conflicting_groups"] = conflicts
    return result


def ratio(observed, expected):
    return observed / expected if expected else None


def main(root):
    windows = read_windows(HERE / "recipient" / "windows.csv")
    tags = sorted(tag for tag in windows if tag != "103a")
    groups = dialogues(root, {tag[:3] for tag in tags})
    output = {"scope": {"tags": tags, "windows": sum(len(windows[tag]) for tag in tags),
                        "excluded_103a_windows": len(windows["103a"])}, "tags": []}
    totals = {name: defaultdict(float) for name in ("all", "wearer", "other")}
    for tag in tags:
        rows = windows[tag]
        calls = groups.get(tag, [])
        if not calls:
            raise ValueError(f"No S01 calls for {tag}")
        depth, _, step = sensor(root, tag)
        limit = len(depth) * step
        cuts = [(row["start"], row["end"]) for row in rows]
        primary = role_audit(calls, cuts, limit)
        deduplicated = sensitivity(calls, cuts, limit)
        no_tail = role_audit(calls, [ (row["start"], row["end"]) for row in rows if not row["tail"]], limit)
        tag_result = {
            "tag": tag,
            "date": rows[0]["date"],
            "windows": len(rows),
            "tail_windows": sum(row["tail"] for row in rows),
            "sensor_seconds": limit / S,
            "primary": primary,
            "deduplicated": deduplicated,
            "no_tail": no_tail,
        }
        output["tags"].append(tag_result)
        for name in totals:
            for key in FIELDS:
                totals[name][key] += primary[name][key]
    output["summary"] = {
        name: {**{key: values[key] for key in FIELDS},
               "observed_over_expected": ratio(values["full"], values["expected"])}
        for name, values in totals.items()
    }
    output["leave_one_tag_out"] = {}
    for name in totals:
        values = totals[name]
        output["leave_one_tag_out"][name] = [
            {"omitted": row["tag"],
             "observed_over_expected": ratio(values["full"] - row["primary"][name]["full"],
                                              values["expected"] - row["primary"][name]["expected"])}
            for row in output["tags"]
        ]
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    args = parser.parse_args()
    main(args.inputs)
