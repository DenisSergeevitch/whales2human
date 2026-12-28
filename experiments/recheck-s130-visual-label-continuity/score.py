"""Reconstruct the registered visual continuity and calibration comparisons."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
from statistics import median

PINS = (
    "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d",
    "e51427a084b2c0930e39b2c320b3764e4335f4576076e2fa39f53de5222ff879",
    "172a78b81424c36d5fe80a64fce8cf5d62e20fcbfe656530a05462d8b9d62f9f",
)
TRACKS = {3: (81356, 3, 4), 4: (81356, 6, 5), 8: (85452, 8, 9), 9: (85452, 11, 10)}
NAMES = ("Ali", "Daren")
MOTION = ("forward", "hold", "reverse", "timing")
CALIBRATION = ("hold", "acoustic", "timing")
GAP_LOW, GAP_HIGH = Fraction("0.050"), Fraction("0.600")
VELOCITY_LOW = Fraction("0.10")
CLOCK_LIMIT = Fraction("0.001")


@dataclass(frozen=True)
class Mark:
    scene: int
    time: Fraction
    role: int
    line: int
    optical_line: int | None = None
    manual: tuple | None = None
    acoustic: tuple | None = None
    excluded: str | None = None


def number(value):
    try:
        # Fraction accepts other syntaxes such as ratios; the source uses decimal text.
        parsed = Decimal(value.strip())
        return Fraction(parsed) if parsed.is_finite() else None
    except (AttributeError, InvalidOperation):
        return None


def point(row, prefix):
    x, y = (number(row[prefix + axis + "_fov"]) for axis in ("x", "y"))
    return (x, y) if x is not None and y is not None else None


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        yield from enumerate(csv.DictReader(source), 2)


def load(paths):
    for path, expected in zip(paths, PINS, strict=True):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")

    optical = defaultdict(list)
    intake = Counter()
    invalid = []
    for line, row in read(paths[0]):
        intake["optical_rows"] += 1
        session, time = number(row["session_id"]), number(row["T_H0_clust"])
        if session is None or time is None:
            intake["invalid_optical_key"] += 1
            invalid.append(["optical", line, "invalid join key"])
        else:
            optical[session, time].append((line, row))

    groups = defaultdict(list)
    for path, session in zip(paths[1:], (81356, 85452), strict=True):
        for line, row in read(path):
            intake["validated_rows"] += 1
            scene = next((s for s, entry in TRACKS.items()
                          if entry[0] == session and row["scene_id"] == f"scene{s}"), None)
            if number(row["session_id"]) != session or scene is None:
                intake["other_session_or_scene"] += 1
                continue
            track = number(row["track"])
            if track not in TRACKS[scene][1:]:
                intake["other_or_invalid_track"] += 1
                if track is None:
                    invalid.append([session, line, "invalid validated track"])
                continue
            time = number(row["T_H0"])
            if time is None:
                intake["invalid_validated_time"] += 1
                invalid.append([session, line, "invalid validated time"])
                continue
            role = TRACKS[scene][1:].index(track)
            groups[scene].append(Mark(scene, time, role, line))

    retained, duplicate = {}, []
    for scene in TRACKS:
        group = groups[scene]
        counts = Counter(m.time for m in group)
        retained[scene] = []
        for mark in sorted(group, key=lambda m: (m.time, m.line)):
            if counts[mark.time] > 1:
                duplicate.append(case(mark, "duplicate validated time"))
                continue
            retained[scene].append(visual(mark, optical[TRACKS[scene][0], mark.time]))
    return retained, sorted(duplicate, key=lambda c: (c["scene"], c["line"])), dict(intake), invalid


def visual(mark, matches):
    if len(matches) != 1:
        reason = "missing optical join" if not matches else "ambiguous optical join"
        return Mark(mark.scene, mark.time, mark.role, mark.line, excluded=reason)

    line, row = matches[0]
    loc = number(row["T_H0_loc"])
    manual = point(row, "ref_anat_")
    acoustic = point(row, "acoustic_")
    expected_track = TRACKS[mark.scene][1 + mark.role]
    reason = None
    if (row["scene_id"] != f"scene{mark.scene}" or number(row["track"]) != expected_track
            or (row["final_ID"] or "").strip() != NAMES[mark.role]):
        reason = "optical identity or scene gate"
    elif number(row["focal"]) != 1 or number(row["optical_subset"]) != 1:
        reason = "optical flags gate"
    elif loc is None or abs(loc - mark.time) > CLOCK_LIMIT:
        reason = "optical clock gate"
    elif manual is None:
        reason = "invalid manual point"
    return Mark(mark.scene, mark.time, mark.role, mark.line, line,
                manual if reason is None else None, acoustic, reason)


def choose(first, second):
    if first == second:
        return None
    return int(first > second)


def nearest(point, locations):
    return choose(*(sum((a - b) ** 2 for a, b in zip(point, location, strict=True))
                    for location in locations))


def timing(t, history):
    gaps = [[later - earlier for earlier, later in zip(sequence[-4:], sequence[-3:])]
            if len(sequence) >= 4 else []
            for sequence in history]
    if all(len(g) == 3 and all(GAP_LOW <= v <= GAP_HIGH for v in g) for g in gaps):
        choice = choose(*(abs(sequence[-1] + median(g) - t)
                          for sequence, g in zip(history, gaps, strict=True)))
        if choice is not None:
            return choice, "median"
    if all(history):
        return choose(-history[0][-1], -history[1][-1]), "fallback"
    return None, "fallback"


def case(mark, reason):
    return {"scene": mark.scene, "line": mark.line, "optical_line": mark.optical_line,
            "label": mark.role, "gate": reason}


def decide(mark, times, points, previous):
    record = case(mark, mark.excluded)
    if mark.manual is None:
        return record
    t = mark.time
    latest = [next((m for m in reversed(history) if 0 < t - m.time <= 1), None)
              for history in points]
    if any(m is None for m in latest):
        return record | {"gate": "missing recent visual", "latest": [
            m.line if m is not None else None for m in latest]}

    earlier = [next((m for m in reversed(history) if VELOCITY_LOW <= s.time - m.time <= 1), None)
               for s, history in zip(latest, points, strict=True)]
    held = [m.manual for m in latest]
    timing_choice, mode = timing(t, times)
    choices = {"hold": nearest(mark.manual, held),
               "timing": timing_choice,
               "wrong_time": nearest(previous.manual, held),
               "acoustic": nearest(mark.acoustic, held) if mark.acoustic is not None else None}
    if all(earlier):
        displacements = [
            tuple((t - s.time) * (p - q) / (s.time - r.time)
                  for p, q in zip(s.manual, r.manual, strict=True))
            for s, r in zip(latest, earlier, strict=True)
        ]
        for rule, sign in (("forward", 1), ("reverse", -1)):
            projected = [tuple(p + sign * d for p, d in zip(location, delta, strict=True))
                         for location, delta in zip(held, displacements, strict=True)]
            choices[rule] = nearest(mark.manual, projected)

    return record | {"choices": choices, "timing_mode": mode,
                     "acoustic_finite": mark.acoustic is not None, "latest": [m.line for m in latest],
                     "earlier": [m.line if m is not None else None for m in earlier],
                     "previous": previous.line}


def decisions(groups):
    for group in groups.values():
        times = [[], []]
        points = [[], []]
        previous = None
        for _, block in groupby(group, key=lambda m: m.time):
            marks = list(block)
            for mark in marks:
                yield decide(mark, times, points, previous)
            for mark in marks:
                times[mark.role].append(mark.time)
                if mark.manual is not None:
                    points[mark.role].append(mark)
                    previous = mark


def check_cutoff():
    marks = [Mark(3, Fraction(index, 10), index % 2, index, index,
                  (Fraction(index), Fraction(index % 2)), (Fraction(index), Fraction(0)))
             for index in range(1, 10)]
    target = marks[8]
    competing = Mark(3, target.time, 1, 50, 50, (Fraction(250), Fraction(250)))
    later = Mark(3, target.time + 1, 0, 51, 51, (Fraction(-200), Fraction(-200)))
    original = list(decisions({3: marks}))[-1]
    augmented = next(r for r in decisions({3: [*marks[:8], competing, target, later]})
                     if r["line"] == target.line)
    if "forward" not in original["choices"] or augmented != original:
        raise AssertionError("Frozen-eligibility cutoff check failed")


def complete(records, keys):
    return [row for row in records
            if all(row.get("choices", {}).get(key) is not None for key in keys)]


def tally(records, keys, pairs):
    labels = [r["label"] for r in records]
    counts = {key: sum(r["choices"][key] == label
                       for r, label in zip(records, labels, strict=True)) for key in keys}
    wins = {}
    for first, second in pairs:
        a = sum(r["choices"][first] == r["label"] != r["choices"][second] for r in records)
        b = sum(r["choices"][second] == r["label"] != r["choices"][first] for r in records)
        wins[f"{first}/{second}"] = [a, b]
    return {"n": len(records), "correct": counts, "paired_wins": wins}


def breakdown(records, keys, pairs):
    result = {"all": tally(records, keys, pairs)}
    for kind, values, group in (("scene", TRACKS, lambda r: r["scene"]),
                                ("file", (81356, 85452), lambda r: TRACKS[r["scene"]][0]),
                                ("label", (0, 1), lambda r: r["label"]),
                                ("coverage", ("primary", "weaker"),
                                 lambda r: "primary" if r["scene"] in (3, 8) else "weaker")):
        result[kind] = {str(value): tally([r for r in records if group(r) == value], keys, pairs)
                        for value in values}
    return result


def summarize(records, intake):
    broad = [r for r in records if "choices" in r]
    motion = complete(broad, MOTION)
    calibration = complete(broad, CALIBRATION)
    motion_pairs = tuple(("forward", k) for k in MOTION[1:])
    result = {
        "intake": intake,
        "coverage": {str(scene): coverage([r for r in records if r["scene"] == scene])
                     for scene in TRACKS},
        "motion": breakdown(motion, MOTION, motion_pairs),
        "calibration": breakdown(calibration, CALIBRATION,
                                 (("hold", "acoustic"), ("hold", "timing"), ("acoustic", "timing"))),
        "broad_timing": breakdown(complete(broad, ("hold", "timing")), ("hold", "timing"),
                                  (("hold", "timing"),)),
        "wrong_time": breakdown(complete(broad, ("hold", "wrong_time")), ("hold", "wrong_time"),
                                (("hold", "wrong_time"),)),
    }
    per_scene = result["motion"]["scene"]
    disagreements = {s: sum(per_scene[str(s)]["paired_wins"]["forward/hold"]) for s in TRACKS}
    deletion = {str(s): tally([r for r in motion if r["scene"] != s], MOTION, motion_pairs) for s in TRACKS}
    supported = sum(disagreements.values()) >= 20 and sum(n >= 3 for n in disagreements.values()) >= 3
    stable = all(summary["paired_wins"][pair][0] > summary["paired_wins"][pair][1]
                 for summary in [result["motion"]["all"], *deletion.values()]
                 for pair in ("forward/hold", "forward/reverse"))
    represented = [r for r in per_scene.values() if r["n"]]
    weights = {key: str(sum((Fraction(r["correct"][key], r["n"]) for r in represented),
                           Fraction()) / len(represented)) if represented else None for key in MOTION}
    result["motion"].update({
        "disagreements": disagreements, "leave_one_scene_out": deletion,
        "largest_scene": max(TRACKS, key=lambda s: (per_scene[str(s)]["n"], -s)) if motion else None,
        "equal_scene_accuracy": weights,
        "verdict": "supported" if supported and stable else "failed" if supported else "inconclusive",
    })
    return result


def coverage(records):
    counts = Counter(r["gate"] for r in records if r["gate"] is not None)
    broad = [r for r in records if "choices" in r]
    motion = [r for r in broad if "forward" in r["choices"]]
    acoustic = [r for r in broad if r["acoustic_finite"]]
    counts.update({
        "mapped": len(records), "manual": sum(r["optical_line"] is not None
                                            and r["gate"] in (None, "missing recent visual") for r in records),
        "broad": len(broad), "motion before ties": len(motion),
        "missing earlier velocity point": len(broad) - len(motion),
        "calibration before ties": len(acoustic), "missing acoustic point": len(broad) - len(acoustic),
    })
    for row in broad:
        counts["timing " + row["timing_mode"]] += 1
        for key, choice in row["choices"].items():
            if choice is None and (key != "acoustic" or row["acoustic_finite"]):
                counts[key + " tie or abstention"] += 1
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("optical", "first", "second"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--cases", type=Path, help="write private row-level audit")
    args = parser.parse_args()
    check_cutoff()
    groups, duplicates, intake, invalid = load((args.optical, args.first, args.second))
    records = sorted([*decisions(groups), *duplicates], key=lambda r: (r["scene"], r["line"]))
    result = summarize(records, intake)
    if args.cases:
        args.cases.write_text(json.dumps({"cases": records, "invalid": invalid, "summary": result},
                                         indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
