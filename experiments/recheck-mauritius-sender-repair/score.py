"""Reproduce the sender comparison and audit one-baseline delay repairs."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation, getcontext
from fractions import Fraction
import hashlib
import json
from math import atan2, degrees, hypot, sqrt
from pathlib import Path
from statistics import median

SHA = "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d"
SCENES = ("081356/scene3", "081356/scene4", "085452/scene8", "085452/scene9")
NAMES = ("Ali", "Daren")
H2 = Fraction("21.5") ** 2 + Fraction("30.29") ** 2
SCALE = Fraction(154100, 256000)


def number(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def fields(row, names):
    return tuple(number(row[name]) for name in names)


def choice(first, second, tolerance=0):
    if abs(first - second) <= tolerance:
        return None
    return NAMES[0] if first < second else NAMES[1]


def nearer(point, heads, tolerance=0):
    distances = [sum((x - y) ** 2 for x, y in zip(point, head)) for head in heads]
    return choice(*distances, tolerance)


def timing(time, histories):
    latest = [history[-1][0] for history in histories]
    gaps = [[y[0] - x[0] for x, y in zip(history, history[1:])] for history in histories]
    if all(len(seq) == 3 and all(Decimal(".050") <= d <= Decimal(".600") for d in seq)
           for seq in gaps):
        rhythm = choice(*(abs(t + median(seq) - time) for t, seq in zip(latest, gaps)))
        if rhythm is not None:
            return rhythm
    return choice(-latest[0], -latest[1])


def baseline(rows):
    groups = defaultdict(list)
    events = []
    for index, row in enumerate(rows, 1):
        scene = f"{row['session_id']}/{row['scene_id']}"
        name = row["final_ID"].strip()
        event = {"row": index, "scene": scene, "truth": name}
        events.append(event)
        if scene not in SCENES:
            event["status"] = "outside"
            continue
        time = number(row["T_H0_loc"])
        head = fields(row, ("ref_anat_x_fov", "ref_anat_y_fov"))
        flags = fields(row, ("focal", "optical_subset"))
        if name not in NAMES or time is None or None in head or flags != (1, 1):
            event["status"] = "ineligible"
            continue
        groups[scene].append((time, head, row, event))

    for entries in groups.values():
        counts = Counter(entry[0] for entry in entries)
        histories = {name: [] for name in NAMES}
        for time, head, row, event in sorted(entries, key=lambda entry: entry[0]):
            if counts[time] > 1:
                event["status"] = "duplicate"
                continue
            history = [histories[name][-4:] for name in NAMES]
            histories[event["truth"]].append((time, head))
            if any(not earlier or time - earlier[-1][0] > 1 for earlier in history):
                event["status"] = "history"
                continue
            point = fields(row, ("acoustic_x_fov", "acoustic_y_fov"))
            if None in point:
                event["status"] = "missing_direction"
                continue
            heads = [earlier[-1][1] for earlier in history]
            nominal = nearer(point, heads)
            cadence = timing(time, history)
            if nominal is None or cadence is None:
                event["status"] = "direction_tie" if nominal is None else "timing_tie"
                continue
            event.update(status="paired", nominal=nominal, timing=cadence)
            yield event, row, point, heads
    yield events, None, None, None


def projection(delays):
    a, b, d = delays
    g = (a + (b - d) / 2) / Fraction("76.95")
    p_times_h = -(b + d) / 2
    normal_sq = 1 - g**2 - p_times_h**2 / H2
    if normal_sq < 0:
        return None
    h = sqrt(H2)
    p = float(p_times_h) / h
    normal = sqrt(normal_sq)
    x = (30.29 * normal - 21.5 * p) / h
    z = (21.5 * normal + 30.29 * p) / h
    return degrees(atan2(g, x)) / 3, 2 * degrees(atan2(z, hypot(x, g))) / 9


def repairs(delays, heads):
    a, b, d = delays
    triples = ((b - d, b, d), (a, a + d, d), (a, b, b - a))
    options = []
    for repaired in triples:
        if repaired[0] + repaired[2] != repaired[1]:
            raise RuntimeError("Repair failed to close")
        point = projection(repaired)
        options.append("infeasible" if point is None else nearer(point, heads, 1e-9))
    return options


def audit(event, row, stored, heads):
    samples = fields(row, ("B01_samples", "B02_samples", "B12_samples"))
    if None in samples:
        event["geometry"] = "missing_delays"
        return
    delays = tuple(Fraction(value) * SCALE for value in samples)
    a, b, d = delays
    if abs(a + d - b) > 10:
        event["geometry"] = "loop"
        return
    point = projection(delays)
    if point is None:
        event["geometry"] = "nominal_disk"
        return
    if any(abs(x - float(y)) > 1e-6 for x, y in zip(point, stored)):
        raise ValueError(f"Nominal projection mismatch on source row {event['row']}")
    heads = [tuple(map(float, head)) for head in heads]
    options = repairs(delays, heads)
    if a + d == b:
        expected = nearer(point, heads, 1e-9)
        if options != [expected] * 3 or expected not in (None, event["nominal"]):
            raise ValueError(f"Zero-closure failure on source row {event['row']}")
        event["zero_closure"] = True
    event["repairs"] = options
    valid = [option for option in options if option != "infeasible"]
    if len(valid) < 2:
        event["geometry"] = "too_few_repairs"
        return
    unanimous = len(valid) == 3 and valid[0] is not None and len(set(valid)) == 1
    event.update(geometry="common", hybrid=valid[0] if unanimous else event["timing"],
                 unanimous=unanimous)


def summarize(events):
    counts = Counter(dict.fromkeys(
        ("rows", "qualified", "outside", "ineligible", "duplicate", "history",
         "missing_direction", "direction_tie", "timing_tie", "paired", "paired_nominal",
         "paired_timing", "missing_delays", "loop", "nominal_disk", "too_few_repairs",
         "common", "zero_closure", "nominal", "timing", "hybrid", "lower", "upper",
         "reversal", "tie", "opposite_nominal", "unanimous", "withheld",
         "withheld_timing", "hybrid_only", "timing_only", "reversal_zero", "infeasible_01",
         "infeasible_02", "infeasible_12"), 0))
    for event in events:
        counts["rows"] += 1
        status = event["status"]
        counts[status] += 1
        counts["qualified"] += status not in ("outside", "ineligible")
        if status != "paired":
            continue
        truth = event["truth"]
        counts["paired_nominal"] += event["nominal"] == truth
        counts["paired_timing"] += event["timing"] == truth
        counts[event["geometry"]] += 1
        zero = event.get("zero_closure", False)
        counts["zero_closure"] += zero
        for pair, option in zip(("01", "02", "12"), event.get("repairs", ())):
            counts["infeasible_" + pair] += option == "infeasible"
        if event["geometry"] != "common":
            continue
        nominal, cadence, hybrid = (event[key] for key in ("nominal", "timing", "hybrid"))
        for key, guess in zip(("nominal", "timing", "hybrid"), (nominal, cadence, hybrid)):
            counts[key] += guess == truth
        options = set(event["repairs"]) - {"infeasible"}
        counts["lower"] += options == {truth}
        counts["upper"] += truth in options
        reversal = set(NAMES) <= options
        counts["reversal"] += reversal
        counts["reversal_zero"] += reversal and zero
        counts["tie"] += None in options
        counts["opposite_nominal"] += any(name != nominal and name in options for name in NAMES)
        counts["unanimous"] += event["unanimous"]
        counts["withheld"] += not event["unanimous"]
        counts["withheld_timing"] += not event["unanimous"] and cadence == truth
        counts["hybrid_only"] += hybrid == truth and cadence != truth
        counts["timing_only"] += cadence == truth and hybrid != truth
    return dict(counts)


def control():
    delays = tuple(map(Fraction, (0, 6, 0)))
    point_a = projection((Fraction(6), Fraction(6), Fraction(0)))
    point_b = projection((Fraction(0), Fraction(0), Fraction(0)))
    options = repairs(delays, [point_a, point_b])
    swapped = repairs(delays, [point_b, point_a])
    if not set(NAMES) <= set(options) or any(
        new != (NAMES[1 - NAMES.index(old)] if old in NAMES else old)
        for old, new in zip(options, swapped)
    ):
        raise RuntimeError("Planted reversal or candidate swap not found")
    if repairs((Fraction(6), Fraction(6), Fraction(0)), [point_a, point_b]) != ["Ali"] * 3:
        raise RuntimeError("Coherent source changed across repairs")


def check_history_cutoff():
    def row(time, name):
        return {"session_id": "081356", "scene_id": "scene3", "final_ID": name,
                "T_H0_loc": time, "ref_anat_x_fov": "0" if name == "Ali" else "2",
                "ref_anat_y_fov": "0", "focal": "1", "optical_subset": "1",
                "acoustic_x_fov": "0", "acoustic_y_fov": "0"}

    target = row("0.3", "Ali")
    earlier = [row("0.1", "Ali"), row("0.2", "Daren")]
    revised = dict(target, final_ID="Daren", ref_anat_x_fov="100")
    first = list(baseline(earlier + [target]))[0]
    second = list(baseline(earlier + [revised, row("0.4", "Daren")]))[0]
    for key in ("nominal", "timing"):
        if first[0][key] != second[0][key]:
            raise RuntimeError("Present or future labels altered the current choice")
    if (first[2], first[3]) != (second[2], second[3]):
        raise RuntimeError("Present or future positions altered the audit inputs")


def run(rows):
    control()
    check_history_cutoff()
    for event, row, point, heads in baseline(rows):
        if row is None:
            events = event
        else:
            audit(event, row, point, heads)
    total = summarize(events)
    return events, {
        "total": total,
        "scene": {scene: summarize(e for e in events if e["scene"] == scene) for scene in SCENES},
        "file": {file: summarize(e for e in events if e["scene"] in SCENES
                                 and e["scene"].startswith(file + "/"))
                 for file in ("081356", "085452")},
        "release_label": {name: summarize(e for e in events if e["status"] == "paired"
                                          and e["truth"] == name) for name in NAMES},
        "omit_scene": {scene: summarize(e for e in events if e["scene"] in SCENES
                                        and e["scene"] != scene) for scene in SCENES},
    }


def main():
    getcontext().prec = 80
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--private-details", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.source.read_bytes()).hexdigest() != SHA:
        raise ValueError("S130 optical CSV SHA-256 does not match the plan")
    with args.source.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    # The published baseline gate is checked before any real repair is evaluated.
    reproduced = Counter()
    for event, row, _, _ in baseline(rows):
        if row is None:
            reproduced["qualified"] = sum(e["status"] not in ("outside", "ineligible") for e in event)
        else:
            reproduced["paired"] += 1
            reproduced["nominal"] += event["nominal"] == event["truth"]
            reproduced["timing"] += event["timing"] == event["truth"]
    if reproduced != dict(qualified=471, paired=275, nominal=174, timing=187):
        raise ValueError(f"#3011 comparison does not reproduce: {reproduced}")
    events, summary = run(rows)
    if args.private_details:
        args.private_details.write_text(json.dumps(events, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
