"""Score next-mark forecasts on the frozen S299R onset design."""

import argparse
import csv
import hashlib
import json
import math
import os
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median

for thread_variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[thread_variable] = "1"

import numpy as np
from scipy.special import expit, ndtr

HASH = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAGS = set(("sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a "
            "sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a").split())
MODES = {"RC", "BUZZ"}
ACTIVE = {"CAS", "HPS", "MPS"}
FIELDS = ("depth_first", "pitch_first", "ICI_med", "Lat_whale", "Lon_whale")


def decimal(value):
    try:
        result = Decimal(value)
    except (InvalidOperation, TypeError):
        return None
    return result if result.is_finite() else None


@dataclass
class Mark:
    start: Decimal | None
    length: Decimal | None
    label: str
    exposure: str
    rows: list
    block: int | None = None

    @property
    def end(self):
        return self.start + self.length if self.length is not None and self.length > 0 else None

    def field(self, name):
        values = {decimal(row[name]) for _, row in self.rows}
        return next(iter(values)) if len(values) == 1 else None

    @property
    def loc(self):
        return self.rows[0][0]


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Unexpected S299R digest")
    tags = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as file:
        for line, row in enumerate(csv.DictReader(file), 2):
            tags[row["ind"]].append((line, row))
    if tags.keys() != TAGS:
        raise ValueError("Unexpected deployment inventory")
    return tags


def timeline(rows):
    active = [decimal(row["sfromtot"]) for _, row in rows if row["ExposureType"] in ACTIVE]
    cutoff = min((start for start in active if start is not None), default=Decimal("Infinity"))
    unique = {}
    stats = Counter(rows=len(rows))
    for number, row in rows:
        start, length, count = (decimal(row[name]) for name in ("sfromtot", "duration", "ClickN"))
        if length is not None and 0 <= length <= Decimal("1e-9") and count == 0:
            stats["empty"] += 1
            continue
        key = start, length, row["label"], row["ExposureType"], count
        if key in unique:
            unique[key].rows.append((number, row))
            stats["copies"] += 1
        else:
            unique[key] = Mark(*key[:4], [(number, row)])
    marks = sorted(unique.values(), key=lambda mark: (
        mark.start is None, mark.start if mark.start is not None else Decimal(0), mark.loc))
    blocked = any(start is None or start < 0 for start in active) or any(
        mark.start is None or mark.start < 0 for mark in marks)
    if blocked:
        return marks, stats
    component = []
    last_end = None
    prior = None
    block = -1

    def close_component():
        nonlocal prior, block
        if len(component) != 1:
            stats["overlap_or_collision"] += len(component)
            prior = None
            return
        mark = component[0]
        if mark.exposure != "BP" or mark.label not in MODES or mark.start >= cutoff or mark.end > cutoff:
            prior = None
            return
        if prior is None or mark.start - prior.end > 300:
            block += 1
        mark.block = block
        prior = mark

    for mark in marks:
        if component and mark.start >= last_end and mark.start != component[0].start:
            close_component()
            component = []
        if mark.end is None:
            stats["invalid_end"] += 1
            return marks, stats
        if not component:
            last_end = mark.end
        else:
            last_end = max(last_end, mark.end)
        component.append(mark)
    if component:
        close_component()
    return marks, stats


def log1p(value):
    return math.log1p(float(value))


