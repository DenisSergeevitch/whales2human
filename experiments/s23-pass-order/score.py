"""Check which passage orders a paired S23 comparison can observe."""

import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

DIGEST = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
TAGS = set("""
sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a
sw09_141a sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a
""".split())
ARMS = {
    "sonar": ({"SON 05", "MFAS", "LFAS", "LFAS-DS"}, "Control approach"),
    "playback": ({"Killer whale sound PB"}, "Noise control PB"),
}


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S23 digest mismatch")
    tags = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            time = float(row["sfromtot"])
            if not math.isfinite(time):
                raise ValueError("nonfinite elapsed seconds")
            second = round(time)
            minute, remainder = divmod(second, 60)
            timeline = tags[row["tagid"]]
            if abs(time - second) > 0.01 or remainder or minute in timeline:
                raise ValueError("invalid or duplicate minute")
            timeline[minute] = row["experiment"].strip()
    if tags.keys() != TAGS:
        raise ValueError("unexpected S23 tag set")
    return tags


def candidates(tags):
    eligible = {stage: defaultdict(list) for stage in range(1, 4)}
    exclusions = defaultdict(Counter)
    labels = {label for active, sham in ARMS.values() for label in (*active, sham)}
    for tag, timeline in tags.items():
        for start, label in sorted(timeline.items()):
            if label not in labels or timeline.get(start - 1) == label:
                continue
            if not timeline.get(start - 1):
                exclusions["left_censored"][label] += 1
                continue
            eligible[1][tag].append((start, label))
            before = [timeline.get(k) for k in range(start - 5, start)]
            after = [timeline.get(k) for k in range(start, start + 6)]
            if not all(before) or any(value != label for value in after):
                exclusions["incomplete_or_label_change"][label] += 1
                continue
            eligible[2][tag].append((start, label))
            if before != ["Baseline"] * 5:
                exclusions["prior_not_baseline"][label] += 1
                continue
            eligible[3][tag].append((start, label))
    return eligible, exclusions


def pair_sets(starts, active_labels, sham, stage):
    all_pairs, first, nearest = [], [], []
    for tag, runs in sorted(starts.items()):
        pairs = [
            (tag, active, control)
            for active, label in runs if label in active_labels
            for control, name in runs if name == sham
            if stage == 1 or abs(active - control) >= 11
        ]
        if pairs:
            all_pairs.extend(pairs)
            first.append(min(pairs))
            nearest.append(min(pairs, key=lambda p: (abs(p[1] - p[2]), p[1], p[2])))
    return {"first": first, "nearest": nearest, "all": all_pairs}


def summarize(pairs, group):
    active_first = {group(tag) for tag, active, control in pairs if active < control}
    sham_first = {group(tag) for tag, active, control in pairs if control < active}
    order_counts = [sum(active < control for _, active, control in pairs),
                    sum(control < active for _, active, control in pairs)]
    gaps = [abs(active - control) for _, active, control in pairs]
    return {
        "active_first": order_counts[0],
        "sham_first": order_counts[1],
        "active_first_groups": sorted(active_first),
        "sham_first_groups": sorted(sham_first),
        "rank": sum(count > 0 for count in order_counts),
        "opposite_group_orders": bool(active_first and sham_first
                                      and len(active_first | sham_first) > 1),
        "separation_minutes": [min(gaps), max(gaps)] if gaps else None,
    }


def report(tags):
    eligible, exclusions = candidates(tags)
    result = {"exclusions": exclusions, "stages": {}}
    sets = {}
    for stage, starts in eligible.items():
        stage_result = {"starts": Counter(label for rows in starts.values() for _, label in rows)}
        result["stages"][stage] = stage_result
        sets[stage] = {}
        for modality, (active, sham) in ARMS.items():
            selected = pair_sets(starts, active, sham, stage)
            sets[stage][modality] = selected
            stage_result[modality] = {}
            for method, pairs in selected.items():
                by_encounter = summarize(pairs, lambda tag: tag[:-1])
                by_encounter["by_year"] = summarize(pairs, lambda tag: tag[2:4])
                encounters = {tag[:-1] for tag, _, _ in pairs}
                by_encounter["drop_encounter_ranks"] = {
                    name: summarize([p for p in pairs if p[0][:-1] != name],
                                    lambda tag: tag[:-1])["rank"]
                    for name in sorted(encounters)
                }
                stage_result[modality][method] = by_encounter
    return result, sets


if __name__ == "__main__":
    result, pairs = report(load(Path(sys.argv[1])))
    output = {"summary": result, "pairs": pairs} if "--pairs" in sys.argv[2:] else result
    print(json.dumps(output, indent=2, sort_keys=True))
