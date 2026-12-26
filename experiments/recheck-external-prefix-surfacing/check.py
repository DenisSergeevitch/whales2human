"""Rebuild case keys, targets, and Brier losses without importing score.py."""

import argparse
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
from statistics import mean
import sys

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import scipy.io
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from s06 import END, FAULTS

TAG_DATES = dict(zip(
    ["106a", "114b", "119b", "061b", "078a", "085a", "090b", "100b", "103a"],
    ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
     "2015-03-26", "2015-03-31", "2015-04-10", "2016-04-12"],
))


def number(value):
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError):
        return None


def rebuild(annotations, path):
    mat = scipy.io.loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    rate = Fraction(str(float(mat["fs"])))
    name = path.name.partition("prh")[0]
    limit = math.ceil((END.get(name, math.ceil(len(mat["p"]) / rate) + 30) - 30) * rate)
    depth = np.asarray(mat["p"][:limit], dtype=float)
    faults = [(Fraction(str(a)) - 1, Fraction(str(b)) + 1) for a, b in FAULTS.get(name, [])]
    ordered = []
    pulses = []
    for line, row in annotations:
        start = number(row["TsTo"])
        if start is None:
            continue
        clicks = [start]
        count = number(row["nClicks"])
        if count is not None and count.denominator == 1:
            for i in range(1, min(int(count), 41)):
                gap = number(row[f"ICI{i}"])
                if gap is None or gap <= 0:
                    break
                clicks.append(clicks[-1] + gap)
        pulses.extend((click, line) for click in clicks)
        ordered.append((line, int(number(row["Focal"]) == 1), number(row["Focal"]), clicks))
    rows = []
    latest = None
    candidates = sorted((clicks[4], line, clicks) for line, _, flag, clicks in ordered
                        if flag == 0 and len(clicks) >= 5)
    for t, line, clicks in candidates:
        start = clicks[0]
        if any(other != line and start <= pulse <= t for pulse, other in pulses):
            continue
        if latest is not None and t - latest < 30:
            continue
        origin, current = math.floor((t - 120) * rate), math.floor(t * rate)
        if origin < 4 or current >= len(depth):
            continue
        if any(a <= t and b >= (origin - 4) / rate for a, b in faults):
            continue
        past = depth[origin - 4:current + 1]
        if not np.all(np.isfinite(past)):
            continue
        smooth = np.sort(np.lib.stride_tricks.sliding_window_view(past, 5), axis=-1)[:, 2]
        at_five = math.floor((t - 5) * rate) - origin
        at_ten = math.floor((t - 10) * rate) - origin
        if not 3 <= smooth[-1] <= 40 or min(smooth[at_five:]) <= 1:
            continue
        latest = t
        last = np.flatnonzero(smooth <= 1)
        age = min(120, float(t - (origin + int(last[-1])) / rate)) if len(last) else 120
        early = [record for record in ordered if start - 30 <= record[3][0] < start]
        feature = (smooth[-1], (smooth[-1] - smooth[at_five]) / 5,
                   (smooth[at_five] - smooth[at_ten]) / 5, math.log1p(age),
                   math.log1p(sum(record[1] for record in early)), math.log1p(len(early)),
                   math.log(float(t - start)))
        stop = t + 30
        if math.ceil(stop * rate) >= len(depth) or any(a <= stop and b > t for a, b in faults):
            continue
        future = depth[current - 3:math.floor(stop * rate) + 1]
        if not np.all(np.isfinite(future)):
            continue
        smoothed = np.sort(np.lib.stride_tricks.sliding_window_view(future, 5), axis=-1)[:, 2]
        is_visit = int(any(smoothed <= 1))
        shape = int(clicks[4] + clicks[0] < 2 * clicks[2])
        rows.append((line, is_visit, shape, feature))
    return rows