def cases_from(path):
    stats = Counter()
    output = []
    for tag, rows in sorted(load(path).items()):
        marks, tag_stats = timeline(rows)
        stats.update(tag_stats)
        blocks = defaultdict(list)
        prior_icis = deque(maxlen=10)
        for mark in marks:
            if mark.block is not None:
                blocks[mark.block].append(mark)
        contexts = {}
        for block, entries in blocks.items():
            for i, anchor in enumerate(entries):
                if anchor.label == "RC":
                    depth, pitch = (anchor.field(name) for name in FIELDS[:2])
                    prior_depth = entries[i - 1].field("depth_first") if i else None
                    item = {"reason": "successor_or_predecessor", "primary_reason": None}
                    if i and i + 1 < len(entries):
                        prev, nxt = entries[i - 1], entries[i + 1]
                        item["target"] = int(nxt.label == "BUZZ")
                        item["discordant"] = any(
                            row["nextLabel"] != nxt.label for _, row in anchor.rows)
                        if nxt.start - anchor.start < 1:
                            item["reason"] = "timing"
                        elif None in (depth, pitch, prior_depth) or not prior_icis:
                            item["reason"] = "context"
                        else:
                            prior_age = log1p(anchor.start - prev.end)
                            is_buzz = int(prev.label == "BUZZ")
                            item.update(
                                reason="included",
                                shared=[float(depth), float(pitch),
                                        float((depth - prior_depth) / (anchor.start - prev.start)),
                                        log1p(anchor.start - entries[0].start), log1p(anchor.start),
                                        math.log(float(median(prior_icis)))],
                                broad=[is_buzz, prior_age])
                            item["primary_reason"] = "short_segment"
                            left = anchor.start - 60
                            if entries[0].start <= left:
                                seconds = Counter()
                                visits = Counter()
                                buzz_age = None
                                for past in reversed(entries[:i]):
                                    if past.end <= left:
                                        break
                                    seconds[past.label] += past.end - max(left, past.start)
                                    visits[past.label] += 1
                                    if past.label == "BUZZ" and buzz_age is None:
                                        buzz_age = log1p(anchor.start - past.end)
                                item["primary_reason"] = "one_mode_window"
                                if seconds["RC"] and seconds["BUZZ"]:
                                    item["primary_reason"] = "place"
                                    lat, lon = (anchor.field(name) for name in FIELDS[3:])
                                    if lat is not None and lon is not None and abs(lat) <= 90 and abs(lon) <= 180:
                                        total = seconds["RC"] + seconds["BUZZ"]
                                        item.update(
                                            primary_reason="included",
                                            history=[visits["RC"], visits["BUZZ"], is_buzz, buzz_age,
                                                     prior_age, log1p(total)],
                                            place=[round(lat * 20) / 20, round(lon * 20) / 20],
                                            share=float(seconds["BUZZ"] / total))
                    contexts[anchor.loc] = item
                    ici = anchor.field("ICI_med")
                    if ici is not None and Decimal(".20") <= ici <= Decimal("2.50"):
                        prior_icis.append(ici)
        for mark in marks:
            if mark.label == "RC":
                item = contexts.get(mark.loc, {"reason": "mark_or_time", "primary_reason": None})
                output.append(dict(item, row=mark.loc, copies=[n for n, _ in mark.rows],
                                   tag=tag, date=tag[:-1], segment=mark.block))
    return output, stats


def matrix(rows, mode):
    if mode == "broad":
        return ([row["shared"] for row in rows],
                [[*row["broad"]] for row in rows], set())
    return ([row["shared"] + row["history"] + (row["place"] if mode == "primary" else []) for row in rows],
            [[row["share"]] for row in rows], {6, 7, 8})


def design(training, testing, squares):
    mu = training.mean(axis=0)
    sd = training.std(axis=0)
    varying = np.flatnonzero(sd > 1e-12)
    quadratic = [i for i, j in enumerate(varying) if j in squares]

    def transform(values):
        z = (values[:, varying] - mu[varying]) / sd[varying]
        return np.column_stack([np.ones(len(z)), z, z[:, quadratic] ** 2])

    return transform(training), transform(testing)


class Fold:
    def __init__(self, x, cue, dates, date, squares, broad):
        self.hold = dates == date
        self.fit = ~self.hold
        self.date = date
        self.base_train, self.base_hold = design(x[self.fit], x[self.hold], squares)
        train = cue[self.fit]
        low, high = (0.0, 1.0) if broad else np.quantile(train[:, 0], [0.25, 0.75])
        self.low, self.high = low, high
        self.valid = high > low and bool(np.ptp(train[:, 0]))
        if not self.valid:
            return
        cue_mean = train.mean(axis=0)
        cue_sd = train.std(axis=0)
        keep = cue_sd > 1e-12

        def augment(base, values):
            return np.column_stack([base, (values[:, keep] - cue_mean[keep]) / cue_sd[keep]])

        self.full_train = augment(self.base_train, train)
        self.full_hold = augment(self.base_hold, cue[self.hold])
        lo, hi = cue[self.hold].copy(), cue[self.hold].copy()
        lo[:, 0], hi[:, 0] = low, high
        self.low_hold = augment(self.base_hold, lo)
        self.high_hold = augment(self.base_hold, hi)


