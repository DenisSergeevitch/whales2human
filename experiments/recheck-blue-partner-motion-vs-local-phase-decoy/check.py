"""Independently recount the motion forecast with direct sampling and a Newton fit."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.special import expit


FILES = {
    (14, "1Hzprh"): "083608e75c62bcdadd44cc3b69afde315947e743b5c36dd89687459b2a711618",
    (15, "1Hzprh"): "b4c84e3c2693e93e973a274e004e329dfc00f36d019849cf4ffa47ea88a8cef3",
    (14, "lunges"): "1f8cd07da6f16f99ce53b86ed7779284fbb94bf1a2bcf02f13d639f6b4682359",
    (15, "lunges"): "719ccac468d92efa34c5a643ec87a0c1dbd2d4bde04c62da5602beb99efb2918",
}
SECONDS_PER_BLOCK = 4 * 3600
TEST_OFFSETS = (0, -5, -2, 2, 5)


def from_mat(directory, number, field, variables):
    path = directory / f"Bm190916-TDR{number} {field}.mat"
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != FILES[number, field]:
            raise ValueError(f"Digest differs: {path.name}")
    return loadmat(path, variable_names=variables)


class Tag:
    def __init__(self, directory, number):
        data = from_mat(directory, number, "1Hzprh", ["DN", "p", "pitch", "roll"])
        t = data["DN"].flatten()
        valid = np.isfinite(t)
        raw = list(zip(*[data[field].flatten()[valid] for field in ("p", "pitch", "roll")]))
        times = np.rint((t[valid] - 719529) * 86400).astype(int)
        self.first, self.last = int(times.min()), int(times.max())
        occurrence = Counter(times)
        self.samples = {second: value for second, value in zip(times, raw) if occurrence[second] == 1}
        self.dives = {}
        last, start = math.nan, None
        for second in range(self.first, self.last + 1):
            depth = self.samples.get(second, (math.nan,))[0]
            if not (math.isfinite(depth) and depth > 15):
                start = None
            elif math.isfinite(last) and last <= 15:
                start = second
            if start is not None:
                self.dives[second] = start
            last = depth
        marks = from_mat(directory, number, "lunges", ["LungeDN"])["LungeDN"].flatten()
        self.marks = sorted({round((mark - 719529) * 86400000) for mark in marks
                             if math.isfinite(mark)})

    def prefix(self, time, use_marks):
        dive = self.dives.get(time)
        samples = [self.samples.get(i) for i in range(time - 10, time + 1)]
        if any(point is None or not all(map(math.isfinite, point)) for point in samples):
            return False, dive, None
        depth, pitch, roll = zip(*samples)
        change = [sum(abs((j - i + math.pi) % (2 * math.pi) - math.pi)
                      for i, j in zip(series, series[1:])) / 10 for series in (pitch, roll)]
        features = [depth[-1], (depth[-1] - depth[0]) / 10, time - dive if dive else 0]
        if use_marks:
            idx = bisect_left(self.marks, time * 1000)
            features.append(min(180, time - self.marks[idx - 1] / 1000) if idx else 180)
        pose = [math.sin(pitch[-1]), math.sin(roll[-1]), math.cos(pitch[-1]), math.cos(roll[-1])]
        descending = all(old <= new for old, new in zip(depth, depth[1:]))
        return True, dive, (features, change, pose, descending)

    def future(self, time, horizon):
        result = [self.samples.get(i, (math.nan,))[0] for i in range(time + 1, time + horizon + 1)]
        return result if all(map(math.isfinite, result)) else None

    def delay(self, time, future, pressure):
        if pressure:
            now = self.samples[time][0]
            for step, (old, new) in enumerate(zip([now] + future, future), 1):
                if old > 10 >= new:
                    return step
            return math.inf
        i = bisect_right(self.marks, time * 1000)
        return (self.marks[i] - time * 1000) / 1000 if i < len(self.marks) else math.inf


@dataclass
class Row:
    time: int
    block: int
    b_dive: int
    a_dive: int
    decoy: int
    label: int
    early: int
    opposed: bool
    contexts: tuple


def recount(b, a, shift, pressure):
    horizon = 30 if pressure else 20
    tolerances = [15, .5, 30] if pressure else [15, .5, 30, 30]
    t0 = max(a.first + shift, b.first)
    t1 = min(a.last + shift, b.last)
    windows = []
    kept = []
    history = deque()
    counts = dict(ticks=0, prefix=0, eligible=0, eligible_positive=0, eligible_early=0)
    for t in range(((t0 + 9) // 10) * 10, t1 + 1, 10):
        g, phase = divmod(t, SECONDS_PER_BLOCK)
        boundary = t - phase
        while history and (t - history[0][0] > 1800 or history[0][0] < boundary):
            history.popleft()
        counts["ticks"] += 1
        ok_b, dive_b, p_b = b.prefix(t, not pressure)
        ok_a, dive_a, p_a = a.prefix(t - shift, not pressure)
        if not ok_b or not ok_a:
            windows.append([t, "prefix_gap", None, None, None])
            continue
        if phase < 180 or phase + horizon >= SECONDS_PER_BLOCK:
            windows.append([t, "block_edge", None, None, None])
            continue
        if dive_b is None or dive_a is None or min(dive_b, dive_a + shift) < boundary:
            windows.append([t, "unknown_or_cross_block_dive", None, None, None])
            continue
        x_b, motion_b, pose_b, steady_b = p_b
        x_a, motion_a, _, _ = p_a
        if min(x_b[0], x_a[0]) <= (30 if pressure else 15):
            windows.append([t, "too_shallow", None, None, None])
            continue
        if pressure and not steady_b:
            windows.append([t, "already_ascending", None, None, None])
            continue
        counts["prefix"] += 1
        contextual = x_b + x_a
        future_b = b.future(t, horizon)
        future_a = a.future(t - shift, horizon)
        if future_b is None or future_a is None:
            history.append((t, dive_b, dive_a, contextual, motion_a))
            windows.append([t, "followup_gap", None, None, None])
            continue
        counts["eligible"] += 1
        delay = b.delay(t, future_b, pressure)
        positive = int(10 < delay <= horizon)
        early = int(delay <= 10)
        counts["eligible_positive"] += positive
        counts["eligible_early"] += early
        best = (math.inf, 0, None)
        for other, other_b, other_a, context, motion in history:
            if other_b == dive_b or other_a == dive_a or t - other < 60:
                continue
            errors = [abs(x - y) / limit for x, y, limit in zip(contextual, context, tolerances * 2)]
            if max(errors) <= 1:
                rank = (sum(v * v for v in errors), -other)
                if rank < best[:2]:
                    best = (*rank, motion)
        history.append((t, dive_b, dive_a, contextual, motion_a))
        if best[2] is None:
            windows.append([t, "no_decoy", None, positive, early])
        else:
            other = -best[1]
            windows.append([t, "matched", other, positive, early])
            base = contextual + pose_b + motion_b
            kept.append(Row(t, g, dive_b, dive_a + shift, other, positive, early,
                            x_b[1] * x_a[1] < 0, (base, base + motion_a, base + best[2])))
    return kept, windows, counts


def forecast(x, y, test):
    if len(set(y)) == 1:
        return np.repeat((sum(y) + .5) / (len(y) + 1), len(test))
    means = np.mean(x, axis=0)
    scale = np.std(x, axis=0)
    scale[scale == 0] = 1
    design = np.c_[np.ones(len(x)), (x - means) / scale]
    held = np.c_[np.ones(len(test)), (test - means) / scale]
    penalty = np.eye(design.shape[1]) * .01
    penalty[0, 0] = 0
    theta = np.zeros(design.shape[1])

    def loss(coef):
        z = design @ coef
        return (np.logaddexp(0, z) - y * z).mean() + (coef @ penalty @ coef) / 2

    for _ in range(100):
        prob = expit(design @ theta)
        gradient = design.T @ (prob - y) / len(y) + penalty @ theta
        if np.max(np.abs(gradient)) < 1e-10:
            return expit(held @ theta)
        weights = prob * (1 - prob)
        hessian = (design.T * weights) @ design / len(y) + penalty
        update = np.linalg.solve(hessian, gradient)
        scale = 1
        old = loss(theta)
        while loss(theta - scale * update) > old + 1e-14:
            scale /= 2
            if scale < 1e-8:
                raise ValueError("Newton line search failed")
        theta -= scale * update
    raise ValueError("Newton fit exceeded iteration limit")


def summarize(rows):
    blocks = {row.block for row in rows}
    probabilities = {}
    if len(blocks) >= 2:
        for group in sorted(blocks):
            train = [row for row in rows if row.block != group]
            test = [row for row in rows if row.block == group]
            parts = [forecast(np.array([r.contexts[j] for r in train]),
                              np.array([r.label for r in train]),
                              np.array([r.contexts[j] for r in test]))
                     for j in range(3)]
            probabilities.update(zip((r.time for r in test), np.column_stack(parts)))
    loss = defaultdict(list)
    group_loss = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row.time in probabilities:
            error = (probabilities[row.time] - row.label) ** 2
            loss[row.b_dive].append(error)
            group_loss[row.block][row.b_dive].append(error)
    decoys = Counter(row.decoy for row in rows)
    out = dict(matched=len(rows), positives=sum(row.label for row in rows),
               early=sum(row.early for row in rows), b_dives=len({row.b_dive for row in rows}),
               a_dives=len({row.a_dive for row in rows}), blocks=len(blocks),
               opposed=sum(int(row.opposed) for row in rows), decoys=len(decoys),
               max_decoy_reuse=max(decoys.values(), default=0),
               brier=mean_dives(loss), block_brier={str(g): mean_dives(v) for g, v in group_loss.items()})
    return out, probabilities


def mean_dives(loss):
    return np.mean([np.mean(errors, axis=0) for errors in loss.values()], axis=0).tolist() if loss else None


def compare(expected, actual, label):
    if isinstance(actual, dict):
        if expected.keys() != actual.keys():
            raise AssertionError(f"Keys differ: {label}")
        for key, value in actual.items():
            compare(expected[key], value, f"{label}.{key}")
    elif isinstance(actual, list):
        np.testing.assert_allclose(actual, expected, atol=3e-6, rtol=0, err_msg=label)
    elif actual != expected:
        raise AssertionError(f"Values differ: {label} {actual} vs {expected}")


def run(directory, case_file):
    b = Tag(directory, 14)
    a = Tag(directory, 15)
    reference = json.loads(case_file.read_text(encoding="utf-8")) if case_file else None
    for label, pressure in (("lunge", False), ("ascent", True)):
        trials = {shift: recount(b, a, shift, pressure) for shift in TEST_OFFSETS}
        shared = set.intersection(*(set(r.time for r in rows) for rows, _, _ in trials.values()))
        for shift, (rows, windows, counts) in trials.items():
            full, probabilities = summarize(rows)
            common, _ = summarize([r for r in rows if r.time in shared])
            if reference:
                expected = reference["results"][label]
                compare(expected["alignment"][str(shift)], {"full": full, "common": common, **counts},
                        f"{label}.{shift}")
                cases = reference["cases"][f"{label}:{shift}"]
                if cases["windows"] != windows:
                    mismatch = next((i for i, (x, y) in enumerate(zip(cases["windows"], windows))
                                     if x != y), "length")
                    raise AssertionError(f"Opportunity or decoy differs: {label} offset {shift}, index {mismatch}")
                recorded = cases.get("scores", [])
                if len(recorded) != len(probabilities):
                    raise AssertionError("Score count differs")
                for t, *pred in recorded:
                    np.testing.assert_allclose(probabilities[t], pred, atol=3e-6, rtol=0)
            print(label, shift, json.dumps({"full": full, "common": common, **counts}, allow_nan=False))
        if reference:
            normal = trials[0][0]
            for group in sorted({r.block for r in normal}):
                omitted, _ = summarize([r for r in normal if r.block != group])
                compare(reference["results"][label]["omission"][str(group)], omitted, label)
    if reference:
        print("Independent row, prediction, block and omission comparisons passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    run(args.input, args.cases)
