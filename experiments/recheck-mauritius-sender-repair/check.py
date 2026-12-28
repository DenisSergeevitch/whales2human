"""Independently recount arrival repairs using receiver timelines and binary-search histories."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
import hashlib
import json
from math import atan2, degrees, hypot, sqrt
from pathlib import Path
import subprocess
import sys

DIGEST = "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d"
SCENES = ("081356/scene3", "081356/scene4", "085452/scene8", "085452/scene9")
PEERS = ("Ali", "Daren")
SCALE = Q(154100, 256000)
WIDTH = Q("51.3")
SHORT = Q("21.5")
LONG = Q("30.29")
H2 = SHORT * SHORT + LONG * LONG


def rational(row, field):
    try:
        return Q(row[field])
    except ValueError:
        return None


def selected(rows):
    histories = defaultdict(list)
    parsed = []
    times = Counter()
    for index, row in enumerate(rows, 1):
        scene = row["session_id"] + "/" + row["scene_id"]
        label = row["final_ID"].strip()
        t = rational(row, "T_H0_loc")
        xy = tuple(rational(row, "ref_anat_" + axis + "_fov") for axis in "xy")
        event = dict(row=index, scene=scene, truth=label)
        parsed.append((event, t, xy, row))
        if scene not in SCENES:
            event["status"] = "outside"
        elif label not in PEERS or t is None or None in xy or (
            rational(row, "focal") != 1 or rational(row, "optical_subset") != 1
        ):
            event["status"] = "ineligible"
        else:
            times[scene, t] += 1

    for event, t, xy, _ in parsed:
        if "status" not in event:
            if times[event["scene"], t] > 1:
                event["status"] = "duplicate"
            else:
                histories[event["scene"], event["truth"]].append((t, xy))
    sorted_times = {}
    for key, seq in histories.items():
        seq.sort()
        sorted_times[key] = [t for t, _ in seq]
    return parsed, histories, sorted_times


def optical(point, left, right, tolerance=0):
    difference = sum((b - a) * (2 * x - a - b) for x, a, b in zip(point, left, right))
    if abs(difference) <= tolerance:
        return None
    return "Ali" if difference < 0 else "Daren"


def predicted(t, left, right):
    ranks = []
    for seq in (left, right):
        gaps = sorted(seq[i] - seq[i - 1] for i in range(1, len(seq)))
        if len(gaps) == 3 and gaps[0] >= Q(".05") and gaps[2] <= Q(".6"):
            ranks.append(abs(t - (seq[-1] + gaps[1])))
    if len(ranks) == 2 and ranks[0] != ranks[1]:
        return PEERS[ranks[1] < ranks[0]]
    if left[-1] == right[-1]:
        return None
    return PEERS[right[-1] > left[-1]]


def from_arrivals(receiver_times):
    # Solve two independent baselines measured from receiver 0. Scale the
    # camera Cartesian vector by h before evaluating its angular coordinates.
    t0, t1, t2 = receiver_times
    y = (t1 - t0) / WIDTH
    h_p = (t1 - t0) / 2 - (t2 - t0)
    q2 = (1 - y**2) * H2 - h_p**2
    if q2 < 0:
        return None
    h_normal = sqrt(q2)
    x = (float(LONG) * h_normal - float(SHORT * h_p)) / sqrt(H2)
    z = (float(SHORT) * h_normal + float(LONG * h_p)) / sqrt(H2)
    y = float(y) * sqrt(H2)
    return degrees(atan2(y, x)) / 3, 2 * degrees(atan2(z, hypot(x, y))) / 9


def timelines(a, b, d):
    # Keep an arbitrary nonzero clock origin for the repair that omits 01.
    return ((-b, -d, 0), (0, a, a + d), (0, a, b))


def reconstruct(event, row, point, head_a, head_b):
    sample = [rational(row, f"B{pair}_samples") for pair in ("01", "02", "12")]
    if None in sample:
        event["geometry"] = "missing_delays"
        return
    a, b, d = (value * SCALE for value in sample)
    r = a + d - b
    if abs(r) > 10:
        event["geometry"] = "loop"
        return
    fit = from_arrivals((0, a - r / 3, b + r / 3))
    if fit is None:
        event["geometry"] = "nominal_disk"
        return
    if any(abs(value - float(expected)) > 1e-6 for value, expected in zip(fit, point)):
        raise ValueError(f"Published bearing differs on row {event['row']}")
    repairs = []
    for timeline in timelines(a, b, d):
        candidate = from_arrivals(timeline)
        if candidate is None:
            repairs.append("infeasible")
        else:
            repairs.append(optical(candidate, head_a, head_b, 1e-9))
    if r == 0:
        event["zero_closure"] = True
    event["repairs"] = repairs
    if repairs.count("infeasible") > 1:
        event["geometry"] = "too_few_repairs"
    else:
        unanimous = len(set(repairs)) == 1 and repairs[0] in PEERS
        event.update(geometry="common", unanimous=unanimous,
                     hybrid=repairs[0] if unanimous else event["timing"])


def audit(rows):
    parsed, histories, times = selected(rows)
    for event, t, _, row in parsed:
        if "status" in event:
            continue
        keys = [(event["scene"], name) for name in PEERS]
        ends = [bisect_left(times.get(key, ()), t) for key in keys]
        if any(i == 0 or t - times[key][i - 1] > 1 for key, i in zip(keys, ends)):
            event["status"] = "history"
            continue
        point = tuple(rational(row, "acoustic_" + axis + "_fov") for axis in "xy")
        if None in point:
            event["status"] = "missing_direction"
            continue
        heads = [histories[key][i - 1][1] for key, i in zip(keys, ends)]
        nominal = optical(point, *heads)
        if nominal is None:
            event["status"] = "direction_tie"
            continue
        cadence = predicted(t, *(times[key][max(i - 4, 0):i] for key, i in zip(keys, ends)))
        if cadence is None:
            event["status"] = "timing_tie"
            continue
        event.update(status="paired", nominal=nominal, timing=cadence)
        reconstruct(event, row, point, *(tuple(map(float, head)) for head in heads))
    return [event for event, *_ in parsed]


def summarize(events):
    original = [e for e in events if e["status"] == "paired"]
    common = [e for e in original if e["geometry"] == "common"]
    options = [set(e["repairs"]) - {"infeasible"} for e in common]
    withheld = [e for e in common if not e["unanimous"]]
    return dict(
        paired=len(original),
        paired_nominal=sum(e["nominal"] == e["truth"] for e in original),
        paired_timing=sum(e["timing"] == e["truth"] for e in original),
        common=len(common),
        nominal=sum(e["nominal"] == e["truth"] for e in common),
        timing=sum(e["timing"] == e["truth"] for e in common),
        hybrid=sum(e["hybrid"] == e["truth"] for e in common),
        lower=sum(o == {e["truth"]} for e, o in zip(common, options)),
        upper=sum(e["truth"] in o for e, o in zip(common, options)),
        reversal=sum("Ali" in o and "Daren" in o for o in options),
        tie=sum(None in o for o in options),
        withheld=len(withheld),
        withheld_timing=sum(e["timing"] == e["truth"] for e in withheld),
    )


def check_clock_translation():
    for timeline in timelines(Q(3), Q(-5), Q(1)):
        if from_arrivals(timeline) != from_arrivals(tuple(t + 17 for t in timeline)):
            raise RuntimeError("Common-mode clock shift altered angle")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--private-details", type=Path, help="Compare primary decisions row by row")
    args = parser.parse_args()
    if hashlib.sha256(args.source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S130 optical CSV SHA-256 does not match the plan")
    with args.source.open(encoding="utf-8-sig", newline="") as src:
        events = audit(list(csv.DictReader(src)))
    check_clock_translation()

    primary = json.loads(subprocess.check_output([
        sys.executable, "-I", str(Path(__file__).with_name("score.py")), str(args.source),
    ]))
    independent = {"total": summarize(events)}
    independent["scene"] = {
        scene: summarize([e for e in events if e["scene"] == scene]) for scene in SCENES
    }
    independent["file"] = {
        file: summarize([e for e in events if e["scene"] in SCENES and e["scene"].startswith(file)])
        for file in ("081356", "085452")
    }
    independent["release_label"] = {
        name: summarize([e for e in events if e["truth"] == name]) for name in PEERS
    }
    independent["omit_scene"] = {
        scene: summarize([e for e in events if e["scene"] in SCENES and e["scene"] != scene])
        for scene in SCENES
    }
    for key, group in independent.items():
        comparisons = [(group, primary[key])] if key == "total" else [
            (counts, primary[key][case]) for case, counts in group.items()
        ]
        for expected, actual in comparisons:
            if expected != {metric: actual[metric] for metric in expected}:
                raise RuntimeError(f"Primary and independent counts differ in {key}: {expected}")
    if args.private_details:
        detail = json.loads(args.private_details.read_text(encoding="utf-8"))
        if len(events) != len(detail):
            raise RuntimeError("Wrong number of primary decision records")
        for expected, actual in zip(events, detail):
            if expected != actual:
                raise RuntimeError(f"Primary and independent decisions differ on row {expected['row']}")
    print(json.dumps(independent["total"], sort_keys=True))
    print("Independent geometry, history and grouped counts agree")
    if args.private_details:
        print(f"All {len(events)} decision records agree")


if __name__ == "__main__":
    main()
