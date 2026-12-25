"""Post hoc exploratory checks for T-314.

These are not part of the frozen primary test. They were run after seeing the
primary result, and are reported separately in the failed-theory page.
"""
import argparse
import importlib.util
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("sequence_heldout",
                                               HERE / "sequence_heldout.py")
SEQ = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SEQ)


def date_equal_mae(exchanges, x, y, alpha, fit=SEQ.fit_predict):
    dates = np.array([e["date"] for e in exchanges], dtype=object)
    predictions = np.empty(len(y))
    for day in sorted(set(dates)):
        train = dates != day
        test = dates == day
        predictions[test] = fit(x[train], y[train], x[test], alpha=alpha)
    return float(np.mean([
        np.mean(np.abs(y[dates == day] - predictions[dates == day]))
        for day in sorted(set(dates))
    ]))


def build_primary(path):
    rows = SEQ.load(path)
    focal_by_tag, other_by_tag_whale = SEQ.build_groups(rows)
    fwd = SEQ.forward_pairs(rows)
    eligible = [(r, t, j) for r, t, j in fwd if SEQ.eligible_pair((r, t, j))]
    primary_pairs = [p for p in eligible
                     if p[0].pair_category == "non_overlap_pair"]
    prior = defaultdict(list)
    for row, target, target_index in fwd:
        prior[(row.tag, target.whale)].append((target_index, target.start - row.end))
    for values in prior.values():
        values.sort(key=lambda item: item[0])
    primary = [SEQ.build_exchange(p, rows, focal_by_tag, other_by_tag_whale,
                                  prior) for p in primary_pairs]
    return rows, primary


def alpha_sweep(primary):
    x1 = np.stack([e["M1"] for e in primary])
    x2 = np.stack([e["M2"] for e in primary])
    y = np.array([e["targets"]["ICI1"] for e in primary])
    print("\nEXPLORATORY alpha sweep (primary NONOVERLAP ICI1; post hoc)")
    print(f"M1 alpha=1 date_MAE={date_equal_mae(primary, x1, y, 1.0):.8f}")
    for alpha in (0.01, 0.1, 1.0, 10.0, 100.0, 1000.0, 10000.0):
        print(f"M2 alpha={alpha:g} date_MAE="
              f"{date_equal_mae(primary, x2, y, alpha):.8f}")


def family_additions(primary):
    x1 = np.stack([e["M1"] for e in primary])
    x2 = np.stack([e["M2"] for e in primary])
    y = np.array([e["targets"]["ICI1"] for e in primary])
    m1_index = {name: i for i, name in enumerate(SEQ.M1_COLS)}
    m2_index = {name: len(SEQ.M1_COLS) + i
                for i, name in enumerate(SEQ.M2_ADD)}
    base = x1[:, [m1_index[name] for name in SEQ.M1_COLS]]
    print("\nEXPLORATORY added-feature-family checks (post hoc)")
    for family in ("Duration", "ICI1", "ICI2", "CI"):
        names = [f"a_lag_{family}_{lag}" for lag in range(1, 10)]
        add = x2[:, [m2_index[name] for name in names]]
        x = np.hstack((base, add))
        for alpha in (1.0, 10.0):
            print(f"family={family} alpha={alpha:g} date_MAE="
                  f"{date_equal_mae(primary, x, y, alpha):.8f}")


def paper_like_sample(rows):
    """The public notebook's all-direction vector sample for ICI1 at length 11."""
    categories = ("overlap_pair", "non_overlap_pair", "reverse_overlap_pair",
                  "reverse_non_overlap_pair")
    data = []
    for row in rows:
        if row.pair_category not in categories:
            continue
        target_index = row.pair_index.get(row.pair_category)
        if target_index is None or not (0 <= target_index < len(rows)):
            continue
        target = rows[target_index]
        past = [rows[j] for j in reversed(row.past_codas)
                if 0 <= j < len(rows)]
        vector = [r.ici1 for r in past] + [row.ici1, target.ici1]
        if len(vector) < 11:
            continue
        vector = vector[-11:]
        if not all(math.isfinite(v) and v > 0 for v in vector):
            continue
        data.append((row.date, vector[:-1], vector[-1]))
    return data


def paper_like_checks(rows):
    data = paper_like_sample(rows)
    x = np.array([row[1] for row in data], dtype=float)
    y = np.array([row[2] for row in data], dtype=float)
    dates = np.array([row[0] for row in data], dtype=object)
    print(f"\nEXPLORATORY public-notebook-like ICI1 sample (post hoc): n={len(y)} "
          f"dates={len(set(dates))}")
    for label, columns in (("current", x[:, [-1]]), ("past9+current", x)):
        predictions = np.empty(len(y))
        for day in sorted(set(dates)):
            train = dates != day
            test = dates == day
            predictions[test] = SEQ.fit_predict(columns[train], y[train],
                                                columns[test], alpha=1.0)
        date_mae = float(np.mean([
            np.mean(np.abs(y[dates == day] - predictions[dates == day]))
            for day in sorted(set(dates))]))
        date_mse = float(np.mean([
            np.mean((y[dates == day] - predictions[dates == day]) ** 2)
            for day in sorted(set(dates))]))
        rng = np.random.default_rng(42)
        folds = np.array_split(rng.permutation(len(y)), 5)
        shuffled = np.empty(len(y))
        for test in folds:
            train = np.setdiff1d(np.arange(len(y)), test)
            shuffled[test] = SEQ.fit_predict(columns[train], y[train],
                                             columns[test], alpha=1.0)
        print(f"{label} LODO date_MAE={date_mae:.8f} date_MSE={date_mse:.8f} "
              f"shuffled_MAE={np.mean(np.abs(y - shuffled)):.8f} "
              f"shuffled_MSE={np.mean((y - shuffled) ** 2):.8f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    print("EXPLORATORY (post hoc) - not the frozen primary test")
    rows, primary = build_primary(args.source)
    alpha_sweep(primary)
    family_additions(primary)
    paper_like_checks(rows)


if __name__ == "__main__":
    main()
