"""Rebuild the ninth-click data and fit it with a separate optimizer."""
import argparse
import csv
import hashlib
import itertools
import math
import os
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import mean, median

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

RELEASE = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def reconstruct(source):
    with source.open("rb") as raw:
        if hashlib.file_digest(raw, "sha256").hexdigest() != RELEASE:
            raise ValueError("Expected the pinned S02 v2 release")
    entries = []
    counts = Counter()
    with source.open(encoding="utf-8-sig", newline="") as raw:
        reader = csv.DictReader(raw)
        fields = sorted((key for key in reader.fieldnames if key.startswith("ICI")),
                        key=lambda key: int(key[3:]))
        for line, record in enumerate(reader, 2):
            day = record["date"]
            if len(day) != 10 or day[:4] != record["year"]:
                counts["excluded dates"] += 1
                continue
            if not 1978 <= date.fromisoformat(day).year <= 2017:
                raise ValueError(f"Unexpected archive date in row {line}")
            intervals = [float(record[key] or 0) for key in fields]
            last = max((i for i, gap in enumerate(intervals, 1) if gap), default=0)
            if last < 8:
                counts["short"] += 1
                continue
            if min(intervals[:last]) <= 0:
                raise ValueError(f"Nonpositive internal gap in row {line}")
            first = intervals[:8]
            if any(gap < .015 - 1e-8 for gap in first) or max(first[:2]) > .23 + 1e-7:
                counts["ineligible opening"] += 1
                continue
            start = 0
            if max(first[:2]) >= .1 - 1e-10:
                start = first[:2].index(max(first[:2])) + 1
            pace = median(first[start:start + 6])
            if not .030 <= pace <= .060:
                counts["ineligible opening"] += 1
                continue
            a, b, previous, latest = first[4:]
            small, large = sorted((a, b))
            order = math.log(b) - math.log(a) if previous > large else 0
            values = list(np.log([pace, sum(first), latest, previous, small, large]))
            entries.append((line, day, 1 if last + 1 <= 11 else 0,
                            [*values, int(latest >= .1), order]))
            counts["scored"] += 1
    return entries, counts


def predict(training, test, outcomes):
    center = training.mean(axis=0)
    scale = np.sqrt(np.mean((training - center) ** 2, axis=0))
    # Treat exact training constants as such even if reduction rounded their mean.
    scale[np.ptp(training, axis=0) == 0] = 1
    design = np.column_stack((np.ones(len(training)), (training - center) / scale))
    future = np.column_stack((np.ones(len(test)), (test - center) / scale))

    def objective(weights):
        logits = design @ weights
        penalty = weights.copy()
        penalty[0] = 0
        loss = np.logaddexp(0, logits).sum() - outcomes @ logits + penalty @ penalty / 2
        gradient = (expit(logits) - outcomes) @ design + penalty
        return loss, gradient

    result = minimize(objective, np.zeros(design.shape[1]), method="BFGS",
                      jac=True, options={"gtol": 1e-9})
    if np.linalg.norm(objective(result.x)[1], ord=np.inf) > 2e-6:
        raise AssertionError("Independent fit failed to converge")
    return expit(future @ result.x), result.x[-1]


def score(entries):
    records = {}
    positive = folds = 0
    for year, group in itertools.groupby(sorted(entries, key=lambda row: row[1]),
                                         key=lambda row: row[1][:4]):
        held = list(group)
        rest = [row for row in entries if not row[1].startswith(year)]
        labels = np.array([row[2] for row in rest])
        full_rest = np.array([row[3] for row in rest])
        full_held = np.array([row[3] for row in held])
        base, _ = predict(full_rest[:, :-1], full_held[:, :-1], labels)
        expanded, coef = predict(full_rest, full_held, labels)
        positive += coef > 0
        folds += 1
        for row, p0, p1 in zip(held, base, expanded):
            line, day, target, features = row
            records[line] = (day, target, int(features[-2]), features[-1], p0, p1)
    return records, positive, folds


def verify_audit(path, predictions):
    with path.open(encoding="utf-8", newline="") as raw:
        observed = {int(row["row"]): row for row in csv.DictReader(raw)}
    if observed.keys() != predictions.keys():
        raise AssertionError("Primary and independent row sets differ")
    probability_error = 0
    for line, (day, near, trigger, order, p0, p1) in predictions.items():
        row = observed[line]
        if (row["date"], int(row["near_end"]), int(row["trigger_at_nine"])) != (day, near, trigger):
            raise AssertionError(f"Source labels disagree at row {line}")
        if not math.isclose(float(row["order"]), order, abs_tol=1e-12):
            raise AssertionError(f"Order differs at row {line}")
        probability_error = max(probability_error,
                                abs(p0 - float(row["baseline_probability"])),
                                abs(p1 - float(row["expanded_probability"])))
    if probability_error > 1e-6:
        raise AssertionError("Independent probabilities disagree")
    print(f"All {len(predictions)} audit rows verified, max probability error {probability_error:.3g}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--audit", type=Path, help="Check against a local primary audit")
    args = parser.parse_args()
    entries, counts = reconstruct(args.source)
    records, positive, folds = score(entries)
    baseline = defaultdict(list)
    expanded = defaultdict(list)
    for day, y, _, _, p0, p1 in records.values():
        p0, p1 = np.clip([p0, p1], 1e-12, 1 - 1e-12)
        baseline[day].append(-math.log2(p0 if y else 1 - p0))
        expanded[day].append(-math.log2(p1 if y else 1 - p1))
    daily_gain = [mean(baseline[day]) - mean(expanded[day]) for day in sorted(baseline)]
    rng = np.random.default_rng(20261222)
    boot = [mean(daily_gain[i] for i in rng.integers(len(daily_gain), size=len(daily_gain)))
            for _ in range(9999)]
    lower, upper = np.percentile(boot, [2.5, 97.5])
    print("Rows:", sum(counts.values()), dict(counts))
    print(f"Targets <=2: {sum(row[2] for row in entries)}/{len(entries)}; "
          f"{len(baseline)} dates; coefficient positive {positive}/{folds}")
    print(f"Baseline {mean(map(mean, baseline.values())):.8f}; "
          f"expanded {mean(map(mean, expanded.values())):.8f} bits/row")
    print(f"Gain {mean(daily_gain):+.8f}; date interval [{lower:+.8f}, {upper:+.8f}]")
    if args.audit:
        verify_audit(args.audit, records)


if __name__ == "__main__":
    main()
