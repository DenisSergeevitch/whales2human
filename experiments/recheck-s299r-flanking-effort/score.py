"""Frozen S299R comparison. The default output contains aggregate data only."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import random
from statistics import mean

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np


DIGEST = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAGS = set("""
sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a
sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a
""".split())
EXPOSURES = {"CAS", "HPS", "MPS"}
MOTION = ("depth_first", "pitch_first", "vspeed_mean", "odba_rms")


def number(text):
    try:
        value = float(text)
    except (ValueError, TypeError):
        return None
    return value if math.isfinite(value) else None


@dataclass(frozen=True)
class Event:
    start: float
    exposure: str
    label: str
    duration: float | None
    depth: float | None
    pitch: float | None
    speed: float | None
    effort: float | None

    @property
    def end(self):
        return self.start + self.duration


@dataclass(frozen=True)
class Opportunity:
    tag: str
    a: Event
    b: Event
    c: Event
    p: Event | None

    @property
    def elapsed(self):
        return self.c.start - self.a.end

    @property
    def features(self):
        a, b, c = self.a, self.b, self.c
        return [
            math.log(a.effort), a.depth, a.pitch, c.depth, c.pitch, a.speed,
            math.log(a.duration), math.log(b.duration),
            math.log1p(b.start - a.end), math.log1p(c.start - b.end),
        ]

    @property
    def target(self):
        return math.log(self.c.effort)


def in_window(event, cut):
    return (
        event is not None and event.exposure == "BP"
        and event.duration is not None and event.duration > 0 and event.end < cut
    )


def close(first, following):
    return 0 <= following.start - first.end <= 300


def valid_effort(event):
    return event.effort is not None and event.effort > 0


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S299R SHA-256 mismatch")
    starts = defaultdict(lambda: defaultdict(set))
    cut = defaultdict(lambda: math.inf)
    audits = defaultdict(Counter)
    missing_bp_tags = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["ind"].strip()
            if tag not in TAGS:
                continue
            exposure = row["ExposureType"].strip()
            start = number(row["sfromtot"])
            audit = audits[tag[:8]]
            audit["input_rows"] += 1
            if start is None:
                audit["unplaceable"] += 1
                if exposure in EXPOSURES:
                    raise ValueError(f"Unplaceable exposure on {tag}")
                if exposure == "BP":
                    audit["unplaceable_bp"] += 1
                    missing_bp_tags.add(tag)
                continue
            if exposure in EXPOSURES:
                cut[tag] = min(cut[tag], start)
            event = Event(
                start, exposure, row["label"].strip(), number(row["duration"]),
                *(number(row[column]) for column in MOTION),
            )
            if event in starts[tag][start]:
                audit["exact_duplicates"] += 1
            starts[tag][start].add(event)
    if set(starts) != TAGS:
        raise ValueError("Pinned spent-tag roster does not match the input")
    return starts, cut, audits, missing_bp_tags


def opportunities(tag, starts, cut, audit):
    rows = []
    for _, group in sorted(starts.items()):
        event = next(iter(group)) if len(group) == 1 else None
        rows.append(event)
        audit["conflicting_starts"] += event is None
    result = []
    for index in range(2, len(rows)):
        a, b, c = rows[index - 2:index + 1]
        if c is None or c.label != "RC" or c.exposure != "BP" or c.start >= cut:
            continue
        audit["pre_cut_rc_with_two_predecessor_positions"] += 1
        if a is None or b is None:
            audit["ambiguous_predecessor"] += 1
            continue
        if a.label != "RC" or b.label not in {"RC", "BUZZ"}:
            audit["label_pattern"] += 1
            continue
        if not all(in_window(event, cut) for event in (a, b, c)):
            audit["outside_window_or_duration"] += 1
            continue
        if not (close(a, b) and close(b, c)):
            audit["gap"] += 1
            continue
        if (None in (a.depth, a.pitch, a.speed, c.depth, c.pitch)
                or not valid_effort(a) or not valid_effort(c)):
            audit["missing_motion_or_effort"] += 1
            continue
        p = rows[index - 3] if index >= 3 else None
        if not (in_window(p, cut) and p.label == "RC" and valid_effort(p) and close(p, a)):
            p = None
        audit["eligible_buzz" if b.label == "BUZZ" else "eligible_rc"] += 1
        result.append(Opportunity(tag, a, b, c, p))
    return result


def distances(buzz, control):
    return (
        abs(buzz.c.start - control.c.start), abs(buzz.c.depth - control.c.depth),
        abs(buzz.elapsed - control.elapsed),
    )


def pair_opportunities(events):
    controls = [op for op in events if op.b.label == "RC"]
    edges = []
    for buzz in (op for op in events if op.b.label == "BUZZ"):
        occupied = {buzz.a.start, buzz.b.start, buzz.c.start}
        for control in controls:
            delta_time, delta_depth, delta_elapsed = distances(buzz, control)
            if delta_time > 1800 or delta_depth > 100 or delta_elapsed > 60:
                continue
            if occupied.intersection((control.a.start, control.b.start, control.c.start)):
                continue
            weight = delta_time / 1800 + delta_depth / 100 + delta_elapsed / 60
            edges.append((weight, buzz.c.start, control.c.start, buzz, control))
    used = set()
    pairs = []
    for _, buzz_start, control_start, buzz, control in sorted(edges, key=lambda edge: edge[:3]):
        if buzz_start in used or control_start in used:
            continue
        used.update((buzz_start, control_start))
        pairs.append((buzz, control))
    return pairs


def forecast(train, test):
    center = train.mean(axis=0)
    scale = train.std(axis=0, ddof=1)
    scale[scale == 0] = 1
    x = (train[:, :-1] - center[:-1]) / scale[:-1]
    y = train[:, -1] - center[-1]
    beta = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ y)
    return center[-1] + ((test[:, :-1] - center[:-1]) / scale[:-1]) @ beta, beta[-1] / scale[-2]


def fold_losses(by_day, variant, cases):
    if len(by_day) < 2:
        return {}
    inputs = {}
    for day, pairs in sorted(by_day.items()):
        inputs[day] = np.asarray([
            [*op.features, float(op.b.label == "BUZZ"), op.target]
            for pair in pairs for op in pair
        ])
    scores = {}
    for day, test in inputs.items():
        train = np.concatenate([array for key, array in inputs.items() if key != day])
        y = test[:, -1]
        base, _ = forecast(np.delete(train, -2, axis=1), np.delete(test, -2, axis=1))
        extra, coefficient = forecast(train, test)
        base_mse = float(np.mean((y - base) ** 2))
        extra_mse = float(np.mean((y - extra) ** 2))
        scores[day] = {
            "base_mse": base_mse, "cue_mse": extra_mse, "cue_coefficient": float(coefficient),
            "gain": (base_mse - extra_mse) / base_mse if base_mse else None,
            "cue_worse_rows": int(np.count_nonzero(abs(y - extra) > abs(y - base))),
        }
        if cases is not None:
            for (buzz, control), a, b, c, d in zip(
                by_day[day], base[::2], base[1::2], extra[::2], extra[1::2]
            ):
                for op, without, with_cue in ((buzz, a, c), (control, b, d)):
                    cases.writerow([variant, day, op.tag, op.a.start, op.b.start, op.c.start,
                                    op.b.label, op.target, without, with_cue])
    return scores


def interval(values):
    if not values:
        return None
    rng = random.Random(2926)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))
    bounds = []
    for quantile in (0.025, 0.975):
        index = quantile * (len(draws) - 1)
        bottom = int(index)
        bounds.append(draws[bottom] + (index - bottom) * (draws[bottom + 1] - draws[bottom]))
    return bounds


def change(buzz, control):
    return (buzz.target - math.log(buzz.a.effort)) - (control.target - math.log(control.a.effort))


def prechange(buzz, control):
    return (
        (math.log(buzz.a.effort) - math.log(buzz.p.effort))
        - (math.log(control.a.effort) - math.log(control.p.effort))
    )


def contrast(by_day, function):
    per_day = {day: mean(function(*pair) for pair in pairs) for day, pairs in sorted(by_day.items())}
    return {
        "days": per_day,
        "mean": mean(per_day.values()) if per_day else None,
        "ci": interval(list(per_day.values())),
    }


def forecast_summary(by_day, variant, cases):
    scores = fold_losses(by_day, variant, cases)
    if not scores:
        return {"days": scores}
    gains = [row["gain"] for row in scores.values()]
    return {
        "days": scores,
        "base_mse": mean(row["base_mse"] for row in scores.values()),
        "cue_mse": mean(row["cue_mse"] for row in scores.values()),
        "cue_coefficient": mean(row["cue_coefficient"] for row in scores.values()),
        "gain": mean(gains) if None not in gains else None,
        "gain_ci": interval(gains) if None not in gains else None,
        "positive_days": sum(gain is not None and gain > 0 for gain in gains),
    }


def histories(by_day):
    complete = {}
    for day, pairs in by_day.items():
        valid = [(buzz, control) for buzz, control in pairs if buzz.p is not None and control.p is not None]
        if valid:
            complete[day] = valid
    return complete


def summarize(by_day, variant, cases):
    complete = histories(by_day)
    return {
        "pairs": {day: len(pairs) for day, pairs in sorted(by_day.items())},
        "complete": {day: len(pairs) for day, pairs in sorted(complete.items())},
        "forecast": forecast_summary(by_day, variant, cases),
        "complete_forecast": forecast_summary(complete, variant + "_complete", cases),
        "d": contrast(by_day, change),
        "d_complete": contrast(complete, change),
        "e": contrast(complete, prechange),
        "d_minus_e": contrast(complete, lambda buzz, control: change(buzz, control) - prechange(buzz, control)),
    }


def verdict(primary, omitted):
    forecast = primary["forecast"]
    reduced = omitted["forecast"]
    post, pre_guard = primary["d"]["mean"], primary["d_minus_e"]["mean"]
    if len(primary["pairs"]) < 6 or forecast.get("gain") is None:
        return "INCONCLUSIVE"
    if forecast["gain"] <= 0 or post <= 0:
        return "NOT_SUPPORTED"
    if len(primary["complete"]) >= 6 and pre_guard <= 0:
        return "NOT_SUPPORTED_TEMPORAL_SPECIFICITY"
    if (
        len(primary["complete"]) >= 6 and forecast["gain_ci"][0] > 0
        and forecast["cue_coefficient"] > 0 and post >= 0.05
        and reduced.get("gain") is not None and reduced["gain"] > 0
        and omitted["d"]["mean"] > 0 and primary["d_minus_e"]["ci"][0] > 0
        and omitted["d_minus_e"]["mean"] is not None and omitted["d_minus_e"]["mean"] > 0
    ):
        return "SUPPORTED_EXPLORATORY"
    return "INCONCLUSIVE"


def run(path, cases):
    starts, cuts, audits, missing_bp_tags = load(path)
    paired = defaultdict(list)
    fully_placeable = defaultdict(list)
    pair_ids = []
    ranges = []
    for tag in sorted(TAGS):
        day = tag[:8]
        pairs = pair_opportunities(opportunities(tag, starts[tag], cuts[tag], audits[day]))
        if not pairs:
            continue
        paired[day].extend(pairs)
        if tag not in missing_bp_tags:
            fully_placeable[day].extend(pairs)
        for buzz, control in pairs:
            pair_ids.append((tag, buzz.c.start, control.c.start))
            ranges.append(distances(buzz, control))
    dominant = min(paired, key=lambda day: (-len(paired[day]), day)) if paired else None
    primary = summarize(paired, "primary", cases)
    omitted = summarize({day: pairs for day, pairs in paired.items() if day != dominant}, "leave_dominant_out", cases)
    for day, audit in audits.items():
        audit["matched_pairs"] = len(paired.get(day, ()))
        for label in ("buzz", "rc"):
            audit["unmatched_" + label] = audit["eligible_" + label] - audit["matched_pairs"]
    signatures = json.dumps(sorted(pair_ids), separators=(",", ":"))
    return {
        "input_sha256": DIGEST, "coverage": audits, "dominant_day": dominant,
        "pair_ids_sha256": hashlib.sha256(signatures.encode()).hexdigest(),
        "caliper_distance_ranges": [[min(col), max(col)] for col in zip(*ranges)],
        "primary": primary, "leave_dominant_out": omitted,
        "placeable": summarize(fully_placeable, "placeable", cases) if missing_bp_tags else "same",
        "verdict": verdict(primary, omitted),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    if args.private_cases:
        with args.private_cases.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("variant", "date", "tag", "a_start", "b_start", "c_start", "label",
                             "observed_log_odba", "baseline_prediction", "cue_prediction"))
            result = run(args.input, writer)
    else:
        result = run(args.input, None)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
