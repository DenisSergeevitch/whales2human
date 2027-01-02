"""T-3014 frozen forecast on link-only S160W minute annotations."""

import os

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from math import inf, isfinite
from pathlib import Path

import numpy as np
import rdata


DIGEST = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = (("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b"))
LABELS = ("P", "D", "T", "N")


@dataclass(frozen=True)
class Row:
    locator: int
    time: int
    depth: float
    stroke: float
    buzz: float
    baseline: bool
    session: bool


@dataclass(frozen=True)
class Case:
    group: str
    sender: str
    receiver: str
    cue_row: int
    issue_row: int
    time: int
    cue: int
    features: tuple
    label: str
    lead: str


def load(path):
    if sha256(Path(path).read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S160W input digest")
    data = rdata.read_rda(path)
    table = data["mtab"]
    names = {tag for pair in PAIRS for tag in pair}
    flags = data["fitBool_baseline"].astype(float)
    fields = ["datetime", "depth_first", "fluken", "BUZZ_pres", "TS", "NS", "SEL_max_incr"]
    numeric = table[fields].to_numpy(dtype=float, na_value=np.nan)
    tags = defaultdict(list)
    for i, name in enumerate(table.ind):
        tag = str(name).removeprefix("sw19_")
        if tag in names:
            time, depth, stroke, buzz, ts, ns, sel = numeric[i]
            tags[tag].append(Row(i + 1, round(time), depth, stroke, buzz,
                                 flags[i] == 1 and ts == 0, ns == 1 or sel > 0))
    for tag in names:
        tags[tag].sort(key=lambda row: row.time)
        times = [row.time for row in tags[tag]]
        if not times or len(times) != len(set(times)):
            raise ValueError(f"Empty record or duplicate rounded timestamps for {tag}")
    return tags


def minute(row):
    return row.baseline and isfinite(row.stroke) and row.stroke >= 0 and row.buzz in (0, 1)


def history(rows, i, stop):
    window = rows[i-5:i+1] if i >= 5 else ()
    if not window:
        return None
    boundary = window[-1]
    if (boundary.time >= stop or not boundary.baseline
            or any(not isfinite(row.depth) for row in window)
            or any(right.time - left.time != 60 for left, right in zip(window, window[1:]))
            or not all(map(minute, window[:-1]))):
        return None
    return window


def receiver_floor(window):
    if window is None or window[-1].depth < 100:
        return None
    early, late = (row.stroke for row in window[-3:-1])
    return early if 0 < early <= late else None


def issue(a, b, j, i, stop):
    bw = history(b, i, stop)
    if bw is None:
        return "B history"
    floor = receiver_floor(bw)
    if floor is None:
        return "B depth or strokes"
    aw = history(a, j, stop)
    lag = b[i].time - a[j].time if j >= 0 else inf
    if aw is None or not 30 <= lag < 90:
        return "A alignment or history"
    if aw[-1].depth < 100 or any(row.buzz for row in aw[-4:-2]):
        return "A depth or recent starts"
    features = (
        *(row.stroke for row in bw[:-1]), *(row.stroke for row in aw[:-1]),
        *(row.buzz for row in bw[:-1]), *(row.buzz for row in aw[:-2]),
        bw[-1].depth, aw[-1].depth,
        *(right.depth - left.depth for left, right in zip(bw, bw[1:])),
        *(right.depth - left.depth for left, right in zip(aw, aw[1:])),
        aw[-1].depth - bw[-1].depth, lag,
    )
    return int(aw[-2].buzz), floor, features


def event(a, b, floor):
    for row in (a, b):
        pursuit, drop = row.buzz == 1, row.stroke < floor
        if pursuit and drop:
            return "T"
        if pursuit:
            return "P"
        if drop:
            return "D"
    return "N"


def observed(rows, i, stop, floor):
    if (i < 0 or i + 1 >= len(rows) or rows[i].time + 120 > stop
            or rows[i+1].time - rows[i].time != 60
            or not all(map(minute, rows[i:i+2]))):
        return ""
    return event(rows[i], rows[i+1], floor)


def select(tags, offset, check_cutoff=False, pairs=PAIRS):
    cases, counts = [], {}
    for first, second in pairs:
        group = first[:3]
        counts[group] = Counter()
        left = [replace(row, time=row.time + offset) for row in tags[first]]
        right = tags[second]
        stop = min((row.time for rows in (left, right) for row in rows if row.session), default=inf)
        for sender, receiver, a, b in ((first, second, left, right), (second, first, right, left)):
            at, bt = [row.time for row in a], [row.time for row in b]
            for i, t in enumerate(bt):
                j = bisect_right(at, t - 30) - 1
                decision = issue(a, b, j, i, stop)
                if isinstance(decision, str):
                    counts[group][decision] += 1
                    continue
                cue, floor, features = decision
                if check_cutoff:
                    hidden_a = a[:j] + [replace(a[j], stroke=99, buzz=1)]
                    hidden_b = b[:i] + [replace(b[i], stroke=99, buzz=1)]
                    if issue(hidden_a, hidden_b, j, i, stop) != decision:
                        raise AssertionError("Decision changed after hiding later fields")
                label = observed(b, i, stop, floor)
                # A cue bin begins at u−60, so the earlier B outcome must start by u−180.
                lead_index = bisect_right(bt, at[j] - 180) - 1
                lead_floor = receiver_floor(history(b, lead_index, stop))
                lead = observed(b, lead_index, stop, lead_floor) if lead_floor is not None else ""
                counts[group]["scored" if label else f"follow-up missing X={cue}"] += 1
                cases.append(Case(group, sender, receiver, a[j-1].locator, b[i].locator,
                                  t, cue, features, label, lead))
    return cases, counts


def order(case):
    return case.receiver, case.time, case.issue_row


def forecast(cases, training=None, pairs=PAIRS):
    if training is None:
        training = cases
    banks = {first[:3]: [] for first, _ in pairs}
    for item in sorted(training, key=order):
        if item.label:
            banks[item.group].append(item)
    groups = {name: np.array([case.features for case in rows]) for name, rows in banks.items()}
    encoded = {name: np.array([LABELS.index(case.label) for case in rows])
               for name, rows in banks.items()}
    cues = {name: np.array([case.cue for case in rows]) for name, rows in banks.items()}
    predictions = {}
    for holdout in banks:
        learning = [name for name in banks if name != holdout]
        if any(not banks[name] for name in learning):
            continue
        matrix = np.concatenate([groups[name] for name in learning])
        center, scale = matrix.mean(axis=0), matrix.std(axis=0)
        scale[scale == 0] = 1
        standardized = {name: (groups[name] - center) / scale for name in learning}
        for item in cases:
            if item.group != holdout:
                continue
            base, expected_cue = np.zeros(4), 0.0
            target = (np.asarray(item.features) - center) / scale
            for name in learning:
                distance = np.sum((standardized[name] - target) ** 2, axis=1)
                near = np.argsort(distance, kind="stable")[:40]
                base += (np.bincount(encoded[name][near], minlength=4) + 0.5) / (len(near) + 2)
                expected_cue += (cues[name][near].sum() + 0.5) / (len(near) + 1)
            base /= len(learning)
            residual = item.cue - expected_cue / len(learning)
            updated = update(base, residual)
            predictions[item] = (base, updated, residual)
    return predictions


def update(base, residual):
    relative = np.power(1.25, np.stack((residual, -residual,
                                        np.zeros_like(residual), np.zeros_like(residual)), axis=-1))
    updated = base * relative
    return updated / updated.sum(axis=-1, keepdims=True)


def contrast(cases, field):
    scores = []
    ranks = {"P": 1, "D": -1, "T": 0, "N": 0}
    for cue in (1, 0):
        scores.append([ranks[getattr(item, field)] for item in cases if item.cue == cue])
    if all(scores):
        return float(np.mean(scores[0]) - np.mean(scores[1]))
    return None


def group_metrics(cases, predictions, pairs=PAIRS):
    results = {}
    for first, _ in pairs:
        group = first[:3]
        rows = [item for item in cases if item.group == group and item.label]
        encoding = [LABELS.index(item.label) for item in rows]
        lead = [item for item in rows if item.lead]
        eligible = [item for item in rows if item in predictions]
        metrics = {
            "cells": [[sum(item.cue == cue and label == item.label for item in rows)
                       for label in LABELS] for cue in (0, 1)],
            "eligible_for_lead_by_cue": [sum(item.cue == cue for item in lead) for cue in (0, 1)],
            "raw_contrast": contrast(rows, "label"),
            "earlier_contrast": contrast(lead, "lead"),
            "later_on_earlier_subset": contrast(lead, "label"),
        }
        if rows and len(eligible) == len(rows):
            base = np.array([predictions[item][0] for item in rows])
            updated = np.array([predictions[item][1] for item in rows])
            idx = np.arange(len(rows)), encoding
            base_loss = float(np.mean(-np.log(base[idx])))
            updated_loss = float(np.mean(-np.log(updated[idx])))
            metrics.update(C=base_loss, F=updated_loss, saving=base_loss-updated_loss,
                           increased_loss=int(np.count_nonzero(updated[idx] < base[idx])),
                           decreased_loss=int(np.count_nonzero(updated[idx] > base[idx])))
        results[group] = metrics
    return results


def aggregate(group_results, key):
    values = [metrics[key] for metrics in group_results.values() if metrics.get(key) is not None]
    return float(np.mean(values)) if values else None


def decoys(cases, predictions, observed_saving):
    rows = sorted((item for item in cases if item.label and item in predictions), key=order)
    if observed_saving is None or not rows:
        return None
    strata, groups = defaultdict(list), defaultdict(list)
    for i, item in enumerate(rows):
        strata[item.sender, item.receiver, item.time // 3600].append(i)
        groups[item.group].append(i)
    stratum_indices = [np.array(strata[key]) for key in sorted(strata)]
    base = np.array([predictions[item][0] for item in rows])
    residuals = np.array([predictions[item][2] for item in rows])
    ix = np.arange(len(rows)), [LABELS.index(item.label) for item in rows]
    log_base = np.log(base[ix])
    rng = np.random.default_rng(261218)
    wins = 0
    for _ in range(499):
        shifted = np.empty_like(residuals)
        for ids in stratum_indices:
            shifted[ids] = np.roll(residuals[ids], rng.integers(len(ids)))
        comparison = np.log(update(base, shifted)[ix]) - log_base
        mean = np.mean([comparison[ids].mean() for ids in groups.values()])
        wins += mean >= observed_saving
    return dict(as_good=int(wins), draws=499, upper_tail=(1+int(wins))/500)


def write_cases(path, cases, predictions):
    fields = ["group", "sender", "receiver", "cue_row", "issue_row", "cue", "label", "lead"]
    prob_fields = [f"{model}_{label}" for model in ("C", "F") for label in LABELS]
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields + prob_fields + ["loss_increased"])
        for item in cases:
            row = [getattr(item, field) for field in fields]
            if item in predictions:
                base, updated, _ = predictions[item]
                row.extend([*base, *updated])
                if item.label:
                    observed_index = LABELS.index(item.label)
                    row.append(int(updated[observed_index] < base[observed_index]))
            writer.writerow(row)


def self_test():
    quiet = Row(1, 0, 150, 5, 0, True, False)
    pursuit = replace(quiet, buzz=1)
    drop = replace(quiet, stroke=4)
    both = replace(drop, buzz=1)
    assert event(pursuit, drop, 5) == "P"
    assert event(drop, pursuit, 5) == "D"
    assert event(both, quiet, 5) == "T"
    assert event(quiet, both, 5) == "T"
    assert event(quiet, quiet, 5) == "N"
    assert observed([pursuit, replace(drop, time=60)], 0, 120, 5) == "P"
    assert observed([pursuit, replace(drop, time=60)], 0, 119, 5) == ""
    assert observed([pursuit, replace(drop, time=61)], 0, 121, 5) == ""
    assert observed([replace(quiet, buzz=np.nan), replace(drop, time=60)], 0, 120, 5) == ""
    a = [replace(quiet, time=i*60) for i in range(6)]
    b = [replace(quiet, time=i*60+40) for i in range(6)]
    decision = issue(a, b, 5, 5, 500)
    assert not isinstance(decision, str)
    assert decision == issue(a[:-1] + [replace(a[-1], buzz=1, stroke=0)],
                             b[:-1] + [replace(b[-1], buzz=1, stroke=0)], 5, 5, 500)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?")
    parser.add_argument("--cases")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    self_test()
    if args.self_test:
        print("synthetic order, coverage and cutoff checks passed")
        return
    if not args.input:
        parser.error("the pinned S160W input is required")
    tags = load(args.input)
    cases, counts = select(tags, 0, check_cutoff=True)
    predictions = forecast(cases)
    primary = group_metrics(cases, predictions)
    saving = aggregate(primary, "saving")
    output = {
        "labels": LABELS, "exclusions": counts, "groups": primary,
        "C": aggregate(primary, "C"), "F": aggregate(primary, "F"), "saving": saving,
        "leave_one_out_saving": {
            omitted: aggregate({key: value for key, value in primary.items() if key != omitted}, "saving")
            for omitted in primary},
        "decoys": decoys(cases, predictions, saving), "clock": {},
    }
    for shift in (-20, 20):
        shifted_cases, shifted_exclusions = select(tags, shift)
        shifted = group_metrics(shifted_cases, forecast(shifted_cases, training=cases))
        output["clock"][shift] = dict(groups=shifted, exclusions=shifted_exclusions,
                                      saving=aggregate(shifted, "saving"))
    print(json.dumps(output, sort_keys=True, indent=2))
    if args.cases:
        write_cases(args.cases, cases, predictions)


if __name__ == "__main__":
    main()
