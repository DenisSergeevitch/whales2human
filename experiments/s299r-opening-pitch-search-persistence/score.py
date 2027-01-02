"""Run the frozen S299R opening-pitch forecast."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from math import log1p
import os
from pathlib import Path
from statistics import mean

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

DIGEST = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAGS = set(("sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a "
            "sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a").split())
MODES = {"RC", "BUZZ"}
SONAR = {"CAS", "HPS", "MPS"}


def number(value):
    try:
        value = Decimal(value)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def unanimous(copies, field):
    values = {number(row[field]) for row in copies}
    return values.pop() if len(values) == 1 else None


def segments(rows, counts):
    unique = defaultdict(list)
    cutoff = Decimal("Infinity")
    unusable = False
    for row in rows:
        start, length, n = (number(row[field]) for field in ("sfromtot", "duration", "ClickN"))
        exposure = row["ExposureType"]
        if exposure in SONAR:
            if start is None or start < 0:
                unusable = True
            else:
                cutoff = min(cutoff, start)
        if length is not None and 0 <= length <= Decimal("1e-9") and n == 0:
            counts["empty_rows"] += 1
            continue
        if start is None or start < 0:
            unusable = True
        unique[(start, length, row["label"], exposure, n)].append(row)
    if unusable:
        counts["unknown_start_tags"] += 1
        return []
    counts["copies"] += sum(len(copies) - 1 for copies in unique.values())
    starts = defaultdict(list)
    for event, copies in unique.items():
        starts[event[0]].append((event, copies))
    groups = []
    component = []
    end = None
    for start, marks in sorted(starts.items()):
        if component and start >= end:
            groups.append(component)
            component = []
        if any(event[1] is None or event[1] <= 0 for event, _ in marks):
            counts["invalid_end_censored_tags"] += 1
            component = []
            break
        next_end = max(start + event[1] for event, _ in marks)
        end = max(end, next_end) if component else next_end
        component.extend(marks)
    if component:
        groups.append(component)
    output = []
    segment = []
    for group in groups:
        if len(group) == 1:
            event, copies = group[0]
            start, length, label, exposure, _ = event
            if exposure == "BP" and label in MODES and start < cutoff and start + length <= cutoff:
                if segment and start - sum(segment[-1][0][:2]) > 300:
                    output.append(segment)
                    segment = []
                segment.append((event, copies))
                continue
            counts["noneligible_mark_barriers"] += 1
        else:
            counts["overlap_or_collision_marks"] += len(group)
        if segment:
            output.append(segment)
            segment = []
    if segment:
        output.append(segment)
    return output


def cases(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S299R SHA-256")
    tags = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            tags[row["ind"]].append(row)
    if tags.keys() != TAGS:
        raise ValueError("Unexpected S299R tag inventory")

    output = []
    counts = Counter()
    for tag, rows in sorted(tags.items()):
        day = tag[:-1]
        block = "sw16_134-136" if day in {"sw16_134", "sw16_135", "sw16_136"} else day
        for segment in segments(rows, counts):
            for index, (event, copies) in enumerate(segment):
                start, length, label, _, n = event
                if label != "RC":
                    continue
                counts["clean_rc"] += 1
                if not index:
                    counts["no_prior"] += 1
                    continue
                prior, prior_copies = segment[index - 1]
                depth = unanimous(copies, "depth_first")
                pitch = unanimous(copies, "pitch_first")
                effort = unanimous(prior_copies, "odba_rms")
                if None in (depth, pitch, effort) or depth < 0 or pitch == 0 or effort < 0:
                    counts["invalid_context"] += 1
                    continue
                d, p = float(depth), abs(float(pitch))
                features = [
                    d, d**2, p, p**2, int(prior[2] == "BUZZ"),
                    log1p(float(prior[1])), float(effort),
                    log1p(float(start - sum(prior[:2]))),
                    log1p(float(start - segment[0][0][0])), int(pitch > 0),
                ]
                successor = segment[index + 1][0][2] if index + 1 < len(segment) else "unresolved"
                output.append({
                    "id": [tag, str(start)], "block": block, "x": features,
                    "y": float(min(30, length)), "successor": successor,
                    "reliable": n is not None and 5 <= n <= 5 * length,
                })
    return output, dict(counts)


def fit(train, test, column_count):
    weights = np.array([1 / len(group) / len(train) for group in train for _ in group])
    rows = [row for group in train for row in group]
    samples = np.array([row["x"][:column_count] for row in rows])
    targets = np.array([row["y"] for row in rows])
    center = weights @ samples
    spread = np.sqrt(weights @ ((samples - center)**2))
    spread[np.ptp(samples, axis=0) == 0] = 1.0
    z = (samples - center) / spread
    intercept = weights @ targets
    slopes = np.linalg.solve((z.T * weights) @ z + 0.01 * np.eye(column_count),
                             (z.T * weights) @ (targets - intercept))
    unseen = np.array([row["x"][:column_count] for row in test])
    prediction = np.clip(intercept + ((unseen - center) / spread) @ slopes, 0, 30)
    return prediction, float(slopes[-1])


def panel(rows, audit):
    blocks = defaultdict(list)
    for row in rows:
        blocks[row["block"]].append(row)
    kept = {}
    refused = {}
    for block, group in sorted(blocks.items()):
        n_up = sum(row["x"][-1] for row in group)
        if len(group) >= 10 and min(n_up, len(group) - n_up) >= 2:
            kept[block] = group
        else:
            refused[block] = len(group)

    folds, residuals, forecasts = [], defaultdict(list), []
    for block, test in kept.items():
        train = [group for key, group in kept.items() if key != block]
        if not train:
            break
        base, _ = fit(train, test, 9)
        full, slope = fit(train, test, 10)
        targets = np.array([row["y"] for row in test])
        folds.append({
            "block": block, "n": len(test), "n_up": sum(row["x"][-1] for row in test),
            "base": float(np.mean((targets - base)**2)),
            "full": float(np.mean((targets - full)**2)), "slope": slope,
        })
        for row, p_base, p_full in zip(test, base, full):
            key = f'{row["successor"]}/{"up" if row["x"][-1] else "down"}'
            residuals[key].append(row["y"] - p_base)
            if audit:
                forecasts.append([row["id"], row["x"], row["y"], row["successor"],
                                  row["reliable"], float(p_base), float(p_full)])

    base = mean(fold["base"] for fold in folds) if folds else None
    full = mean(fold["full"] for fold in folds) if folds else None
    gains = [fold["base"] - fold["full"] for fold in folds]
    omitted = [mean(gains[:i] + gains[i + 1:]) for i in range(len(gains))] if len(gains) > 1 else []
    result = {
        "n_eligible": len(rows), "n_scored": sum(fold["n"] for fold in folds),
        "refused": refused, "folds": folds,
        "base": base, "full": full, "saving_pct": 100 * (base - full) / base if base else None,
        "wins": sum(gain > 0 for gain in gains),
        "negative_slopes": sum(fold["slope"] < 0 for fold in folds),
        "omission_range": [min(omitted), max(omitted)] if omitted else [],
        "residuals": {key: {"n": len(values), "mean": mean(values)}
                      for key, values in sorted(residuals.items())},
    }
    if audit:
        result["forecasts"] = forecasts
    return result


def verdict(results):
    primary = results["all"]
    n = len(primary["folds"])
    saving = primary["saving_pct"]
    if n < 8 or saving is None:
        return "INCONCLUSIVE"
    if saving <= 0:
        return "RETIRED"
    guards_pass = all(
        len(guard["folds"]) >= 5 and (guard["saving_pct"] or 0) > 0
        and guard["negative_slopes"] > len(guard["folds"]) / 2
        for name, guard in results.items() if name != "all"
    )
    if (saving >= 1 and primary["negative_slopes"] == n
            and primary["omission_range"][0] > 0 and guards_pass):
        return "CANDIDATE"
    return "INCONCLUSIVE"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--audit", action="store_true", help="Private per-train replay; do not publish")
    args = parser.parse_args()
    rows, counts = cases(args.csv)
    results = {
        "all": panel(rows, args.audit),
        "deep": panel([row for row in rows if row["x"][0] >= 200], args.audit),
        "reliable": panel([row for row in rows if row["reliable"]], args.audit),
    }
    print(json.dumps({"verdict": verdict(results), "counts": counts, "panels": results}, indent=2))


if __name__ == "__main__":
    main()
