"""Replay T-2859 on its Gulf archive, then audit the final caller merge."""
import csv
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np

REVISION = "7a9de66af43a81953691d8bdce150682aebfb3d5"
DIRECTORY = "experiments/near-quiet/"
BLOBS = {
    "whales.csv.gz": "c9a9ed377cf06ede90d46e01bc7f1bd99ba7bb76",
    "rows.csv": "742eaf295dbbbbfe5f9982f11932556e651d30fa",
}
GULF = set("""georges2022 georges2024 basin2021 basin2022 basin2023 basin2024
jordan2021a jordan2021b jordan2022 jordan2023 wilkinson2021 wilkinson2023
wilkinson2024""".split())


@dataclass(frozen=True)
class Row:
    begin: float
    end: float
    bearing: float


def read_table(name):
    data = subprocess.check_output(["git", "show", f"{REVISION}:{DIRECTORY}{name}"])
    actual = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if actual != BLOBS[name]:
        raise ValueError(f"Unexpected blob for {name}: {actual}")
    if name.endswith(".gz"):
        data = gzip.decompress(data)
    return csv.DictReader(io.StringIO(data.decode("utf-8")))


def angle(first, second):
    return abs((first - second + 180) % 360 - 180)


def utc_day(filename):
    match = re.search(r"\.(\d{4})(\d\d)(\d\d)T\d{4}", filename)
    return (date(*map(int, match.groups())) - date(1970, 1, 1)).days


def unique_match(bearings, target):
    distances = [angle(bearing, target) for bearing in bearings]
    closest = min(distances, default=180.0)
    if closest >= 6:
        return None, "unmatched"
    if distances.count(closest) != 1:
        return distances.index(closest), "ambiguous"
    return distances.index(closest), "matched"


def merge(bearings, rows, counts):
    kept = []
    omitted = []
    for row in sorted(rows, key=lambda item: item.begin):
        match, status = unique_match(bearings, row.bearing)
        blockers = [item for item in kept if angle(item[0].bearing, row.bearing) < 15]
        if blockers:
            omitted.append((row, match, status, blockers))
        else:
            kept.append((row, match, status))
    counts["kept"] += len(kept)
    counts["omitted"] += len(omitted)
    credited = {match for _, match, _ in kept if match is not None}
    restored, overlap, permissive = {}, {}, {}
    for row, match, status, blockers in omitted:
        counts[f"omitted_{status}"] += 1
        if status != "matched":
            continue
        if match in credited:
            counts["omitted_already_credited"] += 1
            continue
        permissive.setdefault(match, row)
        for blocker, other, blocker_status in blockers:
            if blocker_status == "matched" and other != match:
                restored.setdefault(match, row)
                if max(row.begin, blocker.begin) < min(row.end, blocker.end):
                    overlap.setdefault(match, row)
    return kept, restored, overlap, permissive


def vector(size, credits):
    q = 12 / 360
    result = np.full(size, -q * len(credits), dtype=float)
    for index in credits:
        if index is not None:
            result[index] += 1
    return result / (1 - size * q)