def fit(training, target, w, outcomes, prior):
    """Solve the penalized likelihood by damped Newton iterations."""
    n = len(training[0])
    if np.min(outcomes) == np.max(outcomes):
        return np.full(len(target), prior)
    averages = w @ training
    centered = training - averages
    sd = np.sqrt(w @ (centered ** 2))
    sd[np.max(training, axis=0) == np.min(training, axis=0)] = 1
    design = np.c_[np.ones(len(training)), centered / sd]
    penalty = np.diag(np.r_[0.0, np.full(n, 0.1)])

    def value(b):
        z = design @ b
        return w @ (np.logaddexp(0, z) - z * outcomes) + b @ penalty @ b / 2

    b = np.zeros(n + 1)
    for _ in range(100):
        p = expit(design @ b)
        gradient = design.T @ (w * (p - outcomes)) + penalty @ b
        if max(abs(gradient)) < 1e-9:
            return expit(b[0] + (target - averages) / sd @ b[1:])
        hessian = design.T @ ((w * p * (1 - p))[:, None] * design) + penalty
        step = np.linalg.solve(hessian, gradient)
        current = value(b)
        while value(b - step) > current + 1e-15:
            step /= 2
        b -= step
    raise RuntimeError("Independent fit failed to converge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("tags", type=Path)
    parser.add_argument("--cases", type=Path)
    options = parser.parse_args()
    files = {}
    for entry in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        sha, name = entry.split()
        path = options.retag if name == "retag.csv" else options.tags / name
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
                raise ValueError(f"Wrong input digest for {name}")
        if name != "retag.csv":
            files[name[5:9]] = path
    if files.keys() != TAG_DATES.keys():
        raise ValueError("Unexpected tags in input manifest")
    with options.retag.open(encoding="utf-8-sig", newline="") as stream:
        records = list(enumerate(csv.DictReader(stream), start=2))
    by_day = {}
    for key, day in TAG_DATES.items():
        selected = [(line, row) for line, row in records if row["Tag"] == f"sw{key}"]
        opportunities = rebuild(selected, files[key])
        if opportunities:
            by_day[day] = opportunities
    predictions, losses = {}, {}
    support = []
    for day, evaluation in by_day.items():
        other = [group for date, group in by_day.items() if date != day]
        training = [row for group in other for row in group]
        prior = (0.5 + sum(mean(r[1] for r in group) for group in other)) / (len(other) + 1)
        weights = np.asarray([1 / (len(other) * len(group)) for group in other for _ in group])
        y = np.asarray([r[1] for r in training])
        actual = np.asarray([r[1] for r in evaluation])
        x = np.asarray([r[3] for r in training])
        test = np.asarray([r[3] for r in evaluation])
        shape = np.asarray([r[2] for r in evaluation])
        p0 = fit(x, test, weights, y, prior)
        p1 = fit(np.c_[x, [r[2] for r in training]], np.c_[test, shape], weights, y, prior)
        losses[day] = [float(np.mean((p - actual) ** 2)) for p in (prior, p0, p1)]
        predictions.update({r[0]: (r[1], float(p), float(q)) for r, p, q in zip(evaluation, p0, p1)})
        if min(Counter(shape).get(s, 0) for s in (0, 1)) >= 3 and len(set(actual)) == 2:
            support.append(day)
    if options.cases:
        with options.cases.open(newline="", encoding="utf-8-sig") as stream:
            comparison = {int(row["row"]): row for row in csv.DictReader(stream)}
        if predictions.keys() != comparison.keys():
            raise ValueError("Source-row keys differ")
        for key, (actual, base, augmented) in predictions.items():
            row = comparison[key]
            if (actual != int(row["visit"]) or abs(base - float(row["baseline"])) > 1e-6
                    or abs(augmented - float(row["shape"])) > 1e-6
                    or int((base >= 0.5) != bool(actual)) != int(row["baseline_miss"])
                    or int((augmented >= 0.5) != bool(actual)) != int(row["shape_miss"])):
                raise ValueError(f"Independent prediction mismatch at row {key}")
    print(json.dumps({
        "cases": len(predictions), "visits": sum(row[0] for row in predictions.values()),
        "days": {day: len(group) for day, group in by_day.items()},
        "losses": dict(zip(("constant", "baseline", "shape"), map(mean, zip(*losses.values())))),
        "support": sorted(support),
        "shape_gain_on_support": mean(losses[day][1] - losses[day][2] for day in support) if support else None,
        "misses": [sum((p[index] >= 0.5) != bool(p[0]) for p in predictions.values()) for index in (1, 2)],
        "matched_private_cases": bool(options.cases),
    }, indent=2))


if __name__ == "__main__":
    main()
