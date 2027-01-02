"""Bound target revisions that could reverse the fixed T-3840 forecasts."""

import json
from math import isclose, isfinite, sqrt
import subprocess

REVISION = "17a427defdd6b1d084c02b253203027dbef7eb91"
SUMMARY = "experiments/paired-view-next-coda/summary.json"
BLOB = "218e65730903fcb768118c58b278e27d53d8472b"
GROUPS = {"2014-04-29": 2, "2015-03-31/04-01": 21}
ARMS = ("H1", "H2", "H3")
VIEWS = ("source", "receiver")
TOLERANCE = 1e-12


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_summary():
    blob = subprocess.check_output(
        ["git", "rev-parse", f"{REVISION}:{SUMMARY}"], text=True
    ).strip()
    require(blob == BLOB, "Unexpected public summary object")
    return json.loads(subprocess.check_output(["git", "cat-file", "blob", blob]))


def bound(folds, view, weights, budget):
    excess = 0.0
    min_distance_squared = 0.0
    max_distance_squared = 0.0
    for group, weight in weights.items():
        augmented = folds[group][view]
        simple = folds[group]["simple"]
        signed_rmse_difference = sqrt(augmented) - sqrt(simple)
        rmse_sum = sqrt(augmented) + sqrt(simple)
        excess += weight * (augmented - simple)
        min_distance_squared += weight * signed_rmse_difference**2
        max_distance_squared += weight * rmse_sum**2

    require(excess > 0 and min_distance_squared > 0, "Invalid loss geometry")
    lower = excess / (2 * sqrt(max_distance_squared))
    upper = excess / (2 * sqrt(min_distance_squared))
    require(0 < lower <= upper, "Invalid tie interval")
    classification = "unresolved"
    if budget < lower:
        classification = "below"
    elif budget > upper:
        classification = "above"
    return {
        "excess_mse": excess,
        "lower": lower,
        "upper": upper,
        "budget": budget,
        "lower_to_budget": lower / budget if budget else None,
        "classification": classification,
    }


def main():
    summary = read_summary()
    expected_counts = {"pair_rows": 461, "issued": 31, "scored": 23}
    for label, count in expected_counts.items():
        require(summary["counts"][label] == count, f"Unexpected {label} count")
    misses = summary["counts"]["no_followup_mark"] + summary["counts"][
        "target_invalid_conflict_overlap"
    ]
    require(misses == 8, "Unexpected issue-to-score exclusions")
    require(
        sum(item["directed_pairs"] for item in summary["encounters"].values()) == 208,
        "Unexpected number of directed pairs",
    )
    require(set(summary["results"]) == set(ARMS), "Unexpected arms")

    weighting = {
        "equal": dict.fromkeys(GROUPS, 1 / len(GROUPS)),
        "pooled": {group: count / sum(GROUPS.values()) for group, count in GROUPS.items()},
    }
    for group in GROUPS:
        weighting[group] = {group: 1.0}

    results = {}
    for arm in ARMS:
        outcome = summary["results"][arm]
        folds = outcome["folds"]
        budget = outcome["view_discrepancy"]["max_abs_prediction"]
        require(isfinite(budget) and budget >= 0, f"{arm}: invalid budget")
        require({group: fold["n"] for group, fold in folds.items()} == GROUPS, arm)
        for group, fold in folds.items():
            for key in ("simple", *VIEWS):
                loss = fold[key]
                require(isfinite(loss) and loss >= 0, f"{arm} {group} {key}: invalid loss")
        for label in ("equal", "pooled"):
            for key in ("simple", *VIEWS):
                weighted_loss = sum(
                    folds[group][key] * weight for group, weight in weighting[label].items()
                )
                require(
                    isclose(weighted_loss, outcome[label][key], rel_tol=0, abs_tol=TOLERANCE),
                    f"{arm} {label} {key}: inconsistent published loss",
                )
        results[arm] = {
            view: {
                label: bound(folds, view, weights, budget)
                for label, weights in weighting.items()
            }
            for view in VIEWS
        }
    print(json.dumps({"cases": GROUPS, "bounds": results}, indent=2))


if __name__ == "__main__":
    main()
