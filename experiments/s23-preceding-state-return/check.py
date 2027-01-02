"""Recount S23 from contiguous runs and verify the fitted probabilities with Newton equations."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
from itertools import groupby
import json
import math
import os
from pathlib import Path
from statistics import median, mean
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import root
from scipy.special import expit

EXPECTED = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
EXPECTED_TAGS = set("sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a".split())


def parse_number(value):
    try:
        return float(value)
    except ValueError:
        return float("nan")


def reconstruct(source):
    if hashlib.sha256(source.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Unexpected source")
    by_tag = defaultdict(list)
    with source.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            elapsed = Decimal(row["sfromtot"])
            if not elapsed.is_finite() or elapsed < 0:
                raise ValueError("Invalid clock")
            whole = round(elapsed)
            if abs(elapsed - whole) > Decimal("0.01") or whole % 60:
                raise ValueError("Invalid clock grid")
            by_tag[row["tagid"]].append((whole // 60, parse_number(row["state"]),
                                       parse_number(row["depth"]), row["experiment"].strip()))
    if set(by_tag) != EXPECTED_TAGS:
        raise ValueError("Tag inventory mismatch")
    for tag, rows in by_tag.items():
        rows.sort()
        if len({row[0] for row in rows}) != len(rows):
            raise ValueError("Duplicate clock minute")
        year = 2000 + int(tag[2:4])
        for _, continuous in groupby(enumerate(rows), key=lambda item: item[1][0] - item[0]):
            segment = [row for _, row in continuous]
            states = [row[1] for row in segment]
            runs = [(state, list(indices)) for state, indices in
                    groupby(range(len(segment)), key=states.__getitem__)]
            for i, ((a, prior), (b, present)) in enumerate(zip(runs, runs[1:])):
                if a not in range(1, 7) or b not in range(1, 7):
                    continue
                j = present[0]
                k, _, _, exposure = segment[j]
                before = segment[j - 1][3]
                case = {"tag": tag, "k": k, "year": year, "reason": None}
                if i == 0 or runs[i - 1][0] not in range(1, 7):
                    case["reason"] = "unseen entry"
                elif j < 4 or any(state not in range(1, 7) for state in states[j - 4:j + 1]):
                    case["reason"] = "history coverage"
                else:
                    depth = [row[2] for row in segment[j - 4:j + 1]]
                    if any(not math.isfinite(d) or d < 0 for d in depth) or {before.upper(), exposure.upper()} & {"NA", ""}:
                        case["reason"] = "invalid covariate"
                    elif j + 5 >= len(states) or any(s not in range(1, 7) for s in states[j + 1:j + 6]):
                        case["reason"] = "follow-up coverage"
                    else:
                        n_changes = sum(states[q] != states[q - 1] for q in range(j - 3, j + 1))
                        velocity = float(np.clip((depth[-1] - depth[0]) / 400, -2, 2))
                        case.update(
                            y=int(a in states[j + 1:j + 6]),
                            pair=[int(a), int(b)],
                            regimes=[before, exposure],
                            stable=len({row[3] for row in segment[prior[0]:j + 6]}) == 1,
                            duration=len(prior),
                            terms=[n_changes / 4, math.log2(1 + median(depth) / 100), velocity,
                                   abs(velocity), math.log2(1 + k / 60)],
                        )
                yield case


def refit(training, evaluation, with_length):
    pairs = sorted({tuple(c["pair"]) for c in training})
    exposures = [sorted({c["regimes"][side] for c in training}) for side in range(2)]

    def vector(case):
        row = [1, *case["terms"]]
        row.extend(tuple(case["pair"]) == pair for pair in pairs)
        for side in range(2):
            row.extend(case["regimes"][side] == label for label in exposures[side])
        if with_length:
            row.append(math.log2(case["duration"]) / 4)
        return row

    x = np.array([vector(c) for c in training], dtype=float)
    target = np.array([c["y"] for c in training])
    population = Counter(c["year"] for c in training)
    weights = np.array([1 / len(population) / population[c["year"]] for c in training])
    penalty = np.full(x.shape[1], 0.001)
    penalty[0] = 0

    def equations(beta):
        probability = expit(x @ beta)
        gradient = x.T @ ((probability - target) * weights) + penalty * beta
        curvature = weights * probability * (1 - probability)
        hessian = (x.T * curvature) @ x + np.diag(penalty)
        return gradient, hessian

    solution = root(equations, np.zeros(x.shape[1]), jac=True, tol=1e-11)
    if not np.isfinite(solution.x).all() or max(abs(equations(solution.x)[0])) > 1e-9:
        raise ValueError("Independent equations did not converge")
    return expit(np.array([vector(c) for c in evaluation], dtype=float) @ solution.x)


def verify(source, ledger):
    read_back = json.loads(ledger.read_text(encoding="utf-8"))
    expected = sorted(reconstruct(source), key=lambda case: (case["tag"], case["k"]))
    expected_core = [{key: value for key, value in case.items() if key not in ("baseline", "expanded")}
                     for case in read_back]
    if expected != expected_core:
        raise AssertionError("Independent eligibility, covariates or outcomes differ")
    eligible = [case for case in expected if case["reason"] is None]
    years = (2005, 2008, 2009, 2010)
    groups = {year: [case for case in eligible if case["year"] == year] for year in years}
    if any(len(group) < 10 or {case["y"] for case in group} != {0, 1} for group in groups.values()):
        if any("baseline" in case or "expanded" in case for case in read_back):
            raise AssertionError("Coverage gate did not stop the fit")
        print(f"Independent recount agrees: {len(eligible)}/{len(expected)} eligible, inconclusive coverage")
        return
    predicted = {(case["tag"], case["k"]): case for case in read_back if case["reason"] is None}
    year_losses = {False: [], True: []}
    max_error = 0.0
    for year, test in groups.items():
        train = [case for case in eligible if case["year"] != year]
        for with_length, key in ((False, "baseline"), (True, "expanded")):
            reference = refit(train, test, with_length)
            saved = [predicted[case["tag"], case["k"]][key] for case in test]
            max_error = max(max_error, max(abs(reference - saved)))
            year_losses[with_length].append(mean((p - case["y"]) ** 2 for p, case in zip(reference, test)))
    if max_error > 2e-6:
        raise AssertionError(f"Scored probabilities differ by {max_error:.3g}")
    base = mean(year_losses[False])
    full = mean(year_losses[True])
    print(f"Independent recount and Newton refit agree: {len(eligible)}/{len(expected)} eligible, "
          f"{sum(case['y'] for case in eligible)} returns")
    print(f"Independent Brier: baseline={base:.8f} expanded={full:.8f} gain={base-full:+.8f} "
          f"max probability error={max_error:.3g}")


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
