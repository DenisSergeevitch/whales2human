"""W01 ninth-click precursor order test on the pinned Pacific table."""
import argparse
import csv
import math
import os
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from runpy import run_path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
HAZARD = run_path(str(HERE / "w01_count_hazard.py"))
W01 = HAZARD["W01"]


def prefix_features(gaps):
    pace = W01["opening"](gaps)
    if pace is None:
        return None
    left, middle, latest, current = gaps[4:8]
    levels = [pace, sum(gaps[:8]), current, latest, min(left, middle), max(left, middle)]
    order = math.log(middle / left) if latest > max(left, middle) else 0.0
    return (*map(math.log, levels), float(current >= 0.100), order)


def load(path):
    rows = []
    inventory = Counter()
    for locator, (day, _, gaps) in enumerate(W01["source_rows"]("pacific", path), 2):
        if locator == 19264 or 21927 <= locator <= 21962:
            inventory["excluded dates"] += 1
            continue
        if not 1978 <= date.fromisoformat(day).year <= 2017:
            raise ValueError(f"Unexpected archive date in row {locator}")
        if len(gaps) < 8:
            inventory["short"] += 1
            continue
        features = prefix_features(gaps)
        if features is None:
            inventory["ineligible opening"] += 1
            continue
        changed = gaps[:8] + [0.201] * (len(gaps) - 6)
        if features != prefix_features(changed) or features != prefix_features(gaps[:8]):
            raise AssertionError(f"Future gap leakage at row {locator}")
        inventory["scored"] += 1
        rows.append((locator, day, int(len(gaps) <= 10), features))
    return rows, inventory


def forecast(rows):
    years = np.array([day[:4] for _, day, _, _ in rows])
    y = np.array([target for _, _, target, _ in rows])
    expanded = np.array([features for _, _, _, features in rows])
    probabilities = np.zeros((len(rows), 2))
    positive = 0
    folds = sorted(set(years))
    for year in folds:
        held = years == year
        for column, matrix in enumerate((expanded[:, :-1], expanded)):
            params = HAZARD["fit"](matrix[~held], y[~held])
            probabilities[held, column] = HAZARD["predict"](params, matrix[held])
            if column == 1 and params[2][-1] > 0:
                positive += 1
    probabilities = np.clip(probabilities, 1e-12, 1 - 1e-12)
    losses = -np.log2(np.where(y[:, None] == 1, probabilities, 1 - probabilities))
    return probabilities, losses, positive, len(folds)


def evaluate(rows, inventory, losses, positive, folds):
    groups = defaultdict(list)
    for (_, day, _, _), loss in zip(rows, losses):
        groups[day].append(loss)
    dates = sorted(groups)
    daily = np.array([np.mean(groups[day], axis=0) for day in dates])
    equal_date = daily.mean(axis=0)
    gains = daily[:, 0] - daily[:, 1]
    rng = np.random.default_rng(20261222)
    draws = rng.integers(0, len(gains), (9999, len(gains)))
    lo, hi = np.percentile(gains[draws].mean(axis=1), [2.5, 97.5])
    omit_date = [float(np.delete(gains, index).mean()) for index in range(len(gains))]
    years = np.array([day[:4] for day in dates])
    omit_year = [float(gains[years != year].mean()) for year in sorted(set(years))]
    largest_day = min(dates, key=lambda day: (-len(groups[day]), day))
    exposed = [day for _, day, _, features in rows if features[-1] != 0]
    exposed_dates = len(set(exposed))
    exposed_years = len({day[:4] for day in exposed})
    outcomes = Counter(target for _, _, target, _ in rows)
    adequate = (len(exposed) >= 30 and exposed_dates >= 12 and exposed_years >= 5
                and min(outcomes[0], outcomes[1]) >= 15)
    gain = float(equal_date[0] - equal_date[1])
    verdict = "INCONCLUSIVE"
    if adequate and gain >= 0.02 and min(lo, *omit_date, *omit_year) > 0 and positive / folds >= 0.75:
        verdict = "SUPPORT"
    elif adequate and hi < 0.02:
        verdict = "PRESPECIFIED GAIN RULED OUT"

    coverage = Counter((int(f[-2]), y, int(np.sign(f[-1]))) for _, _, y, f in rows)
    pooled = losses.mean(axis=0)
    improved = int(np.count_nonzero(losses[:, 0] > losses[:, 1]))
    worsened = int(np.count_nonzero(losses[:, 0] < losses[:, 1]))
    print("Rows:", sum(inventory.values()), dict(inventory))
    print(f"Targets <=2: {outcomes[1]}/{len(rows)}; {len(dates)} dates, {folds} years")
    print(f"Baseline {equal_date[0]:.9f}; expanded {equal_date[1]:.9f} bits/row (equal date)")
    print(f"Gain {gain:+.9f}; date interval [{lo:+.9f}, {hi:+.9f}]")
    print(f"Omit date [{min(omit_date):+.9f}, {max(omit_date):+.9f}]; "
          f"omit year [{min(omit_year):+.9f}, {max(omit_year):+.9f}]")
    print(f"Largest day {largest_day}: {len(groups[largest_day])} rows; "
          f"gain without it {omit_date[dates.index(largest_day)]:+.9f}")
    print(f"Pooled baseline {pooled[0]:.9f}; expanded {pooled[1]:.9f}; "
          f"rows improved/worsened/tied {improved}/{worsened}/{len(rows) - improved - worsened}")
    print(f"Nonzero order: {len(exposed)} rows on {exposed_dates} dates and "
          f"{exposed_years} years; coefficient positive {positive}/{folds}")
    for trigger in (0, 1):
        for target in (0, 1):
            counts = [coverage[trigger, target, sign] for sign in (-1, 0, 1)]
            print(f"Trigger {trigger}, target {target}, negative/zero/positive: {counts}")
    print(f"Decision: {verdict}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--audit-output", type=Path, help="New local row audit, outside Git")
    args = parser.parse_args()
    rows, inventory = load(args.source)
    probabilities, losses, positive, folds = forecast(rows)
    evaluate(rows, inventory, losses, positive, folds)
    if args.audit_output:
        with args.audit_output.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["row", "date", "near_end", "trigger_at_nine", "order",
                             "baseline_probability", "expanded_probability", "baseline_bits", "expanded_bits"])
            for (locator, day, y, features), p, loss in zip(rows, probabilities, losses):
                writer.writerow([locator, day, y, int(features[-2]), features[-1], *p, *loss])


if __name__ == "__main__":
    main()
