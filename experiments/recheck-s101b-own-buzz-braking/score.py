"""Replay the frozen within-buzz movement forecasts from the pinned supplement."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
from io import TextIOWrapper
import json
from math import floor
import os
from pathlib import Path
import random
from statistics import mean
import zipfile

for _setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_setting] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp, softmax

DIGEST = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
GROUPS = {
    "2005-07-18": {"sw05_199a": 39947, "sw05_199b": 45795, "sw05_199c": 53832},
    "2017-07-01": {"sw17_182a": 60953, "sw17_182b": 62236},
    "2017-07-05": {"sw17_186a": 61431, "sw17_186b": 83338},
}
WINDOWS = {"2017-07-01": (63360, 80280), "2017-07-05": (85200, 101520)}
LABELS = ("braking", "reversal", "other")
FIELDS = (
    "date", "tag", "mark_line", "anchor_ms", "history", "one_second",
    "two_seconds", "history_bins", "future_bins", "cue", "v0", "v1",
    "u0", "u1", "label", "baseline", "full", "reverse",
    "absolute_speed", "baseline_speed", "full_speed",
    "baseline_absolute_error", "full_absolute_error",
)


@dataclass
class Case:
    date: str
    tag: str
    mark_line: int
    anchor_ms: int | None = None
    history: str = ""
    one_second: str = ""
    two_seconds: str = ""
    history_bins: tuple = ()
    future_bins: tuple = ()
    rates: tuple = ()
    cue: float | None = None
    features: tuple = ()
    v0: float | None = None
    v1: float | None = None
    u0: float | None = None
    u1: float | None = None
    label: str = ""
    baseline: tuple = ()
    full: tuple = ()
    reverse: tuple = ()
    absolute_speed: float | None = None
    baseline_speed: float | None = None
    full_speed: float | None = None

    @property
    def baseline_absolute_error(self):
        if self.baseline_speed is not None:
            return abs(self.absolute_speed - self.baseline_speed)

    @property
    def full_absolute_error(self):
        if self.full_speed is not None:
            return abs(self.absolute_speed - self.full_speed)

    def output(self):
        return [json.dumps(list(value)) if isinstance(value, tuple) else value
                for value in (getattr(self, field) for field in FIELDS)]


def numeric(value):
    try:
        number = Decimal(value)
    except InvalidOperation:
        return None
    return number if number.is_finite() else None


def load_tables(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong S101B Data Sheet 1 archive")
    selected_tags = {tag for tags in GROUPS.values() for tag in tags}
    marks = defaultdict(list)
    bins = defaultdict(lambda: defaultdict(list))
    with zipfile.ZipFile(path) as archive:
        for table in ("btab", "ltab"):
            name = f"IsojunnoMiller_2018_{table}.csv"
            with archive.open(name) as stream:
                reader = csv.DictReader(TextIOWrapper(stream, newline=""))
                for line, row in enumerate(reader, 2):
                    tag = row["ind"]
                    if tag not in selected_tags:
                        continue
                    start, width = (numeric(row[key]) for key in ("sfromtot", "duration"))
                    start = round(start * 1000) if start is not None else None
                    width = round(width * 1000) if width is not None else None
                    if table == "btab":
                        marks[tag].append((start, width, line))
                    elif width == 500 and start is not None:
                        bins[tag][start].append((line, numeric(row["depth"]),
                                                 numeric(row["clickrate"]), row["filtBool1"]))
    return marks, bins


def scan_case(date, tag, mark, overlap, bins, starts):
    start, width, line = mark
    case = Case(date, tag, line)
    if start is None or width is None or width <= 0:
        case.history = "invalid mark"
        return case
    if overlap:
        case.history = "overlapping mark"
        return case
    end = start + width
    first = bisect_left(starts, start)
    last = bisect_left(starts, min(start + 500, end - 499))
    if last - first != 1:
        case.history = "no unique anchor"
        return case
    case.anchor_ms = a = starts[first]

    def read(offset, count):
        rows = []
        for step in range(offset, offset + count):
            tick = a + 500 * step
            matches = bins.get(tick, ())
            if tick + 500 > end or len(matches) != 1:
                return rows, "missing full bin" if not matches or tick + 500 > end else "duplicate bin"
            rows.append(matches[0])
        return rows, ""

    rows, reason = read(0, 4)
    case.history_bins = tuple(row[0] for row in rows)
    if reason:
        case.history = reason
        return case
    _, depths, rates, quality = zip(*rows)
    if any(value is None for value in depths):
        case.history = "history depth missing"
        return case
    if any(value is None or value < 0 for value in rates):
        case.history = "history rate invalid"
        return case
    if any(value not in ("TRUE", "FALSE") for value in quality):
        case.history = "history quality missing"
        return case
    v0, v1 = 2 * (depths[1] - depths[0]), 2 * (depths[3] - depths[2])
    case.v0, case.v1 = float(v0), float(v1)
    case.cue = float((rates[2] + rates[3] - rates[0] - rates[1]) / 2)
    case.rates = rates
    if v0 * v1 <= 0 or abs(v1) < Decimal("0.25"):
        case.history = "motion screen"
        return case
    case.history = "eligible"
    case.features = (float(sum(depths) / 4), float(v0), float(v1),
                     float(abs(v0)), float(abs(v1)), (a + 2000) / 1000,
                     (a + 2000 - start) / 1000, *map(float, sorted(rates)),
                     quality.count("TRUE"))
    rows, reason = read(4, 4)
    case.future_bins = tuple(row[0] for row in rows)
    if len(rows) < 2:
        case.one_second = reason
    elif any(row[1] is None for row in rows[:2]):
        case.one_second = "outcome depth missing"
    else:
        case.one_second = "covered"
        u0 = 2 * (rows[1][1] - rows[0][1])
        case.u0, case.absolute_speed = float(u0), float(abs(u0))
    if reason:
        case.two_seconds = reason
    elif any(row[1] is None for row in rows):
        case.two_seconds = "outcome depth missing"
    else:
        case.two_seconds = "covered"
        u1 = 2 * (rows[3][1] - rows[2][1])
        case.u1 = float(u1)
        oriented = (u0, u1) if v1 > 0 else (-u0, -u1)
        if min(oriented) >= 0 and sum(oriented) <= abs(v1):
            case.label = "braking"
        elif max(oriented) <= Decimal("-0.125"):
            case.label = "reversal"
        else:
            case.label = "other"
    return case


def extract(path):
    marks, bins = load_tables(path)
    cases = []
    for date, tags in GROUPS.items():
        for tag in tags:
            valid = [(start, width, line) for start, width, line in marks[tag]
                     if start is not None and width is not None and width > 0]
            overlap = set()
            # Every active earlier mark intersects the new one.
            active = []
            for start, width, line in sorted(valid):
                active = [(end, old) for end, old in active if end > start]
                if active:
                    overlap.add(line)
                    overlap.update(old for _, old in active)
                active.append((start + width, line))
            starts = sorted(bins[tag])
            for mark in marks[tag]:
                cases.append(scan_case(date, tag, mark, mark[2] in overlap, bins[tag], starts))
    return cases


@dataclass
class Fit:
    center: np.ndarray
    scale: np.ndarray
    coefficients: np.ndarray

    def predict(self, values):
        x = design(np.array(values, dtype=float), self.center, self.scale)
        prediction = x @ self.coefficients
        if prediction.ndim == 1:
            return np.maximum(prediction, 0)
        return softmax(np.column_stack((prediction, np.zeros(len(x)))), axis=1)


def design(values, center, scale):
    return np.column_stack((np.ones(len(values)), (values - center) / scale))


def fit(values, outcomes, classification):
    values = np.array(values, dtype=float)
    center = values.mean(axis=0)
    scale = values.std(axis=0)
    scale[scale == 0] = 1
    x = design(values, center, scale)
    penalty = np.ones(x.shape[1])
    penalty[0] = 0
    if classification:
        y = np.eye(3)[outcomes]

        def objective(flat):
            slopes = flat.reshape((-1, 2))
            logits = np.column_stack((x @ slopes, np.zeros(len(x))))
            lse = logsumexp(logits, axis=1)
            loss = np.sum(lse - (y * logits).sum(axis=1)) + .5 * np.sum(slopes[1:] ** 2)
            gradient = x.T @ (np.exp(logits - lse[:, None]) - y)[:, :2]
            gradient[1:] += slopes[1:]
            return loss, gradient.ravel()

        result = minimize(objective, np.zeros(x.shape[1] * 2), jac=True, method="BFGS",
                          options={"gtol": 1e-8})
        if np.max(np.abs(objective(result.x)[1])) > 1e-4:
            raise RuntimeError(f"Logistic fit failed gradient check: {result.message}")
        coefficients = result.x.reshape((-1, 2))
    else:
        coefficients = np.linalg.solve(x.T @ x + np.diag(penalty), x.T @ outcomes)
    return Fit(center, scale, coefficients)


def features(cases, acoustic=False):
    return [case.features + ((case.cue,) if acoustic else ()) for case in cases]


def date_folds(rows, classification):
    for date in GROUPS:
        train = [case for case in rows if case.date != date]
        test = [case for case in rows if case.date == date]
        target = [LABELS.index(case.label) if classification else case.absolute_speed for case in train]
        if not train or not test or (classification and len(set(target)) < len(LABELS)):
            continue
        base = fit(features(train), target, classification)
        full = fit(features(train, True), target, classification)
        yield date, test, base, full


def primary(rows):
    scored = {}
    for date, test, base, full in date_folds(rows, True):
        actual = full.predict(features(test, True))
        reverse = full.predict([case.features + (-case.cue,) for case in test])
        for case, b, f, r in zip(test, base.predict(features(test)), actual, reverse):
            case.baseline, case.full, case.reverse = tuple(b), tuple(f), tuple(r)
        scored[date] = (test, full)
    return scored


def secondary(rows):
    for _, test, base, full in date_folds(rows, False):
        for case, b, f in zip(test, base.predict(features(test)), full.predict(features(test, True))):
            case.baseline_speed, case.full_speed = float(b), float(f)


def primary_summary(cases):
    if not cases:
        return None
    baseline = np.array([case.baseline for case in cases])
    full = np.array([case.full for case in cases])
    target = np.eye(3)[[LABELS.index(case.label) for case in cases]]
    errors = ((baseline - target) ** 2, (full - target) ** 2)
    probs = [case.full[0] - case.full[1] - case.reverse[0] + case.reverse[1]
             for case in cases if case.cue > 0]
    return {
        "n": len(cases), "base": float(errors[0].sum(axis=1).mean()),
        "full": float(errors[1].sum(axis=1).mean()),
        "gain_by_class": (errors[0] - errors[1]).mean(axis=0).tolist(),
        "brake_minus_reverse": mean(probs) if probs else None,
        "cue_positive": len(probs),
        "cue_negative": sum(case.cue < 0 for case in cases),
        "labels": {label: sum(case.label == label for case in cases) for label in LABELS},
        "wins_ties_losses": [int(np.sum(part)) for part in
                             (errors[1].sum(1) < errors[0].sum(1),
                              errors[1].sum(1) == errors[0].sum(1),
                              errors[1].sum(1) > errors[0].sum(1))],
    }


def calibration(cases, binary):
    if binary:
        target = np.eye(3)[[LABELS.index(case.label) for case in cases]]
        bins = [.25, .5, .75]
        pairs = [(name, np.array([getattr(case, name) for case in cases]))
                 for name in ("baseline", "full")]
    else:
        target = np.array([[case.absolute_speed] for case in cases])
        bins = [.25, .5, 1]
        pairs = [(name, np.array([[getattr(case, name)] for case in cases]))
                 for name in ("baseline_speed", "full_speed")]
    result = {}
    for name, predictions in pairs:
        components = LABELS if binary else ("absolute_speed",)
        result[name] = {}
        for index, component in enumerate(components):
            predict = predictions[:, index]
            strata = np.searchsorted(bins, predict, side="right")
            result[name][component] = []
            for j in range(4):
                mask = strata == j
                n = int(mask.sum())
                result[name][component].append(
                    [n, float(predict[mask].mean()), float(target[mask, index].mean())]
                    if n else [0, None, None])
    return result


def secondary_summary(cases):
    if not cases:
        return None
    return {"n": len(cases), **{
        name: mean(abs(case.absolute_speed - value(case)) for case in cases)
        for name, value in (("persist", lambda c: abs(c.v1)),
                            ("base", lambda c: c.baseline_speed),
                            ("full", lambda c: c.full_speed))
    }}


def exposure_cover(case, count):
    if case.date not in WINDOWS:
        return True
    first, last = WINDOWS[case.date]
    start = case.anchor_ms + 1000 * GROUPS[case.date][case.tag]
    return first * 1000 <= start and start + (4 + count) * 500 <= last * 1000


def shuffle_test(folds, real):
    rng = random.Random(75)
    prepared = []
    mutable = 0
    for date in sorted(folds):
        test, full = folds[date]
        test = sorted(test, key=lambda c: (c.tag, c.anchor_ms, c.mark_line))
        cells = defaultdict(list)
        allocations = []
        all_cues = []
        # All six possible pairs of late-second rate ranks.
        rank_pairs = [(i, j) for i in range(4) for j in range(i + 1, 4)]
        for i, c in enumerate(test):
            cells[c.tag, floor(c.features[0] / 250)].append(i)
            rank = sorted(range(4), key=lambda k: (c.rates[k], k))
            late = tuple(i for i, bin_index in enumerate(rank) if bin_index >= 2)
            allocations.append(rank_pairs.index(late))
            rates = sorted(c.rates)
            all_cues.append([float(rates[j] + rates[k] - sum(rates) / 2) for j, k in rank_pairs])
        all_cues = np.array(all_cues)
        for indexes in cells.values():
            for i in indexes:
                mutable += any(all_cues[i, allocations[j]] != test[i].cue for j in indexes)
        vectors = np.array(features(test, True))
        target = np.eye(3)[[LABELS.index(c.label) for c in test]]
        prepared.append((vectors, target, full, all_cues, allocations,
                         [cells[key] for key in sorted(cells)]))
    decoy = []
    for _ in range(999):
        losses = []
        for values, target, fit_model, cues, orders, cells in prepared:
            new_orders = np.array(orders)
            for cell in cells:
                donor = [orders[i] for i in cell]
                rng.shuffle(donor)
                new_orders[cell] = donor
            values[:, -1] = cues[np.arange(len(orders)), new_orders]
            predictions = fit_model.predict(values)
            losses.append(float(np.mean(np.sum((predictions - target) ** 2, axis=1))))
        decoy.append(mean(losses))
    return {"mutable": int(mutable), "mean": mean(decoy),
            "tail": (1 + sum(score <= real + 1e-14 for score in decoy)) / 1000}


def sufficient(summary):
    return summary and min(summary["labels"]["braking"], summary["labels"]["reversal"]) >= 5 \
        and summary["cue_positive"] and summary["cue_negative"]


def assess(summaries, stable, shuffle):
    present = [stats for stats in summaries.values() if stats]
    if not present:
        return {"decision": "inconclusive"}
    base = mean(item["base"] for item in present)
    full = mean(item["full"] for item in present)
    present = {date: sub for date, sub in summaries.items() if sub}
    contrasts = {date: sub["base"] - sub["full"] for date, sub in present.items()}
    omissions = {date: mean(gain for other, gain in contrasts.items() if other != date)
                 for date in contrasts if len(contrasts) > 1}
    supported = [date for date, sub in present.items() if sufficient(sub)]
    result = {"base": base, "full": full, "gain_fraction": (base - full) / base,
              "omit_date_gain": omissions, "supported": supported, "decision": "inconclusive"}
    if len(supported) < 2 or len(present) != len(GROUPS):
        return result
    direction = [present[d]["brake_minus_reverse"] for d in supported]
    stable_success = sum(
        bool(stable[d] and stable[d]["labels"]["braking"] and stable[d]["labels"]["reversal"]
             and stable[d]["base"] > stable[d]["full"]
             and (stable[d]["brake_minus_reverse"] or 0) > 0)
        for d in supported)
    if full >= base or all(value <= 0 for value in direction):
        result["decision"] = "fail"
    elif (result["gain_fraction"] >= .02 and min(omissions.values()) > 0
          and mean(sub["gain_by_class"][0] for sub in present.values()) > 0
          and min(direction) > 0 and shuffle["tail"] <= .05 and stable_success >= 2):
        result["decision"] = "candidate"
    return result


def analyze(cases):
    summary = {
        "counts": {tag: {"history": dict(Counter(c.history for c in cases if c.tag == tag)),
                         **{field: dict(Counter(getattr(c, field) for c in cases
                                                if c.tag == tag and c.history == "eligible"))
                            for field in ("one_second", "two_seconds")}}
                   for tags in GROUPS.values() for tag in tags}
    }
    primary_rows = [c for c in cases if c.label]
    secondary_rows = [c for c in cases if c.one_second == "covered"]
    primary_holdout = primary(primary_rows)
    secondary(secondary_rows)
    summaries, stable = {}, {}
    summary["secondary"] = {}
    summary["coverage_by_date"] = {}
    summary["primary_calibration"] = {}
    for date in GROUPS:
        p = [c for c in primary_rows if c.date == date and c.baseline]
        s = [c for c in secondary_rows if c.date == date and c.baseline_speed is not None]
        covered = [c for c in primary_rows if c.date == date]
        summary["coverage_by_date"][date] = {
            "marks": sum(c.date == date for c in cases),
            "history_eligible": sum(c.date == date and c.history == "eligible" for c in cases),
            "one_second_covered": sum(c.date == date for c in secondary_rows),
            "two_seconds_covered": len(covered),
            "labels": {label: sum(c.label == label for c in covered) for label in LABELS},
            "cue_signs": [sum(c.cue < 0 for c in covered), sum(c.cue == 0 for c in covered),
                          sum(c.cue > 0 for c in covered)],
        }
        summaries[date] = primary_summary(p)
        stable[date] = primary_summary([c for c in p if abs(c.v1) >= abs(c.v0)])
        summary["primary_calibration"][date] = calibration(p, True) if p else None
        summary["secondary"][date] = {
            "all": secondary_summary(s),
            "primary_subset": secondary_summary([c for c in s if c.label]),
            "same_direction": secondary_summary([c for c in s if c.u0 * c.v1 >= 0]),
            "opposite_direction": secondary_summary([c for c in s if c.u0 * c.v1 < 0]),
            "calibration": calibration(s, False) if s else None,
        }
    summary["primary"], summary["not_already_slowing"] = summaries, stable
    losses = [sub["full"] for sub in summaries.values() if sub]
    summary["shuffle"] = shuffle_test(primary_holdout, mean(losses)) if losses else None
    summary["decision"] = assess(summaries, stable, summary["shuffle"])
    # Exposure-restricted models refit in their own identically grouped folds.
    exposure_primary = [Case(**vars(c)) for c in primary_rows if exposure_cover(c, 4)]
    exposure_secondary = [Case(**vars(c)) for c in secondary_rows if exposure_cover(c, 2)]
    for c in exposure_primary:
        c.baseline = c.full = c.reverse = ()
    for c in exposure_secondary:
        c.baseline_speed = c.full_speed = None
    primary(exposure_primary)
    secondary(exposure_secondary)
    summary["exposure_sensitivity"] = {
        date: {"primary_covered": sum(c.date == date for c in exposure_primary),
               "primary": primary_summary([c for c in exposure_primary if c.date == date and c.baseline]),
               "secondary_covered": sum(c.date == date for c in exposure_secondary),
               "secondary": secondary_summary([c for c in exposure_secondary
                                                if c.date == date and c.baseline_speed is not None])}
        for date in GROUPS}
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("cases", type=Path, nargs="?", help="Private CSV output")
    args = parser.parse_args()
    cases = extract(args.archive)
    summary = analyze(cases)
    if args.cases:
        with args.cases.open("w", newline="", encoding="utf-8") as out:
            writer = csv.writer(out)
            writer.writerow(FIELDS)
            writer.writerows(c.output() for c in cases)
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
