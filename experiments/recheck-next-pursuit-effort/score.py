"""Compare next-pursuit effort forecasts on the spent S101B groups."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
import math
import os
from pathlib import Path
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


GROUPS = {"sw05_199": "199", "sw17_182": "182", "sw17_186": "186"}
TAGS = {
    prefix + suffix: group
    for prefix, group in GROUPS.items()
    for suffix in ("abc" if group == "199" else "ab")
}
LIMIT = 600_000_000
ARCHIVE = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
MEMBER = "23bf8dd42abd08d3535e000504d25b77a7b0f4cd8f226d878baa098356c44c57"


def numeric(raw):
    return float(raw) if raw.strip() not in ("", "NA") else math.nan


def microseconds(raw):
    if not math.isfinite(numeric(raw)):
        return None
    return round(Decimal(raw) * 1_000_000)


def read_marks(path):
    if sha256(path.read_bytes()).hexdigest() != ARCHIVE:
        raise ValueError("Unexpected S101B ZIP digest")
    with ZipFile(path) as archive:
        table = archive.read("IsojunnoMiller_2018_btab.csv")
    if sha256(table).hexdigest() != MEMBER:
        raise ValueError("Unexpected btab digest")
    tags = {tag: [] for tag in TAGS}
    for index, row in enumerate(csv.DictReader(StringIO(table.decode("utf-8-sig"))), 1):
        if row["ind"] in tags:
            tags[row["ind"]].append((microseconds(row["sfromtot"]), index, row))
    return tags


def classified(row):
    return row["buzztype"].strip() not in ("", "NA")


def duration(mark):
    return microseconds(mark[2]["duration"])


def motion(row, span):
    effort, depth, speed, pitch = (
        numeric(row[key]) for key in ("odba_rms", "depth_mean", "vspeed_mean", "pitch_var")
    )
    if not all(map(math.isfinite, (effort, depth, speed, pitch))) or min(effort, pitch) < 0:
        return None
    return [math.log1p(effort), math.log(span / 1_000_000), depth, depth**2,
            speed, abs(speed), math.sqrt(pitch)]


def issue(previous, anchor, earlier, multiplicity):
    if previous is None:
        return "no_previous", None
    p_start, _, p_row = previous
    start, _, row = anchor
    if multiplicity[p_start] != 1 or multiplicity[start] != 1:
        return "history_start_tie", None
    p_span, span = duration(previous), duration(anchor)
    if not p_span or p_span < 0 or not span or span < 0:
        return "history_duration", None
    gap = start - p_start - p_span
    if not 0 < gap <= LIMIT:
        return "history_gap", None
    for mark in earlier:
        old_span = duration(mark)
        if old_span is None or old_span <= 0 or mark[0] + old_span > p_start:
            return "earlier_overlap_unknown", None
    if not (classified(p_row) and classified(row)):
        return "history_class", None
    p_motion, a_motion = motion(p_row, p_span), motion(row, span)
    p_rate, a_rate = numeric(p_row["rMax"]), numeric(row["rMax"])
    if (p_motion is None or a_motion is None or not all(map(math.isfinite, (p_rate, a_rate)))
            or min(p_rate, a_rate) <= 0):
        return "history_values", None
    return "issued", dict(
        start=start, issue=start + span,
        features=p_motion + a_motion + [math.log(p_rate), math.log(gap / 1_000_000)],
        cue=math.log(a_rate), depth=a_motion[2], repeat=a_motion[0],
        fine=(p_row["filtBool1"] == row["filtBool1"] == "TRUE"),
    )


def followup(model_input, successor, multiplicity):
    if successor is None:
        return "no_successor", {}
    start, _, row = successor
    if multiplicity[start] != 1:
        return "target_start_tie", {}
    lead = start - model_input["issue"]
    if not 0 < lead <= LIMIT:
        return "target_gap", {}
    span = duration(successor)
    if not span or span < 0 or not classified(row):
        return "target_mark", {}
    effort = numeric(row["odba_rms"])
    if not math.isfinite(effort) or effort < 0:
        return "target_effort", {}
    return "scored", dict(target=math.log1p(effort), lead=lead)


def cases(tags):
    for tag, marks in tags.items():
        unknown_start = any(mark[0] is None for mark in marks)
        if not unknown_start:
            marks = sorted(marks)
            multiplicity = Counter(mark[0] for mark in marks)
        for index, anchor in enumerate(marks):
            result = dict(tag=tag, group=TAGS[tag], anchor=anchor[1], issued=False)
            if unknown_start:
                yield result | {"reason": "tag_start_unknown"}
                continue
            previous = marks[index - 1] if index else None
            successor = marks[index + 1] if index + 1 < len(marks) else None
            result.update(previous=previous[1] if previous else None,
                          successor=successor[1] if successor else None)
            reason, values = issue(previous, anchor, marks[:max(index - 1, 0)], multiplicity)
            if values is None:
                yield result | {"reason": reason}
                continue
            reason, outcome = followup(values, successor, multiplicity)
            yield result | {"reason": reason, "issued": True} | values | outcome


def ridge(features, target, weights):
    mean = np.average(features, axis=0, weights=weights)
    center = features - mean
    sd = np.sqrt(np.average(center**2, axis=0, weights=weights))
    sd[np.all(features == features[0], axis=0)] = 1
    normalized = center / sd
    intercept = float(np.average(target, weights=weights))
    slope = np.linalg.solve(normalized.T @ (weights[:, None] * normalized) + 10 * np.eye(len(sd)),
                            normalized.T @ (weights * (target - intercept)))
    return mean, sd, intercept, slope


def predict(model, features):
    mean, sd, intercept, slope = model
    return intercept + ((features - mean) / sd) @ slope


def predictions(rows):
    data = [row for row in rows if row["reason"] == "scored"]
    group_ids = sorted(GROUPS.values())
    group = np.array([row["group"] for row in data])
    cue = np.array([row["cue"] for row in data])
    base = np.array([row["features"] for row in data])
    outcome = np.array([row["target"] for row in data])
    augmented = np.column_stack((base, cue))
    if any(not np.any(group == key) for key in group_ids):
        raise ValueError("A deployment group has no complete cases")
    slopes = {}
    for key in group_ids:
        test = group == key
        train = ~test
        groups = Counter(group[train])
        weights = np.array([train.sum() / (len(groups) * groups[g]) for g in group[train]])
        history_fit = ridge(base[train], outcome[train], weights)
        peak_fit = ridge(augmented[train], outcome[train], weights)
        cue_fit = ridge(base[train], cue[train], weights)
        history = np.maximum(0, predict(history_fit, base[test]))
        peak = predict(peak_fit, augmented[test])
        residual = cue[test] - predict(cue_fit, base[test])
        slopes[key] = float(peak_fit[3][-1] / peak_fit[1][-1])
        for index, h, f, r in zip(np.flatnonzero(test), history, peak, residual):
            data[index].update(history=float(h), peak=float(max(0, f)), raw_peak=float(f), residual=float(r))
    return slopes


def losses(rows):
    return {name: float(np.mean([(row[name] - row["target"])**2 for row in rows]))
            for name in ("repeat", "history", "peak")}


def summarize(rows, slopes):
    scored = [row for row in rows if row["reason"] == "scored"]
    groups = {key: [r for r in scored if r["group"] == key] for key in slopes}
    group_losses = {key: losses(series) for key, series in groups.items()}
    equal = {name: float(np.mean([g[name] for g in group_losses.values()]))
             for name in ("repeat", "history", "peak")}
    gain = equal["history"] - equal["peak"]
    per_group_gain = {key: g["history"] - g["peak"] for key, g in group_losses.items()}
    omit = {key: float(np.mean([v for g, v in per_group_gain.items() if g != key])) for key in groups}
    boot = np.random.default_rng(261213).choice(list(per_group_gain.values()), size=(2000, len(groups)))
    intervals = np.quantile(boot.mean(axis=1), [0.025, 0.975]).tolist()
    subsets = {}
    for name, condition in (("fine", lambda row: row["fine"]),
                            ("delay", lambda row: row["lead"] >= 30_000_000)):
        subset_groups = {key: [r for r in series if condition(r)] for key, series in groups.items()}
        counts = {key: len(series) for key, series in subset_groups.items()}
        results = {key: losses(series) for key, series in subset_groups.items() if series}
        subsets[name] = {"counts": counts, "mse": results}
    strata = defaultdict(list)
    for index, row in enumerate(scored):
        band = 0 if row["depth"] < 300 else 1 if row["depth"] < 800 else 2
        strata[row["tag"], band].append(index)
    target = np.array([r["target"] for r in scored])
    residual = np.array([r["residual"] for r in scored])
    raw = np.array([r["raw_peak"] for r in scored])
    slope = np.array([slopes[r["group"]] for r in scored])
    weight = np.array([1 / (len(groups) * len(groups[r["group"]])) for r in scored])
    ordered = [np.array(sorted(indices, key=lambda i: (scored[i]["start"], scored[i]["anchor"])))
               for _, indices in sorted(strata.items())]
    moved = Counter(scored[indices[0]]["group"] for indices in ordered
                    if len(indices) > 1 and np.ptp(residual[indices]) > 0)
    rng = np.random.default_rng(261214)
    nominal = np.dot(weight, (np.maximum(0, raw) - target)**2)
    as_good = 0
    for _ in range(499):
        shifted = residual.copy()
        for indices in ordered:
            shifted[indices] = np.roll(residual[indices], int(rng.integers(len(indices))))
        alternative = np.maximum(0, raw + slope * (shifted - residual))
        as_good += np.dot(weight, (alternative - target)**2) <= nominal
    p_shift = (1 + as_good) / 500
    support = all(len(series) >= 20 and len({r["cue"] for r in series}) > 1
                  and len({r["target"] for r in series}) > 1 for series in groups.values())
    subset_pass = all(min(s["counts"].values()) >= 20
                      and sum(g["history"] - g["peak"] for g in s["mse"].values()) > 0
                      for s in subsets.values())
    verdict = "inconclusive"
    if support and (gain <= 0 or min(slopes.values()) <= 0):
        verdict = "retire"
    elif (support and gain >= 0.01 * equal["history"] and equal["peak"] < equal["repeat"]
          and sum(g > 0 for g in per_group_gain.values()) >= 2 and min(omit.values()) > 0
          and p_shift <= 0.05 and all(moved[key] for key in groups) and subset_pass):
        verdict = "candidate"
    for row in scored:
        row["loss_delta"] = (row["history"] - row["target"])**2 - (row["peak"] - row["target"])**2
    coverage = {tag: Counter(r["reason"] for r in rows if r["tag"] == tag) for tag in TAGS}
    return dict(verdict=verdict, equal_mse=equal, gain=gain, bootstrap=intervals, by_group=group_losses,
                omit=omit, slopes=slopes, shift_fraction=p_shift, shift_strata=moved, subsets=subsets,
                coverage=coverage, issued=sum(r["issued"] for r in rows), scored=len(scored),
                wins=sum(r["loss_delta"] > 0 for r in scored),
                losses=sum(r["loss_delta"] < 0 for r in scored),
                ties=sum(r["loss_delta"] == 0 for r in scored))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    rows = list(cases(read_marks(args.archive)))
    result = summarize(rows, predictions(rows))
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.cases:
        fields = sorted({key for row in rows for key in row})
        with args.cases.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