def load():
    groups = {}
    for row in read_table("whales.csv.gz"):
        key = row["recorder"], row["recording"]
        if key in groups:
            raise ValueError(f"Duplicate metadata key: {key}")
        groups[key] = row
    if {recorder for recorder, _ in groups} != GULF:
        raise ValueError("Unexpected recorder coverage")
    per_recording = defaultdict(list)
    counts = {recorder: Counter() for recorder in GULF}
    for row in read_table("rows.csv"):
        key = row["recorder"], row["recording"]
        if key not in groups:
            raise ValueError(f"Unjoined candidate: {key}")
        counts[key[0]]["rows"] += 1
        if float(row["scatter"]) < 0.06:
            candidate = Row(float(row["begin"]), float(row["end"]), float(row["bearing"]))
            if candidate.begin >= candidate.end or not -180 <= candidate.bearing <= 180:
                raise ValueError(f"Invalid candidate: {key}")
            per_recording[key].append(candidate)

    files = []
    for (recorder, filename), metadata in groups.items():
        bearings = list(map(float, metadata["bearings"].split()))
        rows = per_recording[recorder, filename]
        count = counts[recorder]
        count["recordings"] += 1
        count["directions"] += len(bearings)
        count["steady"] += len(rows)
        if not bearings:
            count["no_directions"] += 1
        kept, restored, overlap, permissive = merge(bearings, rows, count)
        count["kept_matched"] += sum(status == "matched" for _, _, status in kept)
        count["kept_ambiguous"] += sum(status == "ambiguous" for _, _, status in kept)
        count["kept_unmatched"] += sum(status == "unmatched" for _, _, status in kept)
        for label, mapping in (("restored", restored), ("overlap", overlap), ("permissive", permissive)):
            count[label] += len(mapping)
            count[f"{label}_recordings"] += bool(mapping)
        if not bearings:
            continue
        size = len(bearings)
        if size >= 30:
            raise ValueError(f"Invalid chance correction denominator: {size}")
        near = [sum(angle(first, second) < 30 for second in bearings) - 1 for first in bearings]
        predictors = np.column_stack((near, size - 1 - np.array(near)))
        baseline = vector(size, [match for _, match, _ in kept])
        responses = np.stack([baseline] + [baseline + vector(size, credits)
                                          for credits in (restored, overlap, permissive)])
        files.append((recorder, utc_day(filename), int(metadata["seconds"]) > 400,
                      predictors, responses, tuple(permissive)))
    return files, counts


class Fit:
    """The day-stratified signed-credit estimating equation in T-2859."""

    def __init__(self, block, week, predictors, responses):
        self.weeks = int(max(week)) + 1
        active = np.unique(block[np.any(responses != 0, axis=0)])
        take = np.isin(block, active)
        self.block = np.searchsorted(active, block[take])
        self.block_count = len(active)
        self.week = np.zeros(len(active), dtype=int)
        self.week[self.block] = week[take]
        self.x = predictors[take]
        self.x2 = self.x[:, :, None] * self.x[:, None, :]
        self.y = np.array([np.bincount(self.block, answer[take], self.block_count)
                           for answer in responses])
        self.observed = np.array([[
            np.bincount(week[take], answer[take] * feature, self.weeks)
            for feature in self.x.T
        ] for answer in responses])

    def solve(self, variant, weights, farther_only=False):
        predictors = self.x[:, 1:] if farther_only else self.x
        cross = self.x2[:, 1:, 1:] if farther_only else self.x2
        observed = self.observed[variant, 1:] if farther_only else self.observed[variant]
        observed = observed @ weights
        total = self.y[variant] * weights[self.week]
        params = np.zeros(predictors.shape[1])
        for _ in range(80):
            speed = np.exp(np.clip(predictors @ params, -20, 20))
            denominator = np.bincount(self.block, speed, self.block_count)
            mean = np.array([np.bincount(self.block, speed * column, self.block_count) / denominator
                             for column in predictors.T])
            covariance = np.empty((len(params), len(params)))
            for i, j in np.ndindex(covariance.shape):
                second = np.bincount(self.block, speed * cross[:, i, j], self.block_count)
                covariance[i, j] = total @ (second / denominator - mean[i] * mean[j])
            rhs = observed - mean @ total
            step = np.linalg.lstsq(covariance + 1e-6 * np.eye(len(params)), rhs, rcond=None)[0]
            step = np.clip(step, -0.5, 0.5)
            params += step
            if np.max(np.abs(step)) < 1e-5:
                return np.clip(params, -5, 5), bool(np.max(np.abs(params)) <= 5)
        return np.clip(params, -5, 5), False


