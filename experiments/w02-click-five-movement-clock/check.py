"""Independently recount decisions and fit the clock forecasts by Newton iteration."""
import argparse
import importlib.util
import math
import sys
from pathlib import Path
from statistics import median

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)

import numpy as np
from scipy.special import expit


def recount(rows, calls, traces):
    cases, excluded = [], []
    for entry in rows:
        locator = int(entry["dialogue_row"])
        call = calls[locator - 2]
        tag = entry["tag"]
        assert call["Whale"] == "1" and call["REC"].startswith(tag) and int(call["nClicks"]) >= 5
        begin = float(call["TsTo"])
        gaps = [float(call[f"ICI{k}"]) for k in (1, 2, 3, 4)]
        if not math.isfinite(begin) or begin < 0 or any(not math.isfinite(g) or g <= 0 for g in gaps):
            excluded.append((locator, "invalid click clock"))
            continue
        span = sum(gaps)
        last = begin + span
        idx = int(last * 10)
        before_first = int(begin * 10) - int((begin * 10).is_integer())
        before_fifth = int(last * 10) - int((last * 10).is_integer())
        early = round((begin - 1) * 10)
        raw, faults = traces[tag]
        left = early - 54
        right = idx + 12050
        masked = any(round(a * 10) < right and round(b * 10) >= left for a, b in faults)
        if left < 0 or right > len(raw) or masked or not all(map(math.isfinite, raw[left:right])):
            excluded.append((locator, "pressure coverage"))
            continue

        def level(j):
            return median(raw[j-4:j+1])

        if level(idx) <= 10:
            excluded.append((locator, "depth at click five"))
            continue
        run = 0
        away = 1
        for j in range(idx, right):
            run = run + 1 if level(j) <= 10 else 0
            if run == 50:
                away = int(j - 49 >= idx + 12000)
                break
        vector = []
        for endpoint in (early, before_first, before_fifth):
            value = level(endpoint)
            vector.extend((value, (value - level(endpoint - 50)) / 5))
        vector.append(int(span < 0.5))
        assert away == int(entry["away"])
        assert vector[-1] == int(entry["fast"])
        assert int(vector[1] >= 0.9) == int(entry["descending"])
        cases.append((entry["date"], locator, away, vector))
    return cases, excluded


def newton(train, outcome, test):
    beta = np.zeros(train.shape[1])
    penalty = np.eye(len(beta))
    penalty[0, 0] = 0
    for _ in range(50):
        p = expit(train @ beta)
        gradient = train.T @ (p - outcome) + penalty @ beta
        if max(abs(gradient)) < 1e-10:
            return expit(test @ beta)
        hessian = train.T @ ((p * (1 - p))[:, None] * train) + penalty
        beta -= np.linalg.solve(hessian, gradient)
    raise ValueError("Newton fit did not converge")


def compare(first, second):
    if isinstance(first, float):
        assert abs(first - second) < 1e-7, (first, second)
    elif isinstance(first, dict):
        assert first.keys() == second.keys()
        for key in first:
            compare(first[key], second[key])
    elif isinstance(first, (list, tuple)):
        assert len(first) == len(second)
        for left, right in zip(first, second):
            compare(left, right)
    else:
        assert first == second, (first, second)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    manifest, calls, traces = score.inputs(parser.parse_args().data)
    cases, rejected = score.reconstruct(manifest, calls, traces)
    other_cases, other_rejected = recount(manifest, calls, traces)
    assert rejected == other_rejected
    compare(cases, other_cases)
    primary = score.report(cases, rejected, manifest)
    independent = score.report(other_cases, other_rejected, manifest, newton)
    compare(primary, independent)
    print(f"CHECK_PASS {len(cases)}/{len(manifest)} trips; {len(primary['folds'])} dates; {primary['verdict']}")