def fit_logistic(matrix, y):
    n = matrix.shape[1]
    weights = np.zeros(n)
    penalty = np.ones(n)
    penalty[0] = 0
    linear = matrix @ weights
    for _ in range(60):
        p = expit(linear)
        gradient = matrix.T @ (p - y) + penalty * weights
        if np.max(np.abs(gradient)) < 1e-7:
            return weights
        hessian = matrix.T @ (matrix * (p * (1 - p))[:, None])
        hessian.flat[::n + 1] += penalty
        step = np.linalg.solve(hessian, gradient)
        cost = np.logaddexp(0, linear).sum() - y @ linear + (penalty * weights) @ weights / 2
        movement = matrix @ step
        distance = 1.
        while distance >= 2 ** -18:
            candidate = weights - distance * step
            trial = linear - distance * movement
            objective = np.logaddexp(0, trial).sum() - y @ trial + (penalty * candidate) @ candidate / 2
            if objective <= cost + 1e-10:
                weights, linear = candidate, trial
                break
            distance /= 2
        else:
            break
    raise ArithmeticError("logistic fit did not converge")


def evaluate(y, date_index, folds, resamples):
    supported = sum(np.count_nonzero(y[f.hold] == 1) >= 5 and
                    np.count_nonzero(y[f.hold] == 0) >= 5 for f in folds)
    supported_total = sum(np.count_nonzero(f.hold) for f in folds
                          if min(np.count_nonzero(y[f.hold] == 1),
                                 np.count_nonzero(y[f.hold] == 0)) >= 5)
    if supported < 6 or supported_total < 100 or not all(f.valid for f in folds):
        return None
    probs = np.empty((len(y), 4))
    for f in folds:
        train_outcome = y[f.fit]
        if np.ptp(train_outcome) == 0:
            return None
        base = fit_logistic(f.base_train, train_outcome)
        full = fit_logistic(f.full_train, train_outcome)
        probs[f.hold, 0] = expit(f.base_hold @ base)
        for column, hold in enumerate((f.full_hold, f.low_hold, f.high_hold), 1):
            probs[f.hold, column] = expit(hold @ full)
    fitted = np.clip(probs[:, :2], 1e-6, 1 - 1e-6)
    loss = np.where(y[:, None], -np.log(fitted), -np.log1p(-fitted))
    sizes = np.bincount(date_index)
    group_base, group_full = (np.bincount(date_index, weights=loss[:, i]) / sizes for i in (0, 1))
    gain = group_base - group_full
    contrast = (np.bincount(date_index, weights=probs[:, 3] - probs[:, 2]) / sizes)
    boot_gain = np.quantile(gain[resamples].mean(axis=1), [.025, .975])
    boot_contrast = np.quantile(contrast[resamples].mean(axis=1), [.025, .975])
    drops = (gain.sum() - gain) / (len(gain) - 1)
    passed = bool(gain.mean() > 0 and boot_gain[0] > 0 and contrast.mean() > 0 and np.min(drops) > 0)
    return probs, loss, gain, contrast, boot_gain, boot_contrast, drops, passed


def calibration(y, cue, dates, folds, resamples, broad, result, rows):
    probability = np.clip(result[0][:, 0], .051, .949)
    position = cue[:, 0].copy()
    if not broad:
        for fold in folds:
            position[fold.hold] = np.clip((position[fold.hold] - fold.low) / (fold.high - fold.low), 0, 1)
    _, segment_index = np.unique([f"{r['tag']}/{r['segment']}" for r in rows], return_inverse=True)
    rng = np.random.default_rng(26122665)
    summary = {}
    for delta in (0., .05, .10):
        wins = unresolved = 0
        predicted = probability + delta * (position - .5)
        for _ in range(500):
            latent = (np.sqrt(.10) * rng.standard_normal(len(folds))[dates]
                      + np.sqrt(.30) * rng.standard_normal(segment_index.max() + 1)[segment_index]
                      + np.sqrt(.60) * rng.standard_normal(len(y)))
            synthetic = (ndtr(latent) < predicted).astype(int)
            try:
                evaluation = evaluate(synthetic, dates, folds, resamples)
            except (ArithmeticError, np.linalg.LinAlgError):
                evaluation = None
            if evaluation is None:
                unresolved += 1
            else:
                wins += evaluation[-1]
        summary[str(delta)] = {"positive": wins, "unresolved": unresolved, "draws": 500}
    return summary


