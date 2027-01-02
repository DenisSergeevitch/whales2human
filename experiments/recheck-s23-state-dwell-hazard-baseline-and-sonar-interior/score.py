"""Score the registered S23 state-age comparisons. Cases stay private."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

DIGEST = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
TAGS = set("sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a".split())
BASE = "Baseline"
ACTIVE = ("SON 05", "MFAS", "LFAS", "LFAS-DS")
YEARS = (2005, 2008, 2009, 2010)


def number(text):
    try:
        return float(text)
    except ValueError:
        return math.nan


def candidates(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S23 digest")
    tags = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["tagid"]
            seconds = float(row["sfromtot"])
            key = round(seconds)
            if tag not in TAGS or abs(key - seconds) > 0.01 or key % 60:
                raise ValueError(f"Invalid key: {tag} {seconds}")
            minute = key // 60
            if minute in tags[tag]:
                raise ValueError(f"Duplicate key: {tag} {minute}")
            state = number(row["state"])
            tags[tag][minute] = (state, number(row["depth"]), row["experiment"].strip())
    if set(tags) != TAGS:
        raise ValueError("Missing expected tag")
    eligible = []
    excluded = []
    for tag, table in sorted(tags.items()):
        previous = None
        age = None
        for minute, (state, depth, regime) in sorted(table.items()):
            valid = state in range(1, 7)
            contiguous = previous is not None and minute == previous[0] + 1
            if contiguous and regime == previous[2] and valid and previous[1] in range(1, 7):
                if previous[1] != state:
                    age = 1
                elif age is not None:
                    age += 1
            else:
                age = None
            previous = (minute, state, regime)
            window = [table.get(key) for key in range(minute - 4, minute + 2)]
            if regime not in (BASE, *ACTIVE):
                reason = "other_regime"
            elif None in window:
                reason = "coverage"
            elif any(row[2] != regime for row in window):
                reason = "regime_boundary"
            elif any(row[0] not in range(1, 7) for row in window):
                reason = "invalid_state"
            elif any(not math.isfinite(row[1]) or row[1] < 0 for row in window[:-1]):
                reason = "invalid_depth"
            elif age is None:
                reason = "left_censored"
            else:
                depths = [row[1] for row in window[:-1]]
                switches = sum(first[0] != second[0] for first, second in zip(window[:4], window[1:5]))
                mid_depth = sorted(depths)[2]
                phase = (depths[-1] - depths[0]) / 4
                cell = (tag, int(state), (mid_depth >= 100) + (mid_depth >= 500),
                        -1 if phase < -10 else 1 if phase > 10 else 0,
                        (age > 2) + (age > 5) + (age > 10))
                eligible.append({
                    "tag": tag, "year": 2000 + int(tag[2:4]), "minute": minute,
                    "regime": regime, "state": int(state), "age": age,
                    "depth": mid_depth, "phase": phase, "switches": switches,
                    "y": int(window[-1][0] != state), "cell": list(cell),
                })
                continue
            excluded.append([tag, minute, regime, reason])
    arms = defaultdict(set)
    for case in eligible:
        arms[tuple(case["cell"])].add(case["regime"] == BASE)
    for case in eligible:
        case["supported"] = len(arms[tuple(case["cell"])]) == 2
    return eligible, excluded


def predictors(row, panel, richer):
    clipped = min(2, max(-2, row["phase"] / 100))
    values = [1, *(row["state"] == code for code in range(2, 7)), row["switches"] / 4,
              math.log2(1 + row["depth"] / 100), clipped, abs(clipped),
              math.log2(1 + row["minute"] / 60)]
    age = math.log2(row["age"]) / 4
    if panel == "sonar":
        values.extend([age, *(row["regime"] == arm for arm in ACTIVE)])
        if richer:
            values.append(age * (row["regime"] != BASE))
    elif richer:
        values.append(age)
    return values


def weights(cases, panel):
    key = [(c["year"], panel == "sonar" and c["regime"] != BASE) for c in cases]
    cells = Counter(key)
    return np.asarray([1 / len(cells) / cells[group] for group in key])


def train(cases, panel, richer):
    features = np.asarray([predictors(row, panel, richer) for row in cases], dtype=float)
    outcomes = np.asarray([row["y"] for row in cases], dtype=float)
    weight = weights(cases, panel)
    penalty = np.full(features.shape[1], 0.001)
    penalty[0] = 0

    def objective(coef):
        logit = features @ coef
        value = weight @ (np.logaddexp(0, logit) - outcomes * logit)
        value += 0.5 * np.dot(penalty, coef ** 2)
        gradient = features.T @ (weight * (expit(logit) - outcomes)) + penalty * coef
        return value, gradient

    fit = minimize(objective, np.zeros(features.shape[1]), method="L-BFGS-B", jac=True,
                   options={"ftol": 1e-15, "gtol": 1e-10, "maxiter": 5000})
    if not fit.success or max(abs(objective(fit.x)[1])) > 2e-7:
        raise ValueError(f"Unusable {panel} fit: {fit.message}")
    return fit.x


def detail(records, panel):
    y = np.array([row["y"] for row in records])
    lean = np.array([row["lean"] for row in records])
    rich = np.array([row["rich"] for row in records])
    weight = weights(records, panel)
    simple_loss = float(weight @ (y - lean) ** 2)
    rich_loss = float(weight @ (y - rich) ** 2)
    return {"n": len(y), "changes": int(sum(y)), "lean": simple_loss, "rich": rich_loss,
            "gain": simple_loss - rich_loss, "lean_misses": int(sum((lean >= .5) != y)),
            "rich_misses": int(sum((rich >= .5) != y))}


def panel_result(panel, eligible):
    source = [c for c in eligible if (c["regime"] == BASE if panel == "baseline" else c["supported"])]
    comparison = Counter((c["year"], c["regime"] != BASE) for c in source)
    group = {year: [c for c in source if c["year"] == year] for year in YEARS
             if comparison[year, False] and (panel == "baseline" or comparison[year, True])}
    coverage = {year: [len(rows), sum(c["y"] for c in rows)] for year, rows in group.items()}
    if sum(0 < changes < n for n, changes in coverage.values()) < 3:
        return {"status": "inconclusive_coverage", "coverage": coverage}, []
    out = []
    for year, test in group.items():
        training = [c for other, rows in group.items() if other != year for c in rows]
        if len({c["y"] for c in training}) < 2:
            raise ValueError(f"Training without both outcomes in {year}")
        parameters = [train(training, panel, richer) for richer in (False, True)]
        for case in test:
            forecasts = [float(expit(np.dot(predictors(case, panel, richer), coef)))
                         for richer, coef in enumerate(parameters)]
            out.append(dict(case, lean=forecasts[0], rich=forecasts[1]))
    by_year = {year: detail([r for r in out if r["year"] == year], panel) for year in group}
    by_tag = {tag: detail([r for r in out if r["tag"] == tag], "baseline")
              for tag in sorted({r["tag"] for r in out})}
    by_regime = {regime: detail([r for r in out if r["regime"] == regime], "baseline")
                 for regime in sorted({r["regime"] for r in out})}
    headline = detail(out, panel)
    gains = [row["gain"] for row in by_year.values()]
    omitted = [(sum(gains) - gain) / (len(gains) - 1) for gain in gains]
    allocations = list(itertools.product((-1, 1), repeat=len(gains)))
    p = sum(sum(s * gain for s, gain in zip(signs, gains)) >= sum(gains) - 1e-12
            for signs in allocations) / len(allocations)
    status = "supported" if headline["gain"] >= 0.005 and min(omitted) > 0 else "not_supported"
    return dict(headline, status=status, coverage=coverage, by_year=by_year, by_tag=by_tag,
                by_regime=by_regime, sign_flip=p, omitted_range=[min(omitted), max(omitted)],
                year_range=[min(gains), max(gains)]), out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("case_path", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if (args.case_path is None) == (args.cases is None):
        parser.error("Give the case path positionally or with --cases.")
    cases = args.case_path if args.cases is None else args.cases
    if cases.resolve() == args.input.resolve():
        parser.error("The case file must differ from the source input.")
    eligible, excluded = candidates(args.input)
    counts = Counter((r["tag"], r["regime"], r["supported"]) for r in eligible)
    exclusion_counts = Counter(row[-1] for row in excluded)
    summaries, forecasts = {}, {}
    for panel in ("baseline", "sonar"):
        summaries[panel], forecasts[panel] = panel_result(panel, eligible)
    summary = dict(summaries, exclusions=exclusion_counts,
                   counts=[[*key, value] for key, value in sorted(counts.items())])
    payload = dict(summary=summary, eligible=eligible, excluded=excluded, forecasts=forecasts)
    cases.write_text(json.dumps(payload, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
