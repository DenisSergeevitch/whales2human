"""Replay the frozen S130 sender comparison without distributing source rows."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import json
from pathlib import Path
from statistics import median

SHA256 = "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d"
SCENES = ("081356/scene3", "081356/scene4", "085452/scene8", "085452/scene9")
NAMES = ("Ali", "Daren")
LOW, HIGH = Decimal(".050"), Decimal(".600")


def number(raw):
    try:
        value = Decimal(raw)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def pick(costs):
    if costs[0] == costs[1]:
        return None
    return NAMES[0] if costs[0] < costs[1] else NAMES[1]


def direction(positions, point):
    return pick([sum((p - q) ** 2 for p, q in zip(pos, point)) for pos in positions])


def decide(history, current, point):
    if any(not h or current - h[-1][0] > 1 for h in history):
        return "history", None, None, None
    if None in point:
        return "missing_direction", None, None, None
    positions = [h[-1][1] for h in history]
    optical = direction(positions, point)
    swapped = direction(positions[::-1], point)
    if optical is None:
        assert swapped is None
        return "direction_tie", None, None, None
    assert swapped is not None and swapped != optical

    latest = [h[-1][0] for h in history]
    gaps = [[b[0] - a[0] for a, b in zip(h, h[1:])] for h in history]
    if all(len(g) == 3 and all(LOW <= d <= HIGH for d in g) for g in gaps):
        rhythm = pick([abs(t + median(g) - current) for t, g in zip(latest, gaps)])
        if rhythm is not None:
            return "paired", optical, rhythm, "median"
    rhythm = pick([-t for t in latest])
    return ("paired", optical, rhythm, "recency") if rhythm else ("rhythm_tie", optical, None, None)


def summarize(rows):
    keys = (
        "outside", "ineligible", "duplicate", "history", "missing_direction",
        "direction_tie", "rhythm_tie", "paired", "direction_correct",
        "rhythm_correct", "direction_only", "rhythm_only",
        "wrong_time_common", "wrong_time_current_correct", "wrong_time_prior_correct",
    )
    counts = dict.fromkeys(keys, 0)
    for event in rows:
        mode = event["status"]
        counts[mode] += 1
        if mode != "paired":
            continue
        a = event["optical"] == event["truth"]
        b = event["rhythm"] == event["truth"]
        counts["direction_correct"] += a
        counts["rhythm_correct"] += b
        counts["direction_only"] += a and not b
        counts["rhythm_only"] += b and not a
        if event["wrong_time"] is not None:
            counts["wrong_time_common"] += 1
            counts["wrong_time_current_correct"] += a
            counts["wrong_time_prior_correct"] += event["wrong_time"] == event["truth"]
    return counts


def audit(records):
    groups = defaultdict(list)
    events = []
    for i, row in enumerate(records, 1):
        scene = f"{row['session_id']}/{row['scene_id']}"
        truth = row["final_ID"].strip()
        event = {"row": i, "scene": scene, "truth": truth}
        events.append(event)
        if scene not in SCENES:
            event["status"] = "outside"
            continue
        t = number(row["T_H0_loc"])
        position = tuple(number(row[k]) for k in ("ref_anat_x_fov", "ref_anat_y_fov"))
        if (truth not in NAMES or t is None or None in position
                or any(number(row[k]) != 1 for k in ("focal", "optical_subset"))):
            event["status"] = "ineligible"
            continue
        point = tuple(number(row[k]) for k in ("acoustic_x_fov", "acoustic_y_fov"))
        groups[scene].append((t, position, point, event))

    for scene in SCENES:
        cohort = groups[scene]
        counts = Counter(t for t, *_ in cohort)
        history = {name: [] for name in NAMES}
        previous_point = (None, None)
        for t, position, point, event in sorted(cohort, key=lambda item: item[0]):
            if counts[t] > 1:
                event["status"] = "duplicate"
                continue
            prefix = [history[name][-4:] for name in NAMES]
            status, optical, rhythm, rule = decide(prefix, t, point)
            wrong_time = None
            if status == "paired" and None not in previous_point:
                wrong_time = direction([h[-1][1] for h in prefix], previous_point)
            event.update(status=status, optical=optical, rhythm=rhythm, rule=rule,
                         wrong_time=wrong_time)
            history[event["truth"]].append((t, position))
            previous_point = point
    return events


def report(events):
    total = summarize(events)
    scenes = {scene: summarize(e for e in events if e["scene"] == scene) for scene in SCENES}
    files = {file: summarize(e for e in events if e["scene"] in SCENES
                             and e["scene"].startswith(file + "/"))
             for file in ("081356", "085452")}
    drop = {scene: summarize(e for e in events if e["scene"] != scene) for scene in SCENES}
    subsets = {rule: summarize(e for e in events if e.get("rule") == rule)
               for rule in ("median", "recency")}
    names = {name: summarize(e for e in events if e["truth"] == name and e["status"] == "paired")
             for name in NAMES}
    lead = lambda s: s["direction_only"] - s["rhythm_only"]
    discord = lambda s: s["direction_only"] + s["rhythm_only"]
    guards = {
        "at_least_20_disagreements": discord(total) >= 20,
        "at_least_three_scenes_with_three_disagreements": sum(discord(s) >= 3 for s in scenes.values()) >= 3,
        "positive_overall_and_in_each_file": lead(total) > 0 and all(lead(s) > 0 for s in files.values()),
        "direction_does_not_trail_after_any_scene_deletion": all(lead(s) >= 0 for s in drop.values()),
    }
    return dict(total=total, scenes=scenes, files=files, drop_scene=drop,
                rhythm_subsets=subsets, labels=names, guards=guards)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--private-details", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.source.read_bytes()).hexdigest() != SHA256:
        raise ValueError("S130 optical CSV checksum does not match the plan")
    with args.source.open(encoding="utf-8-sig", newline="") as source, localcontext() as context:
        context.prec = 80
        events = audit(csv.DictReader(source))
    if args.private_details:
        args.private_details.write_text(json.dumps(events, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report(events), indent=2))


if __name__ == "__main__":
    main()
