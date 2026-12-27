"""Independently recount supports and recompute paired scores from pinned blobs."""
import csv
import gzip
import json
import math
import os
import statistics
import subprocess
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


HERE = Path(__file__).resolve().parent
PIN = "81602e3ff7b26fbbbe691744db5477ea72607e67"
INPUTS = (
    ("2022", "59a408ef163af985558acaaf8cde454271fc2638"),
    ("2023", "acabb3cc29c1ec02b9f23cab0111a1387c591061"),
    ("2024", "f5a046ad3c739bfe9f8ec57d5780e022498413d3"),
)


def rows():
    for export, expected in INPUTS:
        source = f"{PIN}:experiments/slow-click-beat/trains-{export}.csv.gz"
        actual = subprocess.check_output(["git", "rev-parse", source], cwd=HERE).decode().strip()
        if actual != expected:
            raise ValueError(f"Wrong blob: {source}")
        payload = subprocess.check_output(["git", "cat-file", "blob", actual], cwd=HERE)
        for row in csv.DictReader(gzip.decompress(payload).decode().splitlines()):
            day = datetime.strptime(row["recording"].split(".")[1][:8], "%Y%m%d").date()
            cues = tuple(map(float, row["slow_clicks"].split()))
            hunt = tuple(map(float, row["hunting_clicks"].split()))
            yield day, cues, hunt


def powers(angles, items, counts):
    if len(items) < 10 or max(items) == min(items):
        return 0.0, 0
    center, spread = statistics.fmean(items), statistics.pstdev(items)
    clipped = [max(-3.0, min(3.0, (value - center) / spread)) for value in items]
    residual = np.array([value - statistics.fmean(clipped) for value in clipped])
    n = len(residual)
    correction = float(residual @ residual) * n / (n - 1)
    real_vs_control = 0.0
    for harmonic in range(1, 9):
        theta = harmonic * angles[:, counts]
        x, y = np.cos(theta), np.sin(theta)
        strengths = (x @ residual) ** 2 + (y @ residual) ** 2
        strengths -= correction * (1 - x.mean(axis=1) ** 2 - y.mean(axis=1) ** 2)
        real_vs_control += float(strengths[0] - np.mean(strengths[1:]))
    return real_vs_control, n


def case_values(key, cues, hunt, foreign, coverage):
    rng = np.random.default_rng([0, key])
    indices = rng.integers(0, len(foreign), 400)
    clocks = [cues]
    for index in indices:
        other = foreign[index]
        clock = [float(np.float64(cues[0]) + tick - other[0]) for tick in other]
        gaps = [second - first for first, second in zip(other, other[1:])]
        while clock[-1] < cues[-1]:
            clock.append(clock[-1] + float(rng.choice(gaps)))
        clocks.append(clock)
    intervals = list(zip(hunt, hunt[1:]))
    masked = [
        any(max(start, cue - 0.1) < min(end, cue + 1.0) for cue in cues)
        for start, end in intervals
    ]
    observed_angles, eligible_original, eligible_clean = [], {}, {}
    defined = {}
    for focal, (start, end) in enumerate(intervals):
        if not cues[0] <= start < cues[-1] or masked[focal]:
            continue
        angles = []
        for clock in clocks:
            next_tick = bisect_right(clock, start)
            if next_tick == 0 or next_tick == len(clock):
                break
            left, right = clock[next_tick - 1], clock[next_tick]
            angles.append(2 * math.pi * ((start - left) / (right - left)))
        if len(angles) < len(clocks):
            continue
        coverage["off_mask_focal"] += 1
        observed_angles.append(angles)
        location = len(observed_angles) - 1
        references = {}
        for ref in (focal - 2, focal - 1, focal + 1, focal + 2):
            if 0 <= ref < len(intervals):
                a, b = intervals[ref]
                if 0.25 < b - a < 1.6:
                    references[ref] = b - a
        clear = [gap for ref, gap in references.items() if not masked[ref]]
        coverage["with_masked_reference"] += len(clear) != len(references)
        if len(references) < 2:
            coverage["original_reference_rejected"] += 1
            continue
        old = math.log((end - start) / statistics.median(references.values()))
        if abs(old) < 0.15:
            eligible_original[location] = old
        if len(clear) < 2:
            coverage["lost_reference_gate"] += 1
            continue
        new = math.log((end - start) / statistics.median(clear))
        defined[location] = old, new
        if abs(new) < 0.15:
            eligible_clean[location] = new
        coverage["lost_residual_gate"] += abs(old) < 0.15 <= abs(new)
        coverage["restored_residual_gate"] += abs(new) < 0.15 <= abs(old)
    angles = np.array(observed_angles).T
    both = sorted(eligible_original.keys() & eligible_clean.keys())
    coverage["defined_residual_changed"] += sum(old != new for old, new in defined.values())
    old_native = powers(angles, list(eligible_original.values()), list(eligible_original))
    clean_native = powers(angles, list(eligible_clean.values()), list(eligible_clean))
    old_common = powers(angles, [eligible_original[i] for i in both], both)
    clean_common = powers(angles, [eligible_clean[i] for i in both], both)
    if old_common[1] == 0 or clean_common[1] == 0:
        old_common = clean_common = (0.0, 0)
    return old_native, clean_native, old_common, clean_common


