"""Reconstruct post-gap outcomes from @Tenischev's timed exports on the spent bouts."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import subprocess

import score

REVISION = "531617b6af3dd904a4e794f511b1ef07aa52c9dc"
TIMED = {
    "lines.csv": "8b69c180a7fa727e0116284f2e2f2c40e83f460c2b14d30b7aaab4a9fda1e031",
    "steps.csv": "2e52c823548332129537f524c8a9ae7a15fa4c28118c703a10506dff4bb41bfa",
}


def timed_rows(folder):
    for name, digest in TIMED.items():
        data = ((folder / name).read_bytes() if folder else subprocess.check_output(
            ["git", "show", f"{REVISION}:experiments/after-a-call/timed/{name}"]
        ))
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Wrong digest: {name}")
        yield list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def identity(row, key):
    return tuple(row[f] for f in (
        "encounter", "deployment", "delay", "own_ms", "way"
    )) + (key,)


def eligible_parent(tables):
    calls = {
        f'{r["file"]}@{float(r["start"]):.4f}': r
        for r in tables["calls.csv"] + tables["whole.csv"]
    }
    rejected = {r["call"] for r in tables["looks.csv"] if r["eye"] == "not"}
    all_lines = {}
    eligible = {}
    holes = set()
    for r in tables["listeners.csv"]:
        if r["training"] != "0":
            continue
        call = calls.get(r["call"])
        if r["what"] == "hole" and score.joins(r, call):
            holes.add(r["call"])
        if r["what"] != "bout" or not r["delay"]:
            continue
        key = identity(r, r["call"])
        if key in all_lines:
            raise ValueError("Duplicate parent line locator")
        all_lines[key] = r
        if r["own_ms"] or r["call"] in rejected:
            continue
        if not score.joins(r, call):
            raise ValueError("Parent line has no corresponding call")
        if score.bad_s9(r["deployment"], float(call["clock"])):
            continue
        features = tuple(float(r[name]) for name in (
            "before", "strength", "last", "age", "delay", "quiet", "way"
        ))
        gap = float(call["gaps"].split()[0])
        if not all(map(math.isfinite, (*features, gap))) or min(features[3], features[5], gap) <= 0:
            continue
        eligible[key] = (r, call, gap, features)
    return all_lines, eligible, len(holes)


def summarize(original, revised):
    errors = [abs(x - y) for x, y in zip(original, revised, strict=True)]
    sign = lambda x: (x > 0) - (x < 0)
    return {
        "lines": len(errors),
        "pearson_r": statistics.correlation(original, revised),
        "median_absolute_change": statistics.median(errors),
        "sign_agreement_lines": sum(sign(x) == sign(y) for x, y in zip(original, revised)),
    }


def forecast(rows):
    """Refit only the parent primary comparison on each new outcome column."""
    import numpy as np

    deployments = sorted({r["deployment"] for r in rows})
    x = np.array([r["features"] + [r["deployment"] == d for d in deployments] for r in rows])
    extended = np.column_stack((x, [r["gap"] for r in rows]))
    y = np.array([r["target"] for r in rows])
    seconds = np.array([r["clock"] for r in rows])
    weeks = seconds.astype(np.int64) // 604800
    encounters = np.array([r["encounter"] for r in rows])
    per_week = Counter(weeks)
    scores = []
    for week in sorted(per_week):
        test = weeks == week
        train = ((weeks != week) & ~np.isin(encounters, encounters[test])
                 & (np.abs(seconds[:, None] - seconds[test]).min(axis=1) > 86400))
        counts = Counter(weeks[train])
        if sum(train) < 20 or len(counts) < 5:
            raise ValueError("Insufficient parent fold")
        weights = np.array([1 / counts[w] for w in weeks[train]])
        weights /= weights.sum()
        errors = []
        for design in (x, extended):
            avg = np.average(design[train], axis=0, weights=weights)
            variance = np.average((design[train] - avg) ** 2, axis=0, weights=weights)
            sd = np.sqrt(variance)
            sd[sd < 1e-12] = 1.
            z = np.column_stack((np.ones(len(rows)), (design - avg) / sd))
            ridge = np.diag([0.] + [.1] * (z.shape[1] - 1))
            coefficients = np.linalg.solve(
                z[train].T @ (weights[:, None] * z[train]) + ridge,
                z[train].T @ (weights[:, None] * y[train]),
            )
            # Independent augmented least-squares solve verifies the normal equations.
            scale = np.sqrt(weights)[:, None]
            augmented = np.vstack((scale * z[train], np.sqrt(ridge)))
            outcomes = np.vstack((scale * y[train], np.zeros((z.shape[1], y.shape[1]))))
            checked, _, _, _ = np.linalg.lstsq(augmented, outcomes, rcond=None)
            prediction = z[test] @ coefficients
            np.testing.assert_allclose(prediction, z[test] @ checked, atol=1e-10, rtol=0)
            errors.append(abs(y[test] - prediction).mean(axis=0))
        scores.append(errors)
    means = np.asarray(scores).mean(axis=0)
    return [
        dict(history=float(base), with_gap=float(gap), gain=float(base - gap))
        for base, gap in means.T
    ]


def reconstruct(parent, timed):
    all_lines, retained, holes = eligible_parent(parent)
    lines, steps = timed
    timed_lines = {}
    for r in lines:
        key = identity(r, r["call"])
        if key in timed_lines:
            raise ValueError("Duplicate timed line locator")
        timed_lines[key] = r
    if timed_lines.keys() != all_lines.keys() or len(lines) != 334:
        raise ValueError("Republished line set disagrees")
    positions = {}
    for s in steps:
        key = (s["line"], int(s["step"]))
        if key in positions:
            raise ValueError("Duplicate timed step")
        positions[key] = Decimal(s["ms"])

    def slope(line, start):
        return (positions[line, start + 23] - positions[line, start]) / 115

    original_error = max(abs(slope(r["line"], 0) - Decimal(r["way"])) for r in lines)
    if original_error > Decimal(".000137"):
        raise ValueError("Original slopes disagree beyond combined table rounding")

    first_steps = Counter()
    by_call = defaultdict(list)
    original, earliest, delayed = [], [], []
    minimum_delayed_margin = math.inf
    timed_caller, lines_with_caller_time = 0, 0
    for key, (parent_line, call, gap, features) in retained.items():
        line = timed_lines[key]
        cue = Decimal(line["second"])
        onset = Decimal(line["start"])
        if abs(Decimal(line["clock"]) - Decimal(call["clock"])) > Decimal(".0011"):
            raise ValueError("Timed call's clock disagrees")
        if abs(cue - Decimal(str(gap / 1000))) > Decimal(".000051"):
            raise ValueError("Timed first gap disagrees")
        step = next(j for j in range(4) if onset + 5*j > cue + Decimal(".001"))
        first_steps[step] += 1
        available = line["caller"].split()
        if available:
            lines_with_caller_time += 1
            if any(Decimal(echo.rsplit("@", 1)[1]) <= cue for echo in available):
                timed_caller += 1
        minimum_delayed_margin = min(minimum_delayed_margin, float(onset + 15 - cue))
        before, strength, last, age, delay, quiet, way = features
        post = float(slope(line["line"], step))
        later = float(slope(line["line"], 3))
        original.append(way)
        earliest.append(post)
        delayed.append(later)
        by_call[line["call"]].append((
            parent_line, call, math.log2(gap),
            [before, abs(before), strength, last, math.log(age), delay, math.log2(quiet)],
            [way-before, post-before, later-before],
        ))
    if (len(by_call), len(retained)) != (190, 298):
        raise ValueError("Parent eligibility count disagrees")
    rows = []
    for members in by_call.values():
        parent_line, call, gap, _, _ = members[0]
        rows.append(dict(
            deployment=parent_line["deployment"], encounter=parent_line["encounter"],
            clock=float(call["clock"]), gap=gap,
            features=[statistics.mean(values) for values in zip(*(m[3] for m in members))]
            + [math.log2(1+len(members))],
            target=[statistics.mean(values) for values in zip(*(m[4] for m in members))],
        ))
    fits = dict(zip(("original", "first_complete_bin", "bin_3"), forecast(rows)))
    if abs(fits["original"]["history"] - .1454428900) > 1e-8 or abs(
        fits["original"]["with_gap"] - .1475148310
    ) > 1e-8:
        raise ValueError("Independent reconstruction disagrees with published MAEs")
    return {
        "verified_old_lines": len(lines),
        "max_original_slope_rounding_error": float(original_error),
        "retained_calls": len(by_call),
        "first_complete_bin_counts": first_steps,
        "first_complete_bin": summarize(original, earliest),
        "bin_3": summarize(original, delayed),
        "min_bin_3_recorder_margin_s": minimum_delayed_margin,
        "onset_holes": holes,
        "lines_with_timed_caller_echo": lines_with_caller_time,
        "lines_with_caller_echo_onset_by_second_click": timed_caller,
        "primary_mae": fits,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-dir", type=Path)
    parser.add_argument("--timed-dir", type=Path)
    options = parser.parse_args()
    print(json.dumps(reconstruct(score.load(options.parent_dir), timed_rows(options.timed_dir)),
                     indent=2, sort_keys=True))
