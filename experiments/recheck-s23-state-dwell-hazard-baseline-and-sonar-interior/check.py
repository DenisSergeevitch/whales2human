"""Independently reconstruct S23 opportunities and check the private score."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
from itertools import product
import json
from math import isfinite, log2
import os
from pathlib import Path
from statistics import mean, median

for thread_option in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[thread_option] = "1"
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

SHA = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
DEPLOYMENTS = {
    2005: ("sw05_196a", "sw05_199a", "sw05_199b", "sw05_199c"),
    2008: ("sw08_152a",),
    2009: ("sw09_141a", "sw09_142a", "sw09_153a", "sw09_160a"),
    2010: ("sw10_147a", "sw10_149a", "sw10_150a"),
}
SONARS = ["SON 05", "MFAS", "LFAS", "LFAS-DS"]
PERMITTED = ["Baseline", *SONARS]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_number(raw):
    try:
        return float(raw)
    except ValueError:
        return float("nan")


def reconstruct(source):
    data = source.read_bytes()
    require(hashlib.sha256(data).hexdigest() == SHA, "S23 digest mismatch")
    tag_year = {tag: year for year, tags in DEPLOYMENTS.items() for tag in tags}
    table = {}
    for row in csv.DictReader(data.decode("utf-8-sig").splitlines()):
        real_seconds = Decimal(row["sfromtot"])
        whole_seconds = round(real_seconds)
        key = (row["tagid"], whole_seconds // 60)
        require(key[0] in tag_year and whole_seconds % 60 == 0
                and abs(real_seconds - whole_seconds) <= Decimal(".01") and key not in table,
                f"Invalid, off-grid or duplicate key {key}")
        table[key] = (row["experiment"].strip(), parse_number(row["state"]), parse_number(row["depth"]))
    require({tag for tag, _ in table} == tag_year.keys(), "Missing deployment")

    minutes, exclusions = [], []
    for (tag, minute), (regime, label, _) in sorted(table.items()):
        reason = None
        locators = [(tag, minute + offset) for offset in (-4, -3, -2, -1, 0, 1)]
        if regime not in PERMITTED:
            reason = "other_regime"
        elif not all(key in table for key in locators):
            reason = "coverage"
        else:
            regimes, labels, depths = zip(*(table[key] for key in locators))
            if set(regimes) != {regime}:
                reason = "regime_boundary"
            elif not set(labels).issubset({1, 2, 3, 4, 5, 6}):
                reason = "invalid_state"
            elif not all(isfinite(d) and d >= 0 for d in depths[:5]):
                reason = "invalid_depth"
            else:
                first = minute
                while (tag, first - 1) in table and table[tag, first - 1][:2] == (regime, label):
                    first -= 1
                preceding = table.get((tag, first - 1))
                if preceding is None or preceding[0] != regime or preceding[1] not in {1, 2, 3, 4, 5, 6}:
                    reason = "left_censored"
        if reason:
            exclusions.append([tag, minute, regime, reason])
            continue
        age = minute - first + 1
        middle = median(depths[:5])
        rate = (depths[4] - depths[0]) * 0.25
        cell = [tag, int(label), sum(boundary <= middle for boundary in (100, 500)),
                int(rate > 10) - int(rate < -10), sum(boundary < age for boundary in (2, 5, 10))]
        minutes.append(dict(tag=tag, year=tag_year[tag], minute=minute, regime=regime, state=int(label),
                            age=age, depth=middle, phase=rate,
                            switches=sum(labels[i] != labels[i - 1] for i in range(1, 5)),
                            y=int(labels[5] != label), cell=cell))
    baseline_cells = {tuple(row["cell"]) for row in minutes if row["regime"] == "Baseline"}
    sonar_cells = {tuple(row["cell"]) for row in minutes if row["regime"] in SONARS}
    for row in minutes:
        row["supported"] = tuple(row["cell"]) in baseline_cells & sonar_cells
    return minutes, exclusions


def vector(row, panel, expanded):
    rate = np.clip(row["phase"] * .01, -2, 2)
    log_age = log2(row["age"]) * .25
    features = [1]
    features += [int(category == row["state"]) for category in [2, 3, 4, 5, 6]]
    features += [row["switches"] * .25, log2((100 + row["depth"]) / 100),
                 rate, abs(rate), log2((60 + row["minute"]) / 60)]
    if panel == "sonar":
        features += [log_age] + [int(protocol == row["regime"]) for protocol in SONARS]
        if expanded:
            features += [log_age if row["regime"] in SONARS else 0]
    elif expanded:
        features += [log_age]
    return features


def balance(rows, panel):
    blocks = [(row["year"], row["regime"] in SONARS if panel == "sonar" else False) for row in rows]
    sizes = {block: blocks.count(block) for block in set(blocks)}
    return np.array([1 / (len(sizes) * sizes[block]) for block in blocks])


def fit(rows, panel, expanded):
    inputs = np.stack([vector(r, panel, expanded) for r in rows])
    target = np.array([r["y"] for r in rows])
    weight = balance(rows, panel)
    penalty = np.diag([0] + [.001] * (inputs.shape[1] - 1))

    def function(parameters):
        margin = inputs @ parameters
        return np.dot(weight, np.logaddexp(0, (1 - 2 * target) * margin)) + parameters @ penalty @ parameters / 2

    def gradient(parameters):
        return (expit(inputs @ parameters) - target) * weight @ inputs + penalty @ parameters

    def hessian(parameters):
        margin = inputs @ parameters
        curvature = expit(margin) * expit(-margin) * weight
        return np.einsum("ki,k,kj->ij", inputs, curvature, inputs) + penalty

    fitted = minimize(function, np.zeros(inputs.shape[1]), method="trust-exact", jac=gradient,
                      hess=hessian, options={"gtol": 1e-10, "maxiter": 500})
    require(max(abs(gradient(fitted.x))) < 2e-8, f"Checker fit unusable: {fitted.message}")
    return fitted.x


def compare_summary(expected, actual, path):
    if isinstance(expected, dict):
        require(actual.keys() == expected.keys(), f"Summary keys differ at {path}")
        for key in expected:
            compare_summary(expected[key], actual[key], f"{path}.{key}")
    elif isinstance(expected, list):
        require(len(actual) == len(expected), f"Summary length differs at {path}")
        for i, (want, have) in enumerate(zip(expected, actual)):
            compare_summary(want, have, f"{path}[{i}]")
    elif isinstance(expected, float):
        require(isfinite(actual) and abs(expected - actual) < 1e-6, f"Numerical disagreement at {path}")
    else:
        require(expected == actual, f"Case or count disagreement at {path}")


def results(rows, panel):
    prediction_accuracy = {}
    for name in ("lean", "rich"):
        errors = [(row[name] - row["y"]) ** 2 for row in rows]
        prediction_accuracy[name] = float(balance(rows, panel) @ errors)
        prediction_accuracy[name + "_misses"] = sum(int(row[name] >= .5) != row["y"] for row in rows)
    return dict(prediction_accuracy, n=len(rows), changes=sum(r["y"] for r in rows),
                gain=prediction_accuracy["lean"] - prediction_accuracy["rich"])


def check_panel(minutes, panel, reference, expected):
    source = [row for row in minutes
              if row["supported"] and panel == "sonar" or panel == "baseline" and row["regime"] == "Baseline"]
    groups = {year: [r for r in source if r["year"] == year] for year in DEPLOYMENTS}
    groups = {year: rows for year, rows in groups.items() if rows and
              (panel == "baseline" or len({row["regime"] == "Baseline" for row in rows}) == 2)}
    coverage = {str(year): [len(rows), sum(row["y"] for row in rows)] for year, rows in groups.items()}
    if sum(len({r["y"] for r in cases}) == 2 for cases in groups.values()) < 3:
        require(not reference, f"Unexpected {panel} forecasts")
        compare_summary(dict(status="inconclusive_coverage", coverage=coverage), expected, panel)
        print(f"{panel}: verified unavailable on {len(coverage)} eligible years")
        return
    lookups = {(r["tag"], r["minute"]): r for r in reference}
    require(len(reference) == len(lookups), "Duplicate scored case")
    records = []
    biggest = 0
    for year, evaluation in groups.items():
        training = [row for other, rows in groups.items() if other != year for row in rows]
        simple, expanded = (fit(training, panel, richer) for richer in (False, True))
        for row in evaluation:
            prior = lookups.pop((row["tag"], row["minute"]))
            require({k: v for k, v in prior.items() if k not in {"lean", "rich"}} == row, "Forecast case differs")
            first = float(expit(simple @ vector(row, panel, False)))
            second = float(expit(expanded @ vector(row, panel, True)))
            biggest = max(biggest, abs(prior["lean"] - first), abs(prior["rich"] - second))
            records.append(dict(row, lean=first, rich=second))
    require(not lookups and biggest < 1e-5, "Prediction count or probability check failed")
    years = {str(year): results([row for row in records if row["year"] == year], panel) for year in groups}
    tags = {tag: results([row for row in records if row["tag"] == tag], "baseline")
            for tag in {r["tag"] for r in records}}
    regimes = {arm: results([row for row in records if row["regime"] == arm], "baseline")
               for arm in {r["regime"] for r in records}}
    overall = results(records, panel)
    gains = [results_["gain"] for results_ in years.values()]
    omitted = [mean(gains[:i] + gains[i + 1:]) for i in range(len(gains))]
    scores = [mean([gain * sign for gain, sign in zip(gains, signs)])
              for signs in product((1, -1), repeat=len(gains))]
    fraction = sum(value >= mean(gains) - 1e-12 / len(gains) for value in scores) / len(scores)
    status = "supported" if overall["gain"] >= .005 and min(omitted) > 0 else "not_supported"
    computed = dict(overall, status=status, by_year=years, by_tag=tags, by_regime=regimes, coverage=coverage,
                    sign_flip=fraction, omitted_range=[min(omitted), max(omitted)], year_range=[min(gains), max(gains)])
    compare_summary(computed, expected, panel)
    print(f"{panel}: {len(records)} forecasts, Brier {overall['lean']:.8f} / {overall['rich']:.8f}, "
          f"maximum probability difference {biggest:.2g}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("case_path", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if (args.case_path is None) == (args.cases is None):
        parser.error("Give the case path positionally or with --cases.")
    cases = args.case_path if args.cases is None else args.cases
    minutes, exclusions = reconstruct(args.input)
    private = json.loads(cases.read_text(encoding="utf-8"))
    require(minutes == private["eligible"], "Eligible case reconstruction differs")
    require(exclusions == private["excluded"], "Exclusion audit differs")
    tally = Counter((r["tag"], r["regime"], r["supported"]) for r in minutes)
    require([list(key) + [tally[key]] for key in sorted(tally)] == private["summary"]["counts"],
            "Per-tag coverage differs")
    require(Counter(row[-1] for row in exclusions) == private["summary"]["exclusions"],
            "Exclusion counts differ")
    for panel in ("baseline", "sonar"):
        check_panel(minutes, panel, private["forecasts"][panel], private["summary"][panel])
    print(f"PASS: {len(minutes)} eligible and {len(exclusions)} excluded anchors independently reproduced")


if __name__ == "__main__":
    main()
