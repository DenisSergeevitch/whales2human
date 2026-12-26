"""Refit both T-2937 opener models in every missing-label completion."""
import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

HERE = Path(__file__).parent
PARENT_BOUNDS = "128ba4ea232a97924f07e60bdb252767b3d173c4"
PARENT_RESULT = "3963c5a2bdf40053dbf362f825524f1755cb5301"
TIE = 1e-10
CHECK = 1e-9
LARGEST = "2015-03-02"
CASES = runpy.run_path(str(HERE / "cases.py"))
require = CASES["require"]


def pinned_json(blob):
    return json.loads(subprocess.check_output(["git", "cat-file", "blob", blob]))


def assignments(rows):
    retained = np.array([r["status"] == "retained" for r in rows])
    recorded = np.array([r["status"] == "excluded_recorded" for r in rows])
    reference = np.array([r["y"] or 0 for r in rows])
    n = int(sum(~retained))
    worlds = np.broadcast_to(reference, (2**n, len(rows))).copy()
    worlds[:, ~retained] = (np.arange(2**n)[:, None] >> np.arange(n - 1, -1, -1)) & 1
    narrow = np.all(worlds[:, recorded] == reference[recorded], axis=1)
    require(sum(narrow) == 32, "Narrow scenario mismatch")
    return retained, recorded, worlds, narrow


def fit_operator(design, days, training):
    operator = np.zeros((len(days), len(days)))
    for day in sorted(set(days)):
        train = (days != day) & training
        test = days == day
        _, group, counts = np.unique(days[train], return_inverse=True, return_counts=True)
        require(len(counts) >= 4 and sum(train) >= 20, "Unsupported training fold")
        w = 1 / (len(counts) * counts[group])
        mu = w @ design[train]
        sd = np.sqrt(w @ ((design[train] - mu) ** 2))
        sd[sd < 1e-12] = 1.
        dev = (design[train] - mu) / sd
        target = (design[test] - mu) / sd
        weighted = np.sqrt(w)[:, None] * dev
        kernel = weighted @ weighted.T
        penalty = .1 * np.eye(sum(train))
        solve = np.linalg.solve(kernel + penalty, np.diag(np.sqrt(w)))
        operator[np.ix_(test, train)] = target @ weighted.T @ solve + w
    return operator


def probability(operator, labels):
    positive = np.clip(labels @ operator.T, 0, 1)
    negative = np.clip((1 - labels) @ operator.T, 0, 1)
    total = positive + negative
    return np.divide(positive, total, out=np.full_like(total, .5), where=total > 0)


def comparator(rows, days, retained, fixed):
    published = pinned_json(PARENT_BOUNDS)
    parent = {r["anchor"]: r for r in published["case_predictions"]}
    require(len(parent) == len(rows), "Published count mismatch")
    for i, row in enumerate(rows):
        old = parent[row["anchor"]]
        require(all(old[k] == row[k] for k in ("date", "target", "status", "y")),
                "Published case mismatch")
        require(max(abs(fixed[i, j] - old[f"p{j}"]) for j in range(2)) <= CHECK,
                "Published probability mismatch")
    y = np.array([r["y"] or 0 for r in rows])
    ref = pinned_json(PARENT_RESULT)["endpoints"]["initiation"]["date_scores"]
    for day, n, baseline, added, *_ in ref:
        choose = (days == day) & retained
        losses = (2 * (fixed[choose] - y[choose, None]) ** 2).mean(axis=0)
        require(sum(choose) == n and max(abs(losses - [baseline, added])) <= CHECK,
                "Published retained date loss mismatch")
    by_date = [2 * ((fixed[(days == d) & retained] - y[(days == d) & retained, None]) ** 2).mean(0)
               for d in sorted(set(days[retained]))]
    return list(np.mean(by_date, axis=0))


