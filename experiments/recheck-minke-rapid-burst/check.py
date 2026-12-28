"""Independently audit accepted rows, feature clocks and held-out forecasts."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from math import cos, dist, pi, sin
import os
from pathlib import Path
import random
from statistics import median

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.special import expit


DAY = 86400
DIGEST = "4e6d2568f28cdaa7708cff6d7f1b6209ede6aa2671ae12adbecbc0d1a1bab9f9"


def read_catalog(path):
    assert sha256(Path(path).read_bytes()).hexdigest() == DIGEST
    catalog = {}
    previous = float("inf")
    previous_oid = -1
    with open(path, encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            oid = int(row["oid"])
            assert previous_oid < oid
            t = datetime.fromisoformat(row["time_utc"]).replace(tzinfo=timezone.utc).timestamp()
            if t < previous or t - previous > 2400:
                catalog[oid] = []
                track = catalog[oid]
            position = ((float(row["lon"]) + 159.95) * 102.75,
                        (float(row["lat"]) - 22.55) * 110.75)
            track.append((t, position, oid))
            previous = t
            previous_oid = oid
    assert len(catalog) == 2162 and sum(map(len, catalog.values())) == 223727
    return catalog


def marked_times(track, left, right):
    index = bisect_left(track, (left,))
    endpoint = bisect_left(track, (right,))
    return [point[0] for point in track[index:endpoint]]


def rebuild(row, catalog, event_times, events, wide):
    receiver, sender = catalog[row["receiver"]], catalog[row["sender"]]
    cutoff = row["decision"]
    receiver_index = bisect_left(receiver, (cutoff,))
    sender_index = bisect_left(sender, (cutoff,))
    history = receiver[receiver_index - 5:receiver_index]
    assert len(history) == 5 and history[-1][2] == row["last"]
    corrupted = receiver[:receiver_index] + [(cutoff, (0, 0), -1), (cutoff + 22, (0, 0), -2)]
    assert corrupted[bisect_left(corrupted, (cutoff,)) - 5:bisect_left(corrupted, (cutoff,))] == history
    gaps = [b[0] - a[0] for a, b in zip(history, history[1:])]
    period = median(gaps)
    jitter = median(abs(gap - period) for gap in gaps) / period
    assert all(.75 * period <= gap <= 1.25 * period for gap in gaps)
    assert 180 <= period <= 660 and jitter <= .12
    own_age = (cutoff - history[-1][0]) / period
    position, previous = history[-1][1], history[-2][1]
    assert sender_index >= 2 or wide
    age = cutoff - sender[sender_index - 1][0] if sender_index else None
    gap = sender[sender_index - 1][0] - sender[sender_index - 2][0] if sender_index >= 2 else None
    separation = dist(position, sender[sender_index - 1][1]) if sender_index else None
    trend = separation - dist(previous, sender[sender_index - 2][1]) if sender_index >= 2 else None
    sender_count = len(marked_times(sender, cutoff - 320, cutoff))
    left, right = bisect_left(event_times, cutoff - 660), bisect_left(event_times, cutoff)
    latest = {}
    for _, key, location in events[left:right]:
        if key not in (row["receiver"], row["sender"]):
            latest[key] = location
    nearby = sum(dist(position, point) <= 45 for point in latest.values())
    angle = pi * (cutoff % DAY) / (DAY / 2)
    vector = [own_age, own_age ** 2, period / 660, jitter, (gaps[-1] - gaps[0]) / period,
              (age or 0) / 660, (gap or 0) / 660, sender_count / 7,
              (separation or 0) / 45, (trend or 0) / 45,
              250 * dist(position, previous) / gaps[-1], nearby / 10, sin(angle), cos(angle)]
    if wide:
        assert 10 <= history[-1][0] + period - row["arrival"] < 30
        vector += [int(value is None) for value in (age, gap, trend, separation)]
        count = len(marked_times(receiver, row["arrival"] + 10, row["arrival"] + 30))
        outcomes = [int(count > 0), count]
    else:
        assert 0 < age <= 660 and 180 <= gap <= 660 and 10 <= separation <= 45
        assert sender_count <= 7 and len(marked_times(receiver, cutoff - 320, cutoff)) <= 7
        assert abs((row["arrival"] - cutoff) - separation / 1.5) < 2e-7
        outcomes = []
        for arrival in [row["arrival"], *row["bounds"]]:
            times = marked_times(receiver, arrival, arrival + 120)
            rapid = any(0 < b - a <= 60 for a, b in zip(times, times[1:]))
            pre = marked_times(receiver, cutoff, arrival)
            post = marked_times(receiver, arrival, 2 * arrival - cutoff)
            outcomes.extend([int(rapid), int(bool(pre)), int(bool(post))])
    assert np.allclose(vector, row["features"], rtol=1e-12, atol=1e-12)
    assert row["outcomes"] == outcomes
    return vector


def refit(matrix, labels, weights):
    penalty = np.diag([0] + [.01] * (matrix.shape[1] - 1))
    coeff = np.zeros(matrix.shape[1])
    for _ in range(50):
        fitted = expit(matrix @ coeff)
        curvature = weights * fitted * (1 - fitted)
        gradient = matrix.T @ (weights * (fitted - labels)) + penalty @ coeff
        if max(abs(gradient)) < 1e-11:
            return coeff
        hessian = matrix.T @ (curvature[:, None] * matrix) + penalty
        coeff -= np.linalg.solve(hessian, gradient)
    raise RuntimeError("Independent fit did not converge")


def verify(rows, catalog, event_times, events, wide):
    assert len(rows) % 2 == 0
    for real, control in zip(rows[::2], rows[1::2]):
        assert real["pair"] == control["pair"]
        assert real["actual"] == 1 and control["actual"] == 0
        for key in ("receiver", "sender", "group"):
            assert real[key] == control[key]
        assert real["decision"] // DAY == control["decision"] // DAY
    day_links = set()
    for track in catalog.values():
        day_links.update(range(int(track[0][0] // DAY), int(track[-1][0] // DAY)))
    if not wide:
        for row in rows:
            day_links.update(range(int(row["decision"] // DAY), int((row["arrival"] + 120) // DAY)))
        for row in rows:
            day = int(row["decision"] // DAY)
            while day - 1 in day_links:
                day -= 1
            assert day == row["group"]
    vectors = np.array([rebuild(row, catalog, event_times, events, wide) for row in rows])
    positives = [sum(row["outcomes"][0] for row in rows[arm::2]) for arm in (0, 1)]
    result = {"pairs": len(rows) // 2, "positives": positives, "features_rebuilt": len(rows)}
    if wide:
        result["marks"] = [sum(row["outcomes"][1] for row in rows[arm::2]) for arm in (0, 1)]
        assert result["pairs"] == 3137 and result["marks"] == [443, 666]
    if not rows or "heldout" not in rows[0]:
        return result
    group = np.array([row["group"] for row in rows])
    ordered = sorted(set(group))
    fold = np.array([dict(zip(ordered, np.arange(len(ordered)) % 5))[g] for g in group])
    labels = np.array([row["outcomes"][0] for row in rows])
    cue = np.array([row["actual"] for row in rows])
    baseline = np.column_stack((np.ones(len(rows)), vectors))
    augmented = np.column_stack((baseline, cue, cue * vectors[:, 0]))
    independently = np.empty((len(rows), 2))
    for number, model in enumerate((baseline, augmented)):
        for holdout in set(fold):
            testing = fold == holdout
            training = ~testing
            totals = Counter(group[training])
            w = np.array([1 / (len(totals) * totals[g]) for g in group[training]])
            independently[testing, number] = expit(
                model[testing] @ refit(model[training], labels[training], w)
            )
    saved = np.array([row["heldout"] for row in rows])
    error = np.max(np.abs(saved - independently))
    assert error < 0.00003, error
    for row, estimates in zip(rows, saved):
        target = row["outcomes"][0]
        assert row["miss"] == [int(p >= .5) != target for p in estimates]
        assert row["worsened"] == ((estimates[1] - target) ** 2 > (estimates[0] - target) ** 2)
    residuals = (independently - labels[:, None]) ** 2
    group_losses = np.array([residuals[group == key].mean(axis=0) for key in ordered])
    effect = group_losses[:, 0] - group_losses[:, 1]
    rng = random.Random(2687)
    boot = [np.mean(rng.choices(effect, k=len(effect))) for _ in range(10000)]
    result.update({
        "groups": len(ordered), "max_probability_difference": float(error),
        "brier": group_losses.mean(axis=0).tolist(),
        "gain": [float(effect.mean()), *np.percentile(boot, [2.5, 97.5]).tolist()],
        "misses": np.sum([row["miss"] for row in rows], axis=0).tolist(),
    })
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table")
    parser.add_argument("private_cases")
    options = parser.parse_args()
    catalog = read_catalog(options.table)
    events = sorted((t, key, point) for key, rows in catalog.items() for t, point, _ in rows)
    event_times = [event[0] for event in events]
    with open(options.private_cases, encoding="utf-8") as file:
        cases = json.load(file)
    print(json.dumps({name: verify(rows, catalog, event_times, events, name == "early")
                      for name, rows in cases.items()}, indent=2))
