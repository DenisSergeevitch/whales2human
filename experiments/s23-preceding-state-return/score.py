"""Score five-minute returns to the preceding S23 state. Keep cases private."""

from collections import Counter, defaultdict
import csv
import hashlib
from itertools import product
import json
import math
import os
from pathlib import Path
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

DIGEST = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
TAGS = set("sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a".split())
YEARS = (2005, 2008, 2009, 2010)
VALID = range(1, 7)


def number(text):
    try:
        return float(text)
    except ValueError:
        return math.nan


def read_tags(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S23 digest")
    tags = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            seconds = float(row["sfromtot"])
            if not math.isfinite(seconds) or seconds < 0:
                raise ValueError("Invalid elapsed seconds")
            rounded = round(seconds)
            minute = rounded // 60
            tag = row["tagid"]
            if abs(rounded - seconds) > 0.01 or rounded % 60 or minute in tags[tag]:
                raise ValueError("Invalid or duplicate minute key")
            tags[tag][minute] = (number(row["state"]), number(row["depth"]), row["experiment"].strip())
    if set(tags) != TAGS:
        raise ValueError("Unexpected tag set")
    return tags


def opportunities(tags):
    cases = []
    for tag, rows in sorted(tags.items()):
        for k, (b, _, current_regime) in sorted(rows.items()):
            if k - 1 not in rows:
                continue
            a, _, previous_regime = rows[k - 1]
            if a not in VALID or b not in VALID or a == b:
                continue
            case = {"tag": tag, "k": k, "year": 2000 + int(tag[2:4]), "reason": None}
            cases.append(case)
            start = k - 1
            while start - 1 in rows and rows[start - 1][0] == a:
                start -= 1
            if start - 1 not in rows or rows[start - 1][0] not in VALID:
                case["reason"] = "unseen entry"
                continue
            history = [rows.get(t) for t in range(k - 4, k + 1)]
            if any(row is None or row[0] not in VALID for row in history):
                case["reason"] = "history coverage"
                continue
            depths = [row[1] for row in history]
            regimes = (previous_regime, current_regime)
            if any(not math.isfinite(d) or d < 0 for d in depths) or any(r.upper() in ("", "NA") for r in regimes):
                case["reason"] = "invalid covariate"
                continue
            followup = [rows.get(t) for t in range(k + 1, k + 6)]
            if any(row is None or row[0] not in VALID for row in followup):
                case["reason"] = "follow-up coverage"
                continue
            switches = sum(left[0] != right[0] for left, right in zip(history, history[1:]))
            phase = max(-2, min(2, (depths[-1] - depths[0]) / 400))
            case.update(
                y=int(any(row[0] == a for row in followup)),
                pair=[int(a), int(b)],
                regimes=list(regimes),
                stable=all(rows[t][2] == current_regime for t in range(start, k + 6)),
                duration=k - start,
                terms=[switches / 4, math.log2(1 + sorted(depths)[2] / 100), phase,
                       abs(phase), math.log2(1 + k / 60)],
            )
    return cases


def matrix(cases, training, expanded):
    categories = [sorted({case["regimes"][i] for case in training}) for i in range(2)]
    pairs = [(a, b) for a in VALID for b in VALID if a != b]
    features = []
    for case in cases:
        row = [1, *(case["pair"] == list(pair) for pair in pairs)]
        row.extend(case["regimes"][i] == label for i, labels in enumerate(categories) for label in labels)
        row.extend(case["terms"])
        if expanded:
            row.append(math.log2(case["duration"]) / 4)
        features.append(row)
    return np.asarray(features, dtype=float)


def fit(train, test, expanded):
    x = matrix(train, train, expanded)
    y = np.asarray([case["y"] for case in train])
    counts = Counter(case["year"] for case in train)
    w = np.asarray([1 / (len(counts) * counts[case["year"]]) for case in train])

    def objective(beta):
        z = x @ beta
        penalty = beta.copy()
        penalty[0] = 0
        loss = w @ (np.logaddexp(0, z) - y * z) + 0.0005 * (penalty @ penalty)
        gradient = x.T @ (w * (expit(z) - y)) + 0.001 * penalty
        return loss, gradient

    fit_result = minimize(objective, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B",
                          options={"ftol": 1e-14, "gtol": 1e-10, "maxiter": 1000})
    if not fit_result.success or not np.isfinite(fit_result.x).all():
        raise ValueError(fit_result.message)
    return expit(matrix(test, train, expanded) @ fit_result.x).tolist()


def losses(group):
    return [math.fsum((row[key] - row["y"]) ** 2 for row in group) / len(group)
            for key in ("baseline", "expanded")]


def score(cases):
    eligible = [case for case in cases if case["reason"] is None]
    groups = {year: [case for case in eligible if case["year"] == year] for year in YEARS}
    for year, group in groups.items():
        exclusions = dict(sorted(Counter(case["reason"] for case in cases
                                         if case["year"] == year and case["reason"]).items()))
        print(f"{year} eligible={len(group)} returns={sum(case['y'] for case in group)} "
              f"stable={sum(case['stable'] for case in group)} exclusions={exclusions}")
    if any(len(group) < 10 or {case["y"] for case in group} != {0, 1} for group in groups.values()):
        print("Verdict: inconclusive coverage")
        return
    predictions = {}
    try:
        for year, test in groups.items():
            train = [row for row in eligible if row["year"] != year]
            predictions[year] = fit(train, test, False), fit(train, test, True)
    except ValueError as exc:
        print(f"Verdict: inconclusive fit ({exc})")
        return

    yearly = []
    stable_losses = []
    total_misses = [0, 0]
    for year, group in groups.items():
        for row, p_base, p_age in zip(group, *predictions[year]):
            row.update(baseline=p_base, expanded=p_age)
        rates = losses(group)
        yearly.append(rates)
        misses = [sum((row[key] >= 0.5) != row["y"] for row in group) for key in ("baseline", "expanded")]
        total_misses = [a + b for a, b in zip(total_misses, misses)]
        print(f"{year} baseline={rates[0]:.8f} expanded={rates[1]:.8f} gain={rates[0]-rates[1]:+.8f} "
              f"misses={misses[0]}/{misses[1]}")
        stable_group = [case for case in group if case["stable"]]
        if stable_group:
            stable_rates = losses(stable_group)
            stable_losses.append(stable_rates)
            print(f"{year} stable gain={stable_rates[0]-stable_rates[1]:+.8f} "
                  f"stable returns={sum(case['y'] for case in stable_group)}")
    gains = [base - expanded for base, expanded in yearly]
    omissions = [(math.fsum(gains[:i] + gains[i + 1:]) / 3) for i in range(4)]
    observed = math.fsum(gains)
    tail = sum(math.fsum(value * sign for value, sign in zip(gains, signs)) >= observed
               for signs in product((-1, 1), repeat=4))
    print(f"Eligible={len(eligible)} returns={sum(case['y'] for case in eligible)} "
          f"candidates={len(cases)} misses={total_misses[0]}/{total_misses[1]}")
    mean_base, mean_plus = (math.fsum(values) / 4 for values in zip(*yearly))
    print(f"Mean baseline={mean_base:.8f} expanded={mean_plus:.8f} gain={observed/4:+.8f} sign-flips={tail}/16")
    print("Omission gains: " + ", ".join(f"{year} {gain:+.8f}" for year, gain in zip(YEARS, omissions)))
    stable_base, stable_plus = (math.fsum(values) / len(values) for values in zip(*stable_losses)) if stable_losses else (math.nan, math.nan)
    print(f"Stable n={sum(case['stable'] for case in eligible)} baseline={stable_base:.8f} "
          f"expanded={stable_plus:.8f} gain={stable_base-stable_plus:+.8f}")
    print("Verdict: " + ("retrospective improvement" if observed / 4 >= 0.005 and min(omissions) > 0
                         else "registered improvement unsupported"))


if __name__ == "__main__":
    input_path, ledger_path = map(Path, sys.argv[1:])
    all_cases = opportunities(read_tags(input_path))
    score(all_cases)
    with ledger_path.open("w", encoding="utf-8", newline="\n") as ledger:
        json.dump(all_cases, ledger, allow_nan=False, indent=1)
        ledger.write("\n")