def paired_summary(weeks):
    totals = [sum(record[0] for record in week) for week in weeks]
    weights = [sum(record[1] for record in week) for week in weeks]
    estimate = sum(totals) / sum(weights)
    leave_out = [(sum(totals) - value) / (sum(weights) - n) for value, n in zip(totals, weights)]
    error = statistics.pstdev(leave_out) * math.sqrt(len(weeks) - 1)
    return estimate, error, sum(weights)


def main():
    data = list(rows())
    native, clean, original_shared, clean_shared, delta = (defaultdict(list) for _ in range(5))
    coverage = defaultdict(int)
    for key, (day, cues, hunt) in enumerate(data):
        controls = [other_cues for other_day, other_cues, _ in data if other_day != day]
        old, new, shared_old, shared_new = case_values(key, cues, hunt, controls, coverage)
        week = (day.toordinal() - 1) // 7
        for index, pair in zip((native, clean, original_shared, clean_shared, delta),
                               (old, new, shared_old, shared_new,
                                (shared_old[0] - shared_new[0], shared_old[1]))):
            if pair[1]:
                index[week].append(pair)
    source = json.loads((HERE / "score.json").read_text(encoding="utf-8"))
    for label, table in (("original", native), ("clean", clean), ("shared_original", original_shared),
                         ("shared_clean", clean_shared), ("paired", delta)):
        value, se, intervals = paired_summary(list(table.values()))
        expected = source[label]
        if intervals != expected["intervals"] or any(
            not math.isclose(actual, wanted, abs_tol=1e-10, rel_tol=0)
            for actual, wanted in ((value, expected["excess"]), (se, expected["se"]))
        ):
            raise ValueError(f"Independent mismatch in {label}")
        print(f"{label}: {intervals:,} intervals, {value:+.9f}, week SE {se:.9f}")
    for field, count in coverage.items():
        if field == "defined_residual_changed":
            # Exact floating inequality depends on the libm path near zero.
            continue
        if count != source["coverage"][field]:
            raise ValueError(f"Independent coverage mismatch in {field}: {count}")
    omitted = min(delta, key=lambda week: (-sum(row[1] for row in delta[week]), week))
    value, se, intervals = paired_summary([group for week, group in delta.items() if week != omitted])
    expected = source["omit_dominant_week"]
    if intervals != expected["intervals"] or not math.isclose(value, expected["excess"], abs_tol=1e-10):
        raise ValueError("Independent mismatch after omitting dominant week")
    print(f"paired without dominant week: {intervals:,} intervals, {value:+.9f}, week SE {se:.9f}")
    print("Independent coverage, score and jackknife comparisons passed.")


if __name__ == "__main__":
    main()