def fixed_scores(files, blocks, coefficient):
    weight = np.exp(np.clip(np.concatenate([item[3][:, 1] for item in files]) * coefficient, -20, 20))
    near = np.concatenate([item[3][:, 0] for item in files])
    means = np.bincount(blocks, weight * near) / np.bincount(blocks, weight)
    residual = near - means[blocks]
    answers = np.concatenate([item[4] for item in files], axis=1)
    baseline, restored, overlap, all_added = answers @ residual
    increments = []
    position = 0
    for _, _, _, features, _, candidates in files:
        size = len(features)
        for match in candidates:
            increments.append(float(vector(size, [match]) @ residual[position:position + size]))
        position += size
    maximum_relief = sum(max(0, number) for number in increments)
    return {"farther_coefficient": coefficient, "baseline": baseline, "restored": restored,
            "overlap": overlap, "all_added": all_added, "maximum_relief": maximum_relief,
            "upper": baseline + maximum_relief}


def compare(files, replay=False):
    strata = {}
    week_keys = {(item[0], item[1] // 7) for item in files}
    weeks = {key: i for i, key in enumerate(sorted(week_keys, key=str))}
    blocks, calendar = [], []
    for recorder, day, longer, predictors, _, _ in files:
        block = strata.setdefault((recorder, day, longer), len(strata))
        week = weeks[recorder, day // 7]
        blocks.extend([block] * len(predictors))
        calendar.extend([week] * len(predictors))
    blocks, calendar = np.array(blocks), np.array(calendar)
    responses = np.concatenate([item[4] for item in files], axis=1)
    fit = Fit(blocks, calendar, np.concatenate([item[3] for item in files]), responses)
    full = np.ones(fit.weeks)
    pairs = [fit.solve(i, full) for i in range(len(responses))]
    point = np.array([pair[0][0] for pair in pairs])
    if replay and f"{np.exp(point[0]):.2f}" != "0.60":
        raise ValueError(f"Published baseline did not replay: {np.exp(point[0]):.9f}")
    farther, converged = fit.solve(0, full, farther_only=True)
    if not converged:
        raise RuntimeError("The fixed-reference farther-only fit did not converge")

    # Identical answer arrays share one fit in every paired draw.
    representatives = [next(j for j in range(i + 1) if np.array_equal(responses[i], responses[j]))
                       for i in range(len(responses))]
    rng = np.random.default_rng(0)
    samples, failures = [], np.zeros(len(responses), dtype=int)
    for weights in rng.multinomial(fit.weeks, np.full(fit.weeks, 1 / fit.weeks), size=2000):
        results = {i: fit.solve(i, weights) for i in sorted(set(representatives))}
        sampled = [results[i] for i in representatives]
        failures += [not success for _, success in sampled]
        if all(success for _, success in sampled):
            samples.append([params[0] for params, _ in sampled])
    intervals = np.array(samples)
    if not len(intervals):
        raise RuntimeError("All paired draws failed")
    return {"strata": len(strata), "weeks": fit.weeks, "factor": list(np.exp(point)),
            "credits": list(responses.sum(axis=1)),
            "factor_interval": np.exp(np.quantile(intervals, [0.025, 0.975], axis=0)).T.tolist(),
            "log_change": list(point - point[0]),
            "log_change_interval": np.quantile(intervals - intervals[:, :1], [0.025, 0.975], axis=0).T.tolist(),
            "point_converged": [success for _, success in pairs],
            "nonconvergent_draws_by_variant": failures.tolist(), "paired_draws_used": len(samples),
            "fixed_score": fixed_scores(files, blocks, farther[0])}


if __name__ == "__main__":
    files, counts = load()
    totals = {key: sum(counter[key] for counter in counts.values())
              for key in sorted(set().union(*(counter.keys() for counter in counts.values())))}
    result = {"counts": {**dict(sorted(counts.items())), "all": totals},
              "all_deployments": compare(files, replay=True),
              "without_georges2024": compare([item for item in files if item[0] != "georges2024"])}
    print(json.dumps(result, indent=2, sort_keys=True))
