"""Replay the external-prefix surfacing forecast on pinned, already used inputs."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import os
from pathlib import Path
import sys

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from s06 import END, FAULTS

DATES = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090b": "2015-03-31", "sw100b": "2015-04-10", "sw103a": "2016-04-12",
}
DOMINANT = "2015-03-02"


def checked_inputs(retag, folder):
    pins = (Path(__file__).with_name("inputs.sha256")).read_text().splitlines()
    files = {}
    for line in pins:
        expected, name = line.split()
        path = retag if name == "retag.csv" else folder / name
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise ValueError(f"Digest mismatch for {name}")
        if name != "retag.csv":
            files["sw" + name[5:9]] = path
    if files.keys() != DATES.keys():
        raise ValueError("Manifest does not match the frozen date list")
    return files


def decimal(value):
    try:
        number = Decimal(value)
    except (InvalidOperation, TypeError):
        return None
    return number if number.is_finite() else None


@dataclass(frozen=True)
class Mark:
    row: int
    focal: Decimal | None
    count: int
    clicks: tuple


def read_marks(path):
    marks = defaultdict(list)
    invalid = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, item in enumerate(csv.DictReader(stream), 2):
            tag = item["Tag"]
            if tag not in DATES:
                continue
            start, focal, count = map(decimal, (item["TsTo"], item["Focal"], item["nClicks"]))
            if start is None:
                invalid[tag] += int(focal == 0)
                continue
            n = int(count) if count is not None and count == int(count) else 0
            clicks = [start]
            for index in range(1, min(n, 41)):
                gap = decimal(item[f"ICI{index}"])
                if gap is None or gap <= 0:
                    break
                clicks.append(clicks[-1] + gap)
            marks[tag].append(Mark(row, focal, n, tuple(clicks)))
    return marks, invalid


class Pressure:
    def __init__(self, path):
        raw = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
        rate = float(raw["fs"])
        if not math.isfinite(rate) or rate <= 0:
            raise ValueError(f"Invalid pressure sampling rate in {path.name}")
        self.rate = Decimal(str(rate))
        key = path.name.split("prh")[0]
        values = np.asarray(raw["p"], dtype=float)
        if values.ndim != 1:
            raise ValueError(f"Invalid pressure array in {path.name}")
        self.faults = tuple((Decimal(str(a)) - 1, Decimal(str(b)) + 1)
                            for a, b in FAULTS.get(key, ()))
        if key in END:
            values = values[:self.ceil(Decimal(END[key] - 30))]
        windows = np.lib.stride_tricks.sliding_window_view(values, 5)
        smoothed = np.median(windows, axis=1)
        smoothed[~np.isfinite(windows).all(axis=1)] = np.nan
        self.depth = np.concatenate((np.full(4, np.nan), smoothed))
        self.missing = np.concatenate(([0], np.cumsum(~np.isfinite(self.depth))))
        self.surface = np.flatnonzero(self.depth <= 1)

    def floor(self, t):
        return math.floor(t * self.rate)

    def ceil(self, t):
        return math.ceil(t * self.rate)

    def covered(self, start, end):
        return 0 <= start <= end < len(self.depth) and self.missing[end + 1] == self.missing[start]

    def history(self, t):
        start, current = self.floor(t - 120), self.floor(t)
        if any(a <= t and b >= Decimal(start - 4) / self.rate for a, b in self.faults):
            return "history-fault", None
        if not self.covered(start, current):
            return "history-coverage", None
        observed = self.depth[current]
        if not 3 <= observed <= 40:
            return "depth", None
        five = self.floor(t - 5)
        last_surface = np.searchsorted(self.surface, current, side="right") - 1
        age = 120.0
        if last_surface >= 0:
            previous = self.surface[last_surface]
            if previous >= five:
                return "previous-surface", None
            age = min(120.0, float(t - Decimal(int(previous)) / self.rate))
        return None, (observed, (observed - self.depth[five]) / 5,
                      (self.depth[five] - self.depth[self.floor(t - 10)]) / 5,
                      math.log1p(age))

    def target(self, t):
        end = t + 30
        if any(a <= end and b > t for a, b in self.faults):
            return None
        left, right = self.floor(t) + 1, self.floor(end)
        if self.ceil(end) >= len(self.depth) or not self.covered(left, right):
            return None
        surface = np.searchsorted(self.surface, left)
        return int(surface < len(self.surface) and self.surface[surface] <= right)


@dataclass(frozen=True)
class Issue:
    row: int
    time: Decimal
    compressed: int
    features: tuple


def issue_forecasts(marks, pressure, *, guard=False, invalid=0):
    counts = Counter({"invalid": invalid})
    starts = sorted(mark.clicks[0] for mark in marks)
    own_starts = sorted(mark.clicks[0] for mark in marks if mark.focal == 1)
    all_clicks = sorted((time, mark.row) for mark in marks for time in mark.clicks)
    candidates = []
    for mark in marks:
        if mark.focal != 0:
            continue
        if mark.count < 5 or len(mark.clicks) < 5:
            counts["invalid"] += 1
        else:
            candidates.append(mark)
    issued = []
    for mark in sorted(candidates, key=lambda item: (item.clicks[4], item.row)):
        start, _, middle, _, time = mark.clicks[:5]
        left = bisect_left(all_clicks, (start, -1))
        right = bisect_right(all_clicks, (time, math.inf))
        if any(other != mark.row for _, other in all_clicks[left:right]):
            counts["conflict"] += 1
            continue
        reason, history = pressure.history(time)
        if reason:
            counts[reason] += 1
            continue
        if guard:
            first = pressure.floor(start)
            early = pressure.floor(start - 5)
            if (not pressure.covered(early, first) or
                    pressure.depth[first] - pressure.depth[early] <= -0.5 or
                    history[1] <= -0.1):
                counts["climb-guard"] += 1
                continue
        if issued and time - issued[-1].time < 30:
            counts["spacing"] += 1
            continue
        activity = [bisect_left(stream, start) - bisect_left(stream, start - 30)
                    for stream in (own_starts, starts)]
        features = (*history, *map(math.log1p, activity), math.log(float(time - start)))
        issued.append(Issue(mark.row, time, int(time - middle < middle - start), features))
    counts["issued"] = len(issued)
    return issued, counts


def check_cutoff(marks, pressure, issued):
    """Keep the boundary click and alter only information strictly after issuance."""
    if not issued:
        return 0
    cutoff = issued[len(issued) // 2].time
    changed = [
        Mark(m.row, m.focal, m.count, tuple(c for c in m.clicks if c <= cutoff))
        for m in marks if m.clicks[0] <= cutoff
    ]
    boundary = pressure.floor(cutoff)
    altered = object.__new__(Pressure)
    altered.__dict__.update(pressure.__dict__)
    altered.depth = pressure.depth.copy()
    altered.depth[boundary + 1:] = -1000
    altered.missing = np.concatenate(([0], np.cumsum(~np.isfinite(altered.depth))))
    altered.surface = np.flatnonzero(altered.depth <= 1)
    recomputed, _ = issue_forecasts(changed, altered)
    before = [window for window in issued if window.time <= cutoff]
    if recomputed != before:
        raise ValueError("Future marks or pressure changed an issued forecast")
    return len(before)


def constant(train_labels, train_dates):
    dates = set(train_dates)
    means = [np.mean(train_labels[train_dates == date]) for date in sorted(dates)]
    return (sum(means) + 0.5) / (len(dates) + 1)


def probabilities(train, target, labels, weights, reference):
    if np.all(labels == labels[0]):
        return np.full(len(target), reference), 0.0
    center = np.average(train, axis=0, weights=weights)
    scale = np.sqrt(np.average((train - center) ** 2, axis=0, weights=weights))
    scale[np.ptp(train, axis=0) == 0] = 1
    design = np.column_stack((np.ones(len(train)), (train - center) / scale))

    def objective(coef):
        logit = design @ coef
        loss = weights @ (np.logaddexp(0, logit) - labels * logit) + 0.05 * np.sum(coef[1:] ** 2)
        gradient = design.T @ (weights * (expit(logit) - labels))
        gradient[1:] += 0.1 * coef[1:]
        return loss, gradient

    fit = minimize(objective, np.zeros(design.shape[1]), jac=True, method="BFGS",
                   options={"gtol": 1e-10})
    if np.max(np.abs(objective(fit.x)[1])) > 1e-7:
        raise RuntimeError(f"Logistic fit did not converge: {fit.message}")
    values = fit.x[0] + ((target - center) / scale) @ fit.x[1:]
    return expit(values), float(fit.x[-1])


def evaluate(rows, *, shift=0):
    dates = np.asarray([date for date, _, _ in rows])
    unique = sorted(set(dates))
    y = np.asarray([target for _, _, target in rows])
    base = np.asarray([case.features for _, case, _ in rows])
    shapes = np.asarray([case.compressed for _, case, _ in rows])
    if len(unique) < 2:
        return {}, [], False
    cue = shapes.copy()
    for date in unique:
        chosen = dates == date
        cue[chosen] = np.roll(cue[chosen], shift)
    augmented = np.column_stack((base, cue))
    results = {}
    forecasts = []
    for date in unique:
        test = dates == date
        train = ~test
        ref = constant(y[train], dates[train])
        weights = np.asarray([1 / np.sum(dates == day) for day in dates[train]])
        weights /= weights.sum()
        p0, _ = probabilities(base[train], base[test], y[train], weights, ref)
        p1, coef = probabilities(augmented[train], augmented[test], y[train], weights, ref)
        actual = y[test]
        losses = [float(np.mean((p - actual) ** 2)) for p in (ref, p0, p1)]
        compressed = int(sum(shapes[test]))
        results[date] = {
            "count": int(sum(test)), "compressed": compressed, "visits": int(sum(actual)),
            "compressed_visits": int(shapes[test] @ actual),
            "constant": losses[0], "baseline": losses[1], "shape": losses[2],
            "gain": losses[1] - losses[2], "coefficient": coef,
            "observed": float(np.mean(actual)), "baseline_mean": float(np.mean(p0)),
            "shape_mean": float(np.mean(p1)), "constant_mean": ref,
        }
        selected = (row for row in rows if row[0] == date)
        forecasts.extend((row[1].row, int(target), float(p), float(q))
                         for row, target, p, q in zip(selected, actual, p0, p1))
    return results, forecasts, bool(np.any(cue != shapes))


def support(metrics):
    return sorted(day for day, result in metrics.items()
                  if min(result["compressed"], result["count"] - result["compressed"]) >= 3
                  and 0 < result["visits"] < result["count"])


def mean(metrics, dates, field):
    return float(np.mean([metrics[date][field] for date in dates])) if dates else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("tags", type=Path)
    parser.add_argument("--cases", type=Path, help="Write private source-row locators and forecasts")
    args = parser.parse_args()
    sources = checked_inputs(args.retag, args.tags)
    annotations, invalid = read_marks(args.retag)
    data, guarded = [], []
    flow = {}
    invariance = 0
    for tag, day in DATES.items():
        pressure = Pressure(sources[tag])
        for guard, destination in ((False, data), (True, guarded)):
            issues, counts = issue_forecasts(annotations[tag], pressure, guard=guard, invalid=invalid[tag])
            for issue in issues:
                target = pressure.target(issue.time)
                if target is None:
                    counts[f"censored-{issue.compressed}"] += 1
                else:
                    destination.append((day, issue, target))
            if not guard:
                invariance += check_cutoff(annotations[tag], pressure, issues)
            flow[f"{day}{'/guard' if guard else ''}"] = dict(counts)
    metrics, predictions, _ = evaluate(data)
    dates = support(metrics)
    guarded_metrics, _, _ = evaluate(guarded)
    guarded_dates = support(guarded_metrics)
    deletions = {}
    for erased in sorted(set(dates) | {DOMINANT}):
        reduced, _, _ = evaluate([row for row in data if row[0] != erased])
        deletions[erased] = mean(reduced, sorted(set(dates) & reduced.keys()), "gain")
    primary = mean(metrics, dates, "gain")
    rotation = {"at_least_observed": 0, "unchanged": 0, "draws": 0}
    if primary is not None:
        for shift in range(1, 100):
            rotated, _, changed = evaluate(data, shift=shift)
            rotation["draws"] += 1
            rotation["unchanged"] += int(not changed)
            rotation["at_least_observed"] += int(mean(rotated, dates, "gain") >= primary - 1e-12)
    positive_gain = sum(metrics[date]["gain"] > 0 for date in dates)
    positive_slope = sum(metrics[date]["coefficient"] > 0 for date in dates)
    verdict = "inconclusive"
    if len(dates) >= 3:
        if (primary >= 0.002 and 3 * positive_gain >= 2 * len(dates) and
                3 * positive_slope >= 2 * len(dates) and
                (deletions[DOMINANT] or 0) > 0):
            verdict = "survived"
        elif primary <= 0 or sum(metrics[d]["coefficient"] < 0 for d in dates) * 2 > len(dates):
            verdict = "retire fitted update"
    record = {
        "flow": flow, "days": metrics, "support": dates, "gain": primary,
        "wide": {field: mean(metrics, sorted(metrics), field)
                 for field in ("constant", "baseline", "shape", "observed", "baseline_mean", "shape_mean")},
        "guard_days": guarded_metrics, "guard_support": guarded_dates,
        "guard_gain": mean(guarded_metrics, guarded_dates, "gain"), "delete": deletions,
        "rotation": rotation, "verdict": verdict, "cutoff_invariant_forecasts": invariance,
        "misses": [sum((item[index] >= 0.5) != bool(item[1]) for item in predictions)
                   for index in (2, 3)],
    }
    print(json.dumps(record, indent=2, sort_keys=True))
    if args.cases:
        with args.cases.open("w", encoding="utf-8", newline="") as stream:
            output = csv.writer(stream)
            output.writerow(("row", "visit", "baseline", "shape", "baseline_miss", "shape_miss"))
            for row, target, p, q in predictions:
                output.writerow((row, target, p, q, int((p >= 0.5) != bool(target)),
                                 int((q >= 0.5) != bool(target))))


if __name__ == "__main__":
    main()