def loss_array(worlds, forecasts, days, omit):
    days_kept = sorted(set(days) - ({LARGEST} if omit else set()))
    weights = np.zeros(len(days))
    for day in days_kept:
        choose = days == day
        weights[choose] = 1 / (len(days_kept) * sum(choose))
    return np.sum(2 * (worlds[:, :, None] - forecasts) ** 2 * weights[None, :, None], axis=1)


def span(values):
    return [float(np.min(values)), float(np.max(values))]


def describe(losses):
    baseline, added = losses.T
    gain = baseline - added
    relative = gain[baseline > 0] / baseline[baseline > 0]
    return {
        "history": span(baseline),
        "history_plus_cue": span(added),
        "gain": span(gain),
        "relative": span(relative) if len(relative) else None,
        "positive": int(sum(gain > TIE)),
        "tie": int(sum(abs(gain) <= TIE)),
        "negative": int(sum(gain < -TIE)),
        "at_least_2pct": int(sum(relative >= .02)),
        "undefined_relative": int(sum(baseline <= 0)),
    }


def summarize(fixed, refit, which):
    a, b = fixed[which], refit[which]
    ga, gb = a[:, 0] - a[:, 1], b[:, 0] - b[:, 1]
    global_indices = np.flatnonzero(which)
    witnesses = np.flatnonzero((ga > TIE) & (gb < -TIE))
    extremes = [np.flatnonzero(abs(gb - v) <= TIE)[0] for v in (gb.min(), gb.max())]
    points = {}
    for name, i in zip(("min_refit_gain", "max_refit_gain", "first_counterexample"),
                       [*extremes, witnesses[0] if len(witnesses) else None]):
        if i is None:
            points[name] = None
        else:
            points[name] = {"world": int(global_indices[i]), "fixed_loss": a[i].tolist(),
                            "refit_loss": b[i].tolist()}
    return {
        "worlds": len(a), "fixed": describe(a), "refit": describe(b),
        "refit_minus_fixed_gain": span(gb - ga), "points": points,
    }


def score(path):
    rows = CASES["collect"](path)
    days = np.array([r["date"] for r in rows])
    retained, _, worlds, narrow = assignments(rows)
    history = np.array([r["base"] for r in rows])
    added = np.array([r["base"] + r["extra"] for r in rows])
    designs = (history, added)
    fixed = np.stack(
        [probability(fit_operator(x, days, retained), worlds[:1])[0] for x in designs], axis=1
    )
    replay = comparator(rows, days, retained, fixed)
    operators = [fit_operator(x, days, np.ones(len(rows), dtype=bool)) for x in designs]
    for op in operators:
        require(np.all(op[days[:, None] == days] == 0), "Held-out label contributes to fitting")
    refit = np.stack([probability(op, worlds) for op in operators], axis=2)
    all_worlds = np.ones(len(worlds), dtype=bool)
    bounds = pinned_json(PARENT_BOUNDS)
    scenarios = {}
    for omit in (False, True):
        a = loss_array(worlds, fixed, days, omit)
        b = loss_array(worlds, refit, days, omit)
        for mask, suffix, suffix_old in (
            (all_worlds, "all", "" if omit else "primary"),
            (narrow, "recorded_fixed", "_recorded_fixed" if omit else "recorded_fixed"),
        ):
            name = "omit_largest_" + suffix if omit else suffix
            reference = ("without_largest" if omit else "") + suffix_old
            scenarios[name] = summarize(a, b, mask)
            # The old omitted analysis collapses labels on the omitted date; its extrema are unchanged.
            for new, old in (("gain", "gain_range"), ("relative", "relative_range")):
                require(np.max(np.abs(np.array(scenarios[name]["fixed"][new])
                                      - np.array(bounds[reference][old]))) <= CHECK,
                        "Published fixed range mismatch")
    return {
        "cases": len(rows), "retained": int(sum(retained)), "dates": len(set(days)),
        "retained_replay": replay, "largest_date": LARGEST, "scenarios": scenarios,
    }


if __name__ == "__main__":
    print(json.dumps(score(sys.argv[1]), indent=2, sort_keys=True, allow_nan=False))
