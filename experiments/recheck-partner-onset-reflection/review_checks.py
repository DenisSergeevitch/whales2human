"""Post hoc leverage checks on the verified nominal direct ledger."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np

from score import evaluate


def brief(result):
    coefficients = result["coefficients"].values()
    return {key: result[key] for key in ("n", "mse", "gain")} | {
        "coefficient_range": [min(coefficients), max(coefficients)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    original = json.loads(args.cases.read_text(encoding="utf-8"))["nominal"]
    dates = set(original["summary"]["broad"]["eligible_dates"])
    rows = [row for row in original["panels"]["forward"].values() if row["date"] in dates]
    original_score = evaluate(rows)
    cue = np.array([row["x"][-1] for row in rows])
    rng = np.random.default_rng(3961)
    removed = []
    for _ in range(300):
        drop = set(rng.choice(len(rows), size=5, replace=False))
        removed.append(evaluate([row for i, row in enumerate(rows) if i not in drop])["gain"])

    by_date = defaultdict(list)
    for index, row in enumerate(rows):
        by_date[row["date"]].append(index)
    same_sign = gain_at_least_observed = 0
    for _ in range(1000):
        shuffled = cue.copy()
        for indices in by_date.values():
            shuffled[indices] = rng.permutation(cue[indices])
        result = evaluate([row | {"x": [*row["x"][:-1], value]}
                           for row, value in zip(rows, shuffled)])
        slopes = list(result["coefficients"].values())
        same_sign += all(slope > 0 for slope in slopes) or all(slope < 0 for slope in slopes)
        gain_at_least_observed += result["gain"] >= original_score["gain"]

    print(json.dumps({
        "original": brief(original_score),
        "median_absolute_cue": float(np.median(np.abs(cue))),
        "exclude_absolute_cue_above_05": brief(evaluate([row for row in rows if abs(row["x"][-1]) <= .5])),
        "exclude_absolute_cue_above_03": brief(evaluate([row for row in rows if abs(row["x"][-1]) <= .3])),
        "large_cue_rows": [row["a"] for row in rows if abs(row["x"][-1]) > .5],
        "random_drop_middle_95": np.quantile(removed, [.025, .975]).tolist(),
        "shuffle_same_sign": same_sign,
        "shuffle_gain_at_least_observed": gain_at_least_observed,
    }, indent=2))


if __name__ == "__main__":
    main()
