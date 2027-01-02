"""Independently rebuild timelines and refit pitch forecasts using augmented least squares."""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from math import log1p
import os
from pathlib import Path
from statistics import mean
import subprocess
import sys

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


def decimal(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def reconstruct(path):
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tags[row["ind"]].append(row)

    records = []
    for tag, raw_rows in tags.items():
        stops = [decimal(row["sfromtot"]) for row in raw_rows
                 if row["ExposureType"] in ("CAS", "HPS", "MPS")]
        if any(t is None or t < 0 for t in stops):
            continue
        cutoff = min(stops, default=Decimal("Infinity"))
        keys, features = set(), defaultdict(set)
        for row in raw_rows:
            t = decimal(row["sfromtot"])
            span = decimal(row["duration"])
            n = decimal(row["ClickN"])
            if span is not None and 0 <= span <= Decimal("0.000000001") and n == 0:
                continue
            key = (t, row["label"], row["ExposureType"], span, n)
            keys.add(key)
            for field in ("depth_first", "pitch_first", "odba_rms"):
                features[key, field].add(decimal(row[field]))
        if any(key[0] is None or key[0] < 0 for key in keys):
            continue

        invalid = min((key[0] for key in keys if key[3] is None or key[3] <= 0),
                      default=Decimal("Infinity"))
        ordered = sorted((key for key in keys if key[0] < invalid), key=lambda key: key[0])
        previous, origin, latest_end, collected = None, None, Decimal("-Infinity"), []
        for index, key in enumerate(ordered):
            t, label, exposure, span, n = key
            end = t + span
            following = ordered[index + 1][0] if index + 1 < len(ordered) else invalid
            overlaps = t < latest_end or end > following
            latest_end = max(end, latest_end)
            if overlaps or exposure != "BP" or label not in ("RC", "BUZZ") or t >= cutoff or end > cutoff:
                previous = None
                continue
            if previous is None or t - (previous[0] + previous[3]) > 300:
                origin = t
                collected = []
            else:
                if collected:
                    collected[-1]["successor"] = label
                    collected = []
                if label == "RC":
                    counts = [
                        features[key, "depth_first"],
                        features[key, "pitch_first"],
                        features[previous, "odba_rms"],
                    ]
                    if all(len(values) == 1 and None not in values for values in counts):
                        depth, pitch, effort = (float(next(iter(values))) for values in counts)
                        if depth >= 0 and pitch != 0 and effort >= 0:
                            day = tag[:-1]
                            block = "sw16_134-136" if day in ("sw16_134", "sw16_135", "sw16_136") else day
                            gap = float(t - previous[0] - previous[3])
                            record = {
                                "id": (tag, str(t)), "block": block, "successor": "unresolved",
                                "x": [depth, depth * depth, abs(pitch), pitch * pitch,
                                      int(previous[1] == "BUZZ"), log1p(float(previous[3])), effort,
                                      log1p(gap), log1p(float(t - origin)), int(pitch > 0)],
                                "y": float(min(30, span)),
                                "reliable": n is not None and n >= 5 and n <= 5 * span,
                            }
                            records.append(record)
                            collected = [record]
            previous = key
            if label != "RC":
                collected = []
            elif not collected or collected[-1]["id"] != (tag, str(t)):
                collected = []
    return records


def predict(groups, holdout, size):
    rows = [row for block, group in groups.items() if block != holdout for row in group]
    weight = np.array([1 / (len(groups) - 1) / len(groups[row["block"]]) for row in rows])
    raw = np.array([row["x"][:size] for row in rows])
    location = np.average(raw, axis=0, weights=weight)
    scale = np.sqrt(np.average(np.square(raw - location), axis=0, weights=weight))
    scale[np.max(raw, axis=0) == np.min(raw, axis=0)] = 1
    design = np.column_stack((np.ones(len(rows)), (raw - location) / scale))
    regularizer = np.column_stack((np.zeros(size), 0.1 * np.identity(size)))
    response = np.array([row["y"] for row in rows])
    estimate = np.linalg.lstsq(np.vstack((design * np.sqrt(weight)[:, None], regularizer)),
                              np.r_[response * np.sqrt(weight), np.zeros(size)], rcond=None)[0]
    return [
        min(30, max(0, estimate[0] + ((row["x"][:size] - location) / scale) @ estimate[1:]))
        for row in groups[holdout]
    ], estimate[-1]


def verify_panel(rows, expected):
    groups = defaultdict(list)
    for row in rows:
        groups[row["block"]].append(row)
    groups = {
        key: items for key, items in groups.items()
        if len(items) >= 10 and 2 <= sum(item["x"][-1] for item in items) <= len(items) - 2
    }
    if len(groups) < 2:
        groups = {}
    forecast_by_id = {tuple(item[0]): item for item in expected["forecasts"]}
    folds = {fold["block"]: fold for fold in expected["folds"]}
    assert set(folds) == set(groups)
    assert set(forecast_by_id) == {row["id"] for group in groups.values() for row in group}
    assert expected["n_eligible"] == len(rows)
    errors = []
    losses = []
    for block, group in groups.items():
        base, _ = predict(groups, block, 9)
        extended, slope = predict(groups, block, 10)
        for row, b, f in zip(group, base, extended):
            audit = forecast_by_id[row["id"]]
            assert (row["y"], row["successor"], row["reliable"]) == tuple(audit[2:5])
            np.testing.assert_allclose(row["x"], audit[1], rtol=1e-12, atol=1e-12)
            errors += [abs(b - audit[5]), abs(f - audit[6])]
        baseline_loss = mean((row["y"] - forecast)**2 for row, forecast in zip(group, base))
        extended_loss = mean((row["y"] - forecast)**2 for row, forecast in zip(group, extended))
        fold = folds[block]
        assert len(group) == fold["n"]
        assert sum(row["x"][-1] for row in group) == fold["n_up"]
        errors += [abs(baseline_loss - fold["base"]), abs(extended_loss - fold["full"]),
                   abs(slope - fold["slope"])]
        losses.append((baseline_loss, extended_loss, slope))
    assert max(errors, default=0) < 1e-8
    return losses, max(errors, default=0)


def decision(panels):
    all_rows = panels["all"]
    if len(all_rows) < 8:
        return "INCONCLUSIVE"
    differences = [base - full for base, full, _ in all_rows]
    gain = mean(differences)
    if gain <= 0:
        return "RETIRED"
    required = 0.01 * mean(base for base, _, _ in all_rows)
    if gain < required or max(slope for _, _, slope in all_rows) >= 0:
        return "INCONCLUSIVE"
    if sum(differences) - max(differences) <= 0:
        return "INCONCLUSIVE"
    for name in ("deep", "reliable"):
        rows = panels[name]
        if (len(rows) < 5 or sum(base - full for base, full, _ in rows) <= 0
                or sum(slope < 0 for _, _, slope in rows) <= len(rows) / 2):
            return "INCONCLUSIVE"
    return "CANDIDATE"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    path = parser.parse_args().csv
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d":
        raise ValueError("Unexpected S299R SHA-256")
    rows = reconstruct(path)
    script = Path(__file__).with_name("score.py")
    scored = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(script), str(path), "--audit"], text=True))
    expected = scored["panels"]
    comparisons = {
        "all": rows,
        "deep": [row for row in rows if row["x"][0] >= 200],
        "reliable": [row for row in rows if row["reliable"]],
    }
    panels = {}
    maximum = 0.0
    for name, subset in comparisons.items():
        panels[name], difference = verify_panel(subset, expected[name])
        maximum = max(maximum, difference)
    result = decision(panels)
    assert scored["verdict"] == result
    print(f"CHECK PASS: {result}, {expected['all']['n_scored']} primary forecasts, max difference {maximum:.3g}")


if __name__ == "__main__":
    main()
