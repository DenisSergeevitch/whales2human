"""Reconstruct T-3401's fits and audit uncertainty in its target labels."""

import csv
from collections import Counter
from hashlib import sha256
from itertools import product
from math import exp, fsum
from statistics import mean
from subprocess import check_output

REVISION = "5be377c45d0599daf8bc54cd611a02b191f9782a"
INPUT = "experiments/turn-window/anchors.csv"
SHA256 = "1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c"
VISUAL = ("A", "B", "overlap")
ENCODE = {"0": -0.5, "1": 0.5, "?": 0.0}
DEFINITE = {"0", "1"}
GROUPS = ("D", "M")
# Published rounded Brier means in D, M, pooled order.
ORIGINAL = {
    None: (0.24694, 0.29038, 0.25716),
    25: (0.25038, 0.30815, 0.26397),
    80: (0.24637, 0.30090, 0.25920),
}


def load():
    raw = check_output(["git", "show", f"{REVISION}:{INPUT}"])
    assert sha256(raw).hexdigest() == SHA256, "T-3401 input digest differs"
    rows = list(csv.DictReader(raw.decode("utf-8").splitlines()))
    assert len(rows) == len({row["id"] for row in rows}) == 35
    assert Counter(row["id"][0] for row in rows) == {"D": 26, "M": 9}
    for row in rows:
        ratings = row["judge1"], row["judge2"]
        if row["flag"] == "roles":
            reason = "roles"
        elif "?" in ratings:
            reason = "unknown"
        elif ratings[0] != ratings[1]:
            reason = "disagree"
        else:
            reason = "keep"
        assert row["primary"] == reason
    return rows


def features(row, spacing):
    visual = (1.0, *(ENCODE[row[field]] for field in VISUAL))
    if spacing is None:
        return visual
    count, last = int(row[f"n{spacing}"]), int(row[f"last{spacing}"])
    assert 0 <= last <= count
    return (*visual, (count - 15) / 30, (3 * last - count) / 20)


def dot(left, right):
    return fsum(a * b for a, b in zip(left, right))


def probability(coefficients, x):
    return 1 / (1 + exp(-dot(coefficients, x)))


def solve(hessian, gradient):
    augmented = [list(row) + [value] for row, value in zip(hessian, gradient)]
    size = len(augmented)
    for col in range(size):
        pivot = max(range(col, size), key=lambda i: abs(augmented[i][col]))
        augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        row = augmented[col]
        pivot_value = row[col]
        augmented[col] = row = [value / pivot_value for value in row]
        for i in range(size):
            if i != col:
                factor = augmented[i][col]
                augmented[i] = [a - factor * b for a, b in zip(augmented[i], row)]
    return [row[-1] for row in augmented]


def fit(training, spacing):
    examples = [(features(row, spacing), int(row["judge1"])) for row in training]
    size = len(examples[0][0])
    intercept_only = (1,) + (0,) * (size - 1)
    examples.extend([(intercept_only, 0), (intercept_only, 1)])
    beta = [0.0] * size
    for _ in range(40):
        gradient = [0.0, *beta[1:]]
        hessian = [[float(i == j and i > 0) for j in range(size)] for i in range(size)]
        for x, truth in examples:
            p = probability(beta, x)
            for i, value in enumerate(x):
                gradient[i] += value * (p - truth)
                for j in range(size):
                    hessian[i][j] += value * x[j] * p * (1 - p)
        if max(map(abs, gradient)) < 1e-10:
            return beta
        beta = [old - step for old, step in zip(beta, solve(hessian, gradient))]
    raise ArithmeticError("Newton fit did not converge")


def predict(rows, target, spacing):
    reference = [
        row for row in rows
        if row["id"][0] != target and row["primary"] == "keep"
    ]
    beta = fit(reference, spacing)
    return {
        row["id"]: probability(beta, features(row, spacing))
        for row in rows if row["id"][0] == target
    }


def verify_original(rows, predictions):
    for spacing, reported in ORIGINAL.items():
        original = [row for row in rows if row["primary"] == "keep"]
        losses = {
            row["id"]: (predictions[spacing][row["id"]] - int(row["judge1"])) ** 2
            for row in original
        }
        values = [
            mean(value for key, value in losses.items() if key.startswith(group))
            for group in GROUPS
        ]
        values.append(mean(losses.values()))
        reconstructed = tuple(values)
        assert all(abs(a - b) <= 0.000006 for a, b in zip(reconstructed, reported))
        print(f"T-3401 {str(spacing):>4} ms Brier (D M all):", format_values(values))


def classify(row):
    if row["flag"] == "roles":
        return "roles"
    if any(row[key] not in DEFINITE for key in VISUAL):
        return "unknown_prior_visual"
    return row["primary"]


