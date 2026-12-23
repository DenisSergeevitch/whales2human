"""Check the nominal --rows stream against a separate CSV scan and least-squares fit."""
import csv
import hashlib
import io
import sys
import zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np


def clock(label):
    hours, minutes, seconds = map(int, label.split(":"))
    return 1000 * (3600 * hours + 60 * minutes + seconds)


ORIGINS = {"sw05_199a": "11:05:47", "sw05_199b": "12:43:15", "sw05_199c": "14:57:12",
           "sw17_182a": "16:55:53", "sw17_182b": "17:17:16",
           "sw17_186a": "17:03:51", "sw17_186b": "23:08:58"}
SPANS = {"199": ("14:57:12", "26:13:15"), "182": ("17:17:16", "30:00:52"),
         "186": ("23:08:53", "35:46:32")}


def scan(archive, table):
    with archive.open(f"IsojunnoMiller_2018_{table}.csv") as stream:
        for row in csv.DictReader(io.TextIOWrapper(stream)):
            tag = row["ind"]
            if tag in ORIGINS:
                start = clock(ORIGINS[tag]) + round(Decimal(row["sfromtot"]) * 1000)
                yield tag, start, round(Decimal(row["duration"]) * 1000), row


def measurements(series, mark, history, total, limit):
    tag, start, stop, _ = mark
    rates, depths = [], []
    for time, rate, depth in series[tag]:
        if time < start:
            continue
        if time + 500 > min(stop, limit) or not np.isfinite(depth):
            break
        if (not depths and time - start >= 500) or (depths and time != previous + 500):
            break
        if len(depths) < history:
            if not np.isfinite(rate) or rate < 0:
                break
            rates.append(rate)
        depths.append(depth)
        previous = time
        if len(depths) == total:
            break
    return rates, depths


def contrast(values):
    if max(values) == min(values):
        return 0.0
    return np.sum(np.diff(values)**2) / (2 * len(values) * np.var(values))


def rebuild(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"):
        raise ValueError("Wrong ZIP")
    series = defaultdict(list)
    marks = defaultdict(list)
    with zipfile.ZipFile(path) as archive:
        for tag, time, width, row in scan(archive, "ltab"):
            if width == 500:
                rate, depth = (float(row[key]) if row[key] != "NA" else np.nan
                               for key in ("clickrate", "depth"))
                series[tag].append((time, rate, depth))
        for tag, time, width, row in scan(archive, "btab"):
            marks[tag[5:8]].append((tag, time, time + width, row[""]))
    for observations in series.values():
        observations.sort()
    for group, records in marks.items():
        earliest, latest = map(clock, SPANS[group])
        for recipient in records:
            tag, start, _, key = recipient
            if not earliest <= start <= latest:
                continue
            rates, depths = measurements(series, recipient, 5, 9, latest)
            candidates = sorted((other for other in records if other[0] != tag
                                 and max(earliest, start - 600000) <= other[1] <= start - 90000),
                                key=lambda other: -other[1])
            if len(depths) < 5 or not candidates:
                continue
            sender = candidates[0]
            if len(candidates) > 1 and candidates[1][1] == sender[1]:
                continue
            earlier, positions = measurements(series, sender, 8, 8, latest)
            if len(positions) < 8:
                continue
            first, second = np.diff(depths[:5:2])
            target = abs(np.diff(depths[::4], 2)[0]) / 2 if len(depths) == 9 else np.nan
            predictors = [depths[4], first, second, abs(first - second), abs(first + second),
                          *rates, contrast(rates), (start - sender[1]) / 1000, positions[-1],
                          (positions[-1] - positions[0]) / 3.5, abs(positions[-1] - depths[4]),
                          *sorted(earlier)]
            yield (key, sender[3]), tag, target, contrast(earlier), predictors


def solve(matrix, targets, train, test):
    center = matrix[train].mean(axis=0)
    scale = matrix[train].std(axis=0)
    varying = np.ptp(matrix[train], axis=0) > 0
    design = np.column_stack((np.ones(len(matrix)), (matrix - center)[:, varying] / scale[varying]))
    penalty = np.sqrt(20) * np.eye(design.shape[1])[1:]
    slopes = np.linalg.lstsq(np.vstack((design[train], penalty)),
                             np.append(targets[train], np.zeros(len(penalty))), rcond=None)[0]
    return np.maximum(0, design[test] @ slopes)


def main():
    keys, tags, targets, contrasts, predictors = map(np.array, zip(*rebuild(Path(sys.argv[1]))))
    observed = {}
    for line in sys.stdin:
        fields = line.split()
        if not fields:
            continue
        if fields[0] == "lost":
            pair, values = tuple(fields[1:3]), fields[4:6]
        elif fields[0].startswith("sw") and fields[1].startswith("sw"):
            pair, values = tuple(fields[:2]), fields[2:7]
        else:
            continue
        if pair in observed:
            raise ValueError(f"Repeated prediction {pair}")
        observed[pair] = list(map(float, values))

    for group in SPANS:
        test = np.array([group in tag for tag in tags])
        train = ~test & np.isfinite(targets)
        own = solve(predictors[:, :11], targets, train, test)
        context = solve(predictors, targets, train, test)
        delta = context * (contrasts[test] - contrasts[train].mean()) / 4
        adjusted = context + delta
        measured = np.isfinite(targets[test])
        for pair, target, baseline, reference, update, cue in zip(
                keys[test], targets[test], own, context, adjusted, contrasts[test], strict=True):
            expected = [target, baseline, reference, update, cue] if np.isfinite(target) else [reference, update]
            if tuple(pair) not in observed:
                raise ValueError(f"Missing prediction for {pair[0]} from {pair[1]}")
            np.testing.assert_allclose(observed.pop(tuple(pair)), expected, rtol=0, atol=1e-9)

        # Complete the square to bound the margin even when a target is unobserved.
        margin = 49 * delta**2 - 0.02 * np.minimum(0, context + 50 * delta)**2
        errors = np.column_stack((own, context, adjusted)) - targets[test, None]
        margin[measured] = (0.98 * errors[measured, 1]**2 - errors[measured, 2]**2)
        masks = [tags[test] == tag for tag in np.unique(tags[test])]
        losses = np.mean([np.mean(errors[mask & measured]**2, axis=0) for mask in masks], axis=0)
        print(group, "matched", measured.sum(), "lost", (~measured).sum(), "MSE", losses,
              "max margin", np.mean([margin[mask].mean() for mask in masks]))
    if observed:
        raise ValueError("Extra predictions in --rows stream")


if __name__ == "__main__":
    main()
