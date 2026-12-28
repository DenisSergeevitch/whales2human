"""Replay T-2827's delay check and audit its local pace reference."""
import csv
import gzip
import hashlib
import json
import os
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path

for thread_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[thread_var] = "1"

import numpy as np


PIN = "81602e3ff7b26fbbbe691744db5477ea72607e67"
BLOBS = {
    "2022": "59a408ef163af985558acaaf8cde454271fc2638",
    "2023": "acabb3cc29c1ec02b9f23cab0111a1387c591061",
    "2024": "f5a046ad3c739bfe9f8ec57d5780e022498413d3",
}
ROOT = Path(__file__).resolve().parents[2]
ORIGIN = date(2022, 1, 3)


def read_cases():
    cases = []
    seen = set()
    for season, digest in BLOBS.items():
        ref = f"{PIN}:experiments/slow-click-beat/trains-{season}.csv.gz"
        raw = subprocess.check_output(["git", "show", ref], cwd=ROOT)
        header = f"blob {len(raw)}\0".encode()
        if hashlib.sha1(header + raw).hexdigest() != digest:
            raise ValueError(f"Unexpected input blob for {season}")
        for row in csv.DictReader(gzip.decompress(raw).decode().splitlines()):
            identity = (season, row["recording"], row["case"])
            if identity in seen:
                raise ValueError(f"Duplicate case key in {season}")
            seen.add(identity)
            day = date.fromisoformat(
                f"{row['recording'].split('.')[1][:4]}-"
                f"{row['recording'].split('.')[1][4:6]}-"
                f"{row['recording'].split('.')[1][6:8]}"
            )
            slow, hunting = (
                np.array([float(mark) for mark in row[column].split()])
                for column in ("slow_clicks", "hunting_clicks")
            )
            for marks in (slow, hunting):
                if len(marks) < 2 or not np.isfinite(marks).all() or not (np.diff(marks) > 0).all():
                    raise ValueError(f"Invalid timestamps in {season}")
            cases.append((identity, day, (day - ORIGIN).days // 7, slow, hunting))
    return cases


def phases(key, slow, foreign, time):
    rng = np.random.default_rng([0, key])
    clocks = [slow]
    for pick in rng.integers(0, len(foreign), 400):
        donor = foreign[pick]
        shifted = list(slow[0] + donor - donor[0])
        while shifted[-1] < slow[-1]:
            shifted.append(shifted[-1] + rng.choice(np.diff(donor)))
        clocks.append(np.array(shifted))
    matrix = []
    for clock in clocks:
        left = np.searchsorted(clock, time, side="right") - 1
        right = np.clip(left + 1, 1, len(clock) - 1)
        phase = (time - clock[right - 1]) / (clock[right] - clock[right - 1])
        matrix.append(np.where((left >= 0) & (left < len(clock) - 1), phase, np.nan))
    return np.array(matrix)


def residuals(slow, hunting, covered):
    starts, ends = hunting[:-1], hunting[1:]
    gaps = ends - starts
    masked = ((starts[:, None] < slow + 1.0) & (ends[:, None] > slow - 0.1)).any(axis=1)
    interior = ((hunting[:, None] < slow + 1.0) & (hunting[:, None] > slow - 0.1)).any(axis=1)
    surviving_marks = {index: mark for index, mark in enumerate(hunting) if not interior[index]}
    eligible = (gaps > 0.25) & (gaps < 1.6)
    original = np.full(len(gaps), np.nan)
    clean = original.copy()
    counts = Counter()
    counts["in_bout"] = int(((starts >= slow[0]) & (starts < slow[-1])).sum())
    counts["valid_phases"] = int(covered.sum())
    counts["masked_focal"] = int((covered & masked).sum())
    for index in np.flatnonzero(covered & ~masked):
        counts["off_mask_focal"] += 1
        nearby = [
            ref for ref in range(max(0, index - 2), min(len(gaps), index + 3))
            if ref != index and eligible[ref]
        ]
        safe = [ref for ref in nearby if not masked[ref]]
        counts["with_masked_reference"] += len(nearby) != len(safe)
        if len(nearby) < 2:
            counts["original_reference_rejected"] += 1
            continue
        original[index] = np.log(gaps[index] / np.median(gaps[nearby]))
        if len(safe) < 2:
            counts["lost_reference_gate"] += 1
            counts["lost_reference_gate_accepted_original"] += abs(original[index]) < 0.15
            continue
        clean[index] = np.log(gaps[index] / np.median(gaps[safe]))
        witness = [surviving_marks[ref + 1] - surviving_marks[ref] for ref in safe]
        if len(witness) != len(safe) or not np.array_equal(witness, gaps[safe]):
            raise RuntimeError("Clean reference changed after deletion")
        counts["dependency_checks"] += 1
        counts["defined_residual_changed"] += original[index] != clean[index]
        counts["lost_residual_gate"] += abs(original[index]) < 0.15 <= abs(clean[index])
        counts["restored_residual_gate"] += abs(clean[index]) < 0.15 <= abs(original[index])
    return original, clean, counts


def measure(residual, mask, phase):
    values = residual[mask]
    n = len(values)
    if n < 10 or values.std() == 0.0:
        return 0.0, 0
    z = np.clip((values - values.mean()) / values.std(), -3.0, 3.0)
    z -= z.mean()
    bases = np.exp(2j * np.pi * phase[:, mask])
    weights = np.ones_like(bases)
    scores = np.zeros(len(phase))
    for harmonic in range(1, 9):
        weights *= bases
        scores += abs(weights @ z) ** 2
        scores -= sum(z ** 2) * n / (n - 1) * (1 - abs(weights.mean(axis=1)) ** 2)
    return float(scores[0] - scores[1:].mean()), n


def summary(rows, key):
    admitted = [row for row in rows if row[key][1]]
    n = sum(row[key][1] for row in admitted)
    if not n:
        return None
    weeks = sorted({row["week"] for row in admitted})
    excess = sum(row[key][0] for row in admitted) / n
    leave_out = np.array([
        sum(row[key][0] for row in admitted if row["week"] != week)
        / sum(row[key][1] for row in admitted if row["week"] != week)
        for week in weeks
    ]) if len(weeks) > 1 else np.array([])
    se = float(np.sqrt((len(weeks) - 1) / len(weeks) * sum((leave_out - leave_out.mean()) ** 2))) if len(leave_out) else None
    return dict(excess=excess, se=se, intervals=n, cases=len(admitted), weeks=len(weeks),
                recordings=len({row["id"][:2] for row in admitted}))


def audit():
    cases = read_cases()
    rows = []
    counts = Counter()
    for key, (identity, day, week, slow, hunting) in enumerate(cases):
        phase = phases(key, slow, [case[3] for case in cases if case[1] != day], hunting[:-1])
        original, clean, tally = residuals(slow, hunting, np.isfinite(phase).all(axis=0))
        counts.update(tally)
        original_valid, clean_valid = abs(original) < 0.15, abs(clean) < 0.15
        common = original_valid & clean_valid
        counts.update(original_residual_admitted=int(original_valid.sum()),
                      clean_residual_admitted=int(clean_valid.sum()), shared_residual_admitted=int(common.sum()))
        native_original = measure(original, original_valid, phase)
        native_clean = measure(clean, clean_valid, phase)
        shared_original = measure(original, common, phase)
        shared_clean = measure(clean, common, phase)
        if not shared_original[1] or not shared_clean[1]:
            shared_original = shared_clean = (0.0, 0)
        rows.append(dict(id=identity, week=week, original=native_original, clean=native_clean,
                         shared_original=shared_original, shared_clean=shared_clean,
                         paired=(shared_original[0] - shared_clean[0], shared_original[1])))

    week_support = Counter()
    for row in rows:
        week_support[row["week"]] += row["paired"][1]
    dominant = min(week_support, key=lambda week: (-week_support[week], week))
    pair = summary(rows, "paired")
    if pair is not None and pair["se"] is not None:
        pair["interval_95"] = [pair["excess"] + sign * 1.96 * pair["se"] for sign in (-1, 1)]
    published = summary(rows, "original")
    reproduced = published is not None and (
        f"{published['excess']:.3f}", f"{published['se']:.3f}"
    ) == ("0.273", "0.119")
    return dict(
        input_cases=len(cases),
        input_recordings=len({case[0][:2] for case in cases}),
        input_weeks=len(week_support),
        coverage={name: int(count) for name, count in counts.items()},
        published_reproduced=reproduced,
        original=published,
        clean=summary(rows, "clean"),
        shared_original=summary(rows, "shared_original"),
        shared_clean=summary(rows, "shared_clean"),
        paired=pair,
        dominant_week=dominant,
        dominant_week_intervals=week_support[dominant],
        omit_dominant_week=summary([row for row in rows if row["week"] != dominant], "paired"),
        by_export={
            season: {
                kind: summary([row for row in rows if row["id"][0] == season], kind)
                for kind in ("shared_original", "shared_clean", "paired")
            }
            for season in BLOBS
        },
    )


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, allow_nan=False))