def outcomes(row, single_definite):
    known = sorted({int(row[rater]) for rater in ("judge1", "judge2")
                    if row[rater] in DEFINITE})
    if row["primary"] == "keep" or (single_definite and len(known) == 1):
        return tuple(known)
    return (0, 1)


def bounds(records):
    choices = [
        {truth: (visual - truth) ** 2 - (combined - truth) ** 2 for truth in labels}
        for _, labels, visual, combined in records
    ]
    smallest = [min(row, key=row.get) for row in choices]
    largest = [max(row, key=row.get) for row in choices]
    lower = mean(row[truth] for row, truth in zip(choices, smallest))
    upper = mean(row[truth] for row, truth in zip(choices, largest))

    # Re-evaluate each full assignment as the difference of two separate MSEs.
    possibilities = []
    for completion in product(*(row[1] for row in records)):
        visual_loss = mean((row[2] - truth) ** 2 for row, truth in zip(records, completion))
        combined_loss = mean((row[3] - truth) ** 2 for row, truth in zip(records, completion))
        possibilities.append(visual_loss - combined_loss)
    assert abs(min(possibilities) - lower) <= 1e-10
    assert abs(max(possibilities) - upper) <= 1e-10
    assignments = [
        " ".join(f"{row[0]}={truth}" for row, truth in zip(records, endpoint)
                 if len(row[1]) == 2) or "-"
        for endpoint in (smallest, largest)
    ]
    return lower, upper, assignments, len(possibilities)


def format_values(values):
    return " ".join(f"{number:+.7f}" for number in values)


def audit(rows, visual, combined, spacing, single_definite):
    label = "single definite fixed" if single_definite else "unresolved free"
    print(f"Bounds, {spacing} ms, {label}")
    for group in (*GROUPS, "all"):
        selected = [row for row in rows if group == "all" or row["id"][0] == group]
        for state in ("all", "00", "01", "10", "11") if group != "all" else ("all",):
            records = [
                (row["id"], outcomes(row, single_definite), visual[row["id"]],
                 combined[row["id"]])
                for row in selected if state == "all" or row["A"] + row["B"] == state
            ]
            if not records:
                print(f"{group} {state}: unscored")
                continue
            assert sum(len(row[1]) == 2 for row in records) <= 11
            lower, upper, assignments, count = bounds(records)
            print(f"{group} {state} n={len(records)} completions={count}:",
                  format_values((lower, upper)))
            if state == "all":
                agreed_ids = {row["id"] for row in selected if row["primary"] == "keep"}
                agreed = [row for row in records if row[0] in agreed_ids]
                if agreed:
                    y = [row[1][0] for row in agreed]
                    errors = [mean((row[i] - truth) ** 2 for row, truth in zip(agreed, y))
                              for i in (2, 3)]
                    print(f"  agreed n={len(agreed)}, Brier visual combined:",
                          format_values(errors))
                    for name, i in (("visual", 2), ("combined", 3)):
                        misses = [row[0] for row, truth in zip(agreed, y)
                                  if truth == 1 and row[i] < 0.5]
                        alarms = [row[0] for row, truth in zip(agreed, y)
                                  if truth == 0 and row[i] >= 0.5]
                        print(f"  {name} misses={','.join(misses) or '-'} "
                              f"false_alarms={','.join(alarms) or '-'}")
                print(f"  lower assignments: {assignments[0]}")
                print(f"  upper assignments: {assignments[1]}")


def main():
    rows = load()
    assert Counter(row["id"][0] for row in rows if row["primary"] == "keep") == {
        "D": 13, "M": 4,
    }
    predictions = {model: {} for model in ORIGINAL}
    for group in GROUPS:
        # Flip held outcomes only. The recorded training flags in the opposite
        # group and all features in both groups remain unchanged.
        flipped = [
            {**row, "judge1": "0", "judge2": "0", "primary": "keep"}
            if row["id"][0] == group else row for row in rows
        ]
        for model in ORIGINAL:
            predicted = predict(rows, group, model)
            assert predicted == predict(flipped, group, model)
            predictions[model].update(predicted)
        original = [row for row in rows if row["id"][0] == group]
        print(f"{group} selection:", dict(sorted(Counter(map(classify, original)).items())))
        for state in ("00", "01", "10", "11"):
            counts = Counter(classify(row) for row in original
                             if row["A"] + row["B"] == state
                             and classify(row) in {"keep", "unknown", "disagree"})
            print(f"  prior motion {state}:", dict(sorted(counts.items())))
    verify_original(rows, predictions)
    supported = [row for row in rows if classify(row) in {"keep", "unknown", "disagree"}]
    for spacing in (25, 80):
        for fixed in (False, True):
            audit(supported, predictions[None], predictions[spacing], spacing, fixed)
    print("CHECK PASS: pinned input, fixed fits and exhaustive outcome bounds")


if __name__ == "__main__":
    main()
