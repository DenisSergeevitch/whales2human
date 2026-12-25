"""Recompute the primary results and rotations with augmented least squares.

Does not import analysis.py. Uses the equivalent raw-coordinate ridge penalty
and a free intercept instead of solving standardised normal equations.
"""

import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def inputs():
    rows = read("data/pairs.csv")
    calls = {r["date"]: r for r in read("data/codas.csv")}
    values = {r["date"]: float(r["prior3_c"]) for r in read("data/ocean.csv")}
    groups = defaultdict(set)
    features, observed = [], []
    for row in rows:
        a, b = row["date_a"], row["date_b"]
        groups[a[:4], calls[a]["clan"]].update([a, b])
        dates = [date.fromisoformat(d) for d in (a, b)]
        sizes = [int(calls[d]["n"]) for d in (a, b)]
        features.append(
            [
                1,
                np.log(1 + (dates[1] - dates[0]).days),
                sum(1 / n for n in sizes),
                np.log(1 + float(row["km"])),
                np.mean([(d - date(d.year, 1, 1)).days for d in dates]) + 1,
                float(row["dlon"]),
                float(row["dlat"]),
            ]
        )
        roots = [
            np.sqrt(
                [
                    int(calls[d]["n" + k]) / int(calls[d]["n"])
                    for k in ("2", "3", "4", "5", "6", "7", "8", "9", "10plus")
                ]
            )
            for d in (a, b)
        ]
        observed.append(0.5 * np.sum((roots[0] - roots[1]) ** 2))
    blocks = [sorted(groups[key]) for key in sorted(groups)]
    # Tabulate each possible block rotation once using modular indexing.
    options = []
    weights = np.zeros(len(rows))
    for block in blocks:
        ids = [i for i, r in enumerate(rows) if r["date_a"] in block]
        weights[ids] = 1 / (len(ids) * sum(u[0][:4] == block[0][:4] for u in blocks))
        matrix = np.empty((len(block), len(ids)))
        for k in range(len(block)):
            shifted = {d: values[block[(j - k) % len(block)]] for j, d in enumerate(block)}
            matrix[k] = [abs(shifted[rows[i]["date_a"]] - shifted[rows[i]["date_b"]]) for i in ids]
        options.append((ids, matrix))
    return (
        np.array(features),
        np.array(observed),
        weights,
        options,
        np.array([r["date_a"][:4] for r in rows]),
    )


def solve(x, y, w, years):
    predictions = np.empty(len(y))
    scores = []
    for year in sorted(set(years)):
        idx = years != year
        train = x[idx]
        mass = w[idx] / sum(w[idx])
        centre = np.average(train, axis=0, weights=mass)
        variance = np.average((train - centre) ** 2, axis=0, weights=mass)
        variance[0] = 0
        # A slope b on raw x is b*SD on the standardised scale.
        design = np.vstack([np.sqrt(mass[:, None]) * train, np.diag(np.sqrt(0.1 * variance))])
        response = np.r_[y[idx] * np.sqrt(mass), np.zeros(x.shape[1])]
        coef = np.linalg.lstsq(design, response, rcond=None)[0]
        predictions[~idx] = x[~idx] @ coef
        error = np.average((y[~idx] - predictions[~idx]) ** 2, weights=w[~idx])
        scores.append((error, coef[-1]))
    return predictions, np.array(scores)


def verify():
    x, y, w, opts, years = inputs()
    rng = np.random.Generator(np.random.PCG64(20261221))
    extension = np.zeros(len(y))
    predictions = read("results/predictions.csv")
    scores = read("results/scores.csv")

    def check(vals, rows, key):
        np.testing.assert_allclose(vals, [float(r[key]) for r in rows], atol=2e-12, rtol=0)

    check(y, predictions, "observed")
    check(w / w.sum(), predictions, "weight")
    baseline, base = solve(x, y, w, years)
    check(baseline, predictions, "baseline")
    check(base[:, 0], scores, "baseline")
    # Baseline is invariant under rotation, so it only needs one fit here.
    gains = []
    for trial in range(2000):
        for ids, opts_for_block in opts:
            k = 0 if trial == 0 else rng.integers(len(opts_for_block))
            extension[ids] = opts_for_block[k]
        pred, estim = solve(np.column_stack([x, extension]), y, w, years)
        if trial == 0:
            check(extension, predictions, "delta_c")
            check(pred, predictions, "with_sst")
            check(estim[:, 0], scores, "with_sst")
            check(estim[:, 1], scores, "slope_per_c")
        gains.append(np.mean(base[:, 0] - estim[:, 0]))
    diag = json.loads((HERE / "results/diagnostics.json").read_text())
    actual, control = gains[0], np.array(gains[1:])
    np.testing.assert_allclose(
        np.percentile(control, [5, 50, 95]), diag["shift_quantiles_05_50_95"], atol=2e-12, rtol=0
    )
    np.testing.assert_array_equal(
        [sum(control < actual), sum(control == actual), sum(control > actual)],
        [diag[k] for k in ["below", "tied", "above"]],
    )
    print("All pair forecasts, year losses, slopes and shift ranks checked.")
    print(
        f"Gain {actual:.12g}. Range over 1999 controls [{min(control):.12g}, {max(control):.12g}]."
    )


if __name__ == "__main__":
    verify()