def select(cases, mode):
    return [row for row in cases if row["reason"] == "included" and
            (mode == "broad" or row["primary_reason"] == "included")]


def compare(cases, mode):
    rows = select(cases, mode)
    counts = Counter((row["date"], row["target"]) for row in rows)
    report = {"rows": len(rows), "buzz": sum(row["target"] for row in rows),
              "groups": {day: [counts[day, 0], counts[day, 1]] for day in sorted({r["date"] for r in rows})}}
    if sum(min(count) >= 5 for count in report["groups"].values()) < 6 or sum(
            sum(count) for count in report["groups"].values() if min(count) >= 5) < 100:
        report["status"] = "insufficient group support"
        return report

    x, cue, binary = matrix(rows, mode)
    x, cue = np.array(x), np.array(cue)
    if mode == "broad":
        train_squares = set(range(x.shape[1]))
    else:
        train_squares = set(range(x.shape[1])) - binary
    dates, di = np.unique([row["date"] for row in rows], return_inverse=True)
    y = np.asarray([row["target"] for row in rows])
    resamples = np.random.default_rng(26122664).integers(0, len(dates), (2000, len(dates)))
    folds = []
    for index, day in enumerate(dates):
        if mode == "broad":
            # Both predecessor fields enter together, with no square on either addition.
            fold = Fold(x, cue, di, index, train_squares, True)
        else:
            fold = Fold(x, cue, di, index, train_squares, False)
        folds.append(fold)
    outcome = evaluate(y, di, folds, resamples)
    if outcome is None:
        report["status"] = "unresolved fold"
        return report
    probabilities, losses, delta, contrast, ci, ci_contrast, drops, passed = outcome
    report.update(status="positive" if passed else "criterion failed",
                  equal_loss=[float(np.mean([losses[f.hold, i].mean() for f in folds])) for i in (0, 1)],
                  pooled_loss=losses.mean(axis=0).tolist(), gain=float(delta.mean()),
                  gain_ci=ci.tolist(), contrast=float(contrast.mean()), contrast_ci=ci_contrast.tolist(),
                  brier=np.square(probabilities[:, :2] - y[:, None]).mean(axis=0).tolist(),
                  date_gain=dict(zip(dates, delta.tolist())), date_drop=dict(zip(dates, drops.tolist())))
    report["simulation"] = calibration(y, cue, di, folds, resamples, mode == "broad", outcome, rows)
    report["bins"] = []
    for i in (0, 1):
        p = probabilities[:, i]
        bins = np.minimum(np.floor(5 * p).astype(int), 4)
        report["bins"].append([[int(np.count_nonzero(bins == j)),
                                float(p[bins == j].mean()) if np.any(bins == j) else None,
                                float(y[bins == j].mean()) if np.any(bins == j) else None]
                               for j in range(5)])
    report["feature_support"] = {}
    for day, fold in zip(dates, folds):
        midpoint = float(np.median(cue[fold.fit, 0]))
        report["feature_support"][day] = [
            int(np.count_nonzero(cue[fold.hold, 0] < midpoint)),
            int(np.count_nonzero(cue[fold.hold, 0] == midpoint)),
            int(np.count_nonzero(cue[fold.hold, 0] > midpoint))]
    for row, probability in zip(rows, probabilities):
        row.setdefault("predictions", {})[mode] = probability.tolist()
        row.setdefault("errors", {})[mode] = [bool((p >= .5) != row["target"]) for p in probability[:2]]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("ledger", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    case_file = args.cases or args.ledger
    cases, stats = cases_from(args.input)
    days = sorted({case["date"] for case in cases})
    report = dict(
        input=dict(stats),
        reasons=dict(Counter(case["reason"] for case in cases)),
        primary_reasons=dict(Counter(case["primary_reason"] for case in cases if case["primary_reason"])),
        by_group={day: dict(Counter(case["reason"] for case in cases if case["date"] == day)) for day in days},
        discordant=sum(case.get("discordant", False) for case in cases),
        models={mode: compare(cases, mode) for mode in ("primary", "prefix", "broad")},
    )
    if case_file:
        case_file.write_text(json.dumps({"report": report, "cases": cases}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
