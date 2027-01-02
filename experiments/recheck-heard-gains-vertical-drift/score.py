"""Forecast next-minute absolute drift change and audit the acoustic count."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import isfinite, sqrt
import os
from pathlib import Path
import random

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from openpyxl import load_workbook

INPUT_HASH = "3900002181b1112f21e3ae80bd95bcb3e65a5cbaba31ecc92147f47828123b10"
PRIMARY_MODELS = ("history", "history_gain", "acoustic", "forecast", "late")
DETECT_MODELS = ("history", "acoustic")
T_LIMITS = (0, 12.706205, 4.302653, 3.182446, 2.776445, 2.570582, 2.446912, 2.364624)


def number(value):
    try:
        value = float(value)
    except (ValueError, TypeError):
        return np.nan
    return value if isfinite(value) else np.nan


def read_input(path):
    if sha256(path.read_bytes()).hexdigest() != INPUT_HASH:
        raise ValueError("Workbook hash differs from the registered input")
    book = load_workbook(path, read_only=True, data_only=True)
    tag = dive = None
    diving = defaultdict(list)
    missing = []
    try:
        sheet = book.active
        for line, row in enumerate(sheet.iter_rows(min_row=2, max_col=8, values_only=True), 2):
            if not any(value is not None for value in row):
                continue
            tag, dive = row[0] or tag, row[1] or dive
            if tag is None or dive is None:
                missing.append([line, "missing tag or dive"])
                continue
            minute = number(row[2])
            herd = number(row[3]) - 1
            if herd < 0 or (isfinite(herd) and not herd.is_integer()):
                herd = np.nan
            diving[(str(tag), str(dive))].append(
                (minute, herd, number(row[4]), number(row[6]), number(row[7]))
            )
    finally:
        book.close()

    valid = {}
    for key, values in diving.items():
        columns = np.array(values).T
        if not np.array_equal(columns[0], np.arange(1, len(values) + 1)):
            missing.append([*key, "nonconsecutive minute indices", len(values)])
        else:
            valid[key] = columns[1:]
    return valid, sum(map(len, diving.values())), missing


def opportunities(dives):
    primary, detect, excluded = [], [], []
    for (tag, dive), values in dives.items():
        heard, level, pause, depth = values
        for i in range(len(heard)):
            name = [tag, dive, i + 1]
            group = tag[:8]
            t = i + 1
            if i == 0:
                excluded.append([*name, "detectability", "no previous minute"])
            else:
                step = depth[i] - depth[i - 1]
                history = [t, t * t, heard[i - 1], depth[i - 1], step, pause[i - 1], level[i - 1]]
                acoustic = [pause[i] - pause[i - 1], level[i] - level[i - 1]]
                if np.isfinite([*history, *acoustic, heard[i]]).all():
                    detect.append((name, group, heard[i], [history, history + acoustic]))
                else:
                    excluded.append([*name, "detectability", "missing required field"])
            if i < 2 or i + 2 >= len(heard):
                if i < 2:
                    excluded.append([*name, "primary", "fewer than two preceding minutes"])
                if i + 2 >= len(heard):
                    reason = "requires t+2" if i + 1 < len(heard) else "missing target minute"
                    excluded.append([*name, "primary", reason])
                continue
            older_step = depth[i - 1] - depth[i - 2]
            change = depth[i + 1] - depth[i] - step
            history = [t, t * t, heard[i - 1], depth[i], older_step, step, abs(step), abs(step - older_step)]
            acoustic = history + [pause[i - 1], pause[i], level[i - 1], level[i]]
            if not np.isfinite([*acoustic, change, *heard[i:i + 3]]).all():
                excluded.append([*name, "primary", "missing required field"])
                continue
            gain = max(0, heard[i] - heard[i - 1])
            late = max(0, heard[i + 2] - heard[i + 1])
            primary.append((name, group, abs(change), [
                history, history + [gain], acoustic, acoustic + [gain], acoustic + [late]
            ]))
    return primary, detect, excluded


def ridge(x_train, y_train, x_test):
    center = x_train.mean(axis=0)
    spread = x_train.std(axis=0)
    varies = spread > 0
    x = (x_train[:, varies] - center[varies]) / spread[varies]
    coefficients = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ (y_train - y_train.mean()))
    predictions = y_train.mean() + ((x_test[:, varies] - center[varies]) / spread[varies]) @ coefficients
    physical = np.zeros(x_train.shape[1])
    physical[varies] = coefficients / spread[varies]
    return np.maximum(0, predictions), physical


def evaluate(rows, names, omitted=None):
    kept = [row for row in rows if row[1] != omitted]
    if not kept:
        raise ValueError("No eligible windows")
    groups = np.array([row[1] for row in kept])
    dates = sorted(set(groups))
    if len(dates) < 2:
        raise ValueError("At least two eligible dates are required")
    y = np.array([row[2] for row in kept])
    predictions = np.empty((len(y), len(names)))
    slopes = {}
    for model_index, model in enumerate(names):
        x = np.array([row[3][model_index] for row in kept])
        slopes[model] = {}
        for date in dates:
            test = groups == date
            fitted, coefficient = ridge(x[~test], y[~test], x[test])
            predictions[test, model_index] = fitted
            slopes[model][date] = coefficient.tolist()
    errors = np.abs(predictions - y[:, None])
    mae = {date: errors[groups == date].mean(axis=0).tolist() for date in dates}
    positive = Counter(row[1] for row in kept if len(names) == len(PRIMARY_MODELS) and row[3][3][-1] > 0)
    counts = Counter(groups)
    return {
        "models": list(names),
        "mae": np.array(list(mae.values())).mean(axis=0).tolist(),
        "dates": {
            date: {"n": counts[date], "positive": positive[date], "mae": mae[date]}
            for date in dates
        },
        "slopes": slopes,
    }, kept, predictions


def primary_report(rows, details=False):
    try:
        full, kept, pred = evaluate(rows, PRIMARY_MODELS)
    except ValueError:
        if len({row[1] for row in rows}) >= 2:
            raise
        return {"verdict": "coverage"}, []
    supported = sum(0 < row["positive"] < row["n"] for row in full["dates"].values())
    largest = min(full["dates"], key=lambda date: (-full["dates"][date]["positive"], date))
    baseline, forward, late = full["mae"][2:]
    gain = (baseline - forward) / baseline if baseline else 0
    slope = np.mean([coef[-1] for coef in full["slopes"]["forecast"].values()])
    smaller = None
    if len(full["dates"]) >= 3:
        smaller, _, _ = evaluate(rows, PRIMARY_MODELS, omitted=largest)
    if supported < 6:
        verdict = "coverage"
    elif (slope > 0 and gain >= 0.05 and forward < late and
          smaller["mae"][3] < min(smaller["mae"][2], smaller["mae"][4])):
        verdict = "candidate"
    else:
        verdict = "fails"
    result = {
        "verdict": verdict, "supported_dates": supported, "largest_date": largest,
        "gain": gain, "mean_gain_slope": float(slope), "full": full, "without_largest": smaller,
    }
    private = []
    if details:
        intervals = {}
        for model in ("acoustic", "late"):
            ref = PRIMARY_MODELS.index(model)
            differences = np.array([row["mae"][ref] - row["mae"][3] for row in full["dates"].values()])
            mean = differences.mean()
            half = T_LIMITS[len(differences) - 1] * differences.std(ddof=1) / sqrt(len(differences))
            intervals[model] = [float(mean), float(mean - half), float(mean + half)]
        result["paired_intervals"] = intervals
        for row, forecasts in zip(kept, pred):
            errors = np.abs(forecasts - row[2])
            losses = [m for m in ("acoustic", "late") if errors[3] >= errors[PRIMARY_MODELS.index(m)]]
            private.append(dict(case=row[0], date=row[1], target=row[2], gain=row[3][3][-1],
                                late=row[3][4][-1], predictions=forecasts.tolist(), ties_or_loses=losses))
    return result, private


def calibration(dives, draws=200):
    results = {effect: Counter() for effect in (0, 10, 5)}
    rng = random.Random(281451)
    for _ in range(draws):
        rotated = {}
        for key, values in dives.items():
            shifted = values.copy()
            if len(values[0]) > 1:
                shifted[0] = np.roll(values[0], rng.randint(1, len(values[0]) - 1))
            rotated[key] = shifted
        rows, _, _ = opportunities(rotated)
        for effect, counts in results.items():
            planted = [(name, date, y + effect * models[3][-1], models) for name, date, y, models in rows]
            result, _ = primary_report(planted)
            counts[result["verdict"]] += 1
    return {str(effect): {name: counts[name] for name in ("candidate", "fails", "coverage")}
            for effect, counts in results.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path, help="write the private case and exclusion ledger")
    args = parser.parse_args()
    dives, n, broken = read_input(args.input)
    calibrated = calibration(dives)
    rows, detection, excluded = opportunities(dives)
    primary, cases = primary_report(rows, details=True)
    detectability, kept, pred = evaluate(detection, DETECT_MODELS)
    detect_cases = [
        dict(case=row[0], date=row[1], target=row[2], predictions=estimate.tolist())
        for row, estimate in zip(kept, pred)
    ]
    totals = Counter(item[-1] for item in excluded if item[-2] == "primary")
    report = {
        "source_minutes": n, "valid_dives": len(dives), "invalid_dive_entries": len(broken),
        "primary_n": len(rows), "detectability_n": len(detection), "primary_exclusions": dict(totals),
        "calibration": calibrated, "primary": primary, "detectability": detectability,
    }
    if args.cases:
        args.cases.write_text(
            json.dumps({"report": report, "primary": cases, "detectability": detect_cases,
                        "missing": broken, "excluded": excluded}, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
