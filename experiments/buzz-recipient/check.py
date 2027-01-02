"""Rebuild nominal scores from the chart repair and cycle each cue explicitly."""
import argparse
import csv
import runpy
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np
import rdata
from scipy.optimize import minimize_scalar

ROOT = Path(__file__).resolve().parents[1]
FIT = runpy.run_path(str(ROOT / "buzz-side/check.py"))


def repaired(folder):
    reader = runpy.run_path(str(ROOT / "buzz-direction/score.py"))
    tags = reader["read"](folder, dev=False)  # Checks both minute files.
    source = runpy.run_path(str(ROOT / "buzz-key/sources.py"))
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        data = rdata.read_rda(folder / source["NEW"])
    m = data["mtab"]
    m["baseline"] = np.asarray(data["fitBool_baseline"], bool)
    # T-3375 uses full-table positions. Match the corrections by R row name.
    source["reference"](m, ROOT / "buzz-key/reference.csv")
    for name in ("244a", "255b"):
        rows = m.index[(m.ind == "sw19_" + name) & (m["add"] > 0)]
        tag = tags[name]
        fix = np.isin(tag.row, rows.to_numpy(int))
        if fix.sum() != len(rows) or (tag.mark[fix] != 0).any():
            raise ValueError(f"Misplaced chart repair on {name}")
        tag.mark = np.where(fix, 1., tag.mark)
    return tags


def adjust(p, steps):
    odds = p / (1 - p) * 1.5**steps
    return odds / (1 + odds)


def loss(p, y):
    return -np.log(np.where(y, p, 1 - p))


def rotate(tags, keys, x, y, f):
    positions = {k: dict(zip(tag.row, range(len(tag.row)))) for k, tag in tags.items()}
    cells = defaultdict(list)
    last = None
    for i, (group, *rows) in enumerate(keys):
        names = FIT["TEST"][group]
        idx = [positions[k][r] for k, r in zip(names, rows)]
        if last != (group, idx[0] - 1):
            start = i
        last = group, idx[0]
        for b in (0, 1):
            a = 1 - b
            prior = tags[names[a]].mark[idx[a] - 3]
            cells[start, b, x[i, b], prior].append(i)
    shifted = np.full_like(f, np.nan)
    movable = 0
    for (_, b, _, _), ids in cells.items():
        partner = x[ids, 1 - b]
        if partner.min() != partner.max():
            movable += len(ids)
        steps = [np.roll(partner, j) - partner for j in range(len(ids))]
        shifted[ids, b] = loss(adjust(f[ids, b], np.array(steps)), y[ids, b]).mean(axis=0)
    print("Movable recipient minutes", movable, "of", shifted.size)
    return shifted


def compare(path, keys, x, y, p, shifted):
    fields = ["xL", "xR", "yL", "yR"] + [
        f"{m}_{s}" for m in ("H", "C", "F", "G", "shift") for s in "LR"]
    actual = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = row["group"], int(row["left"]), int(row["right"])
            if key in actual:
                raise ValueError(f"Duplicate target {key}")
            actual[key] = [float(row[k]) for k in fields]
    if len(actual) != len(keys) or actual.keys() != set(keys):
        raise ValueError("Target mismatch")
    values = np.array([actual[key] for key in keys])
    np.testing.assert_array_equal(values[:, :4], np.column_stack((x, y)))
    expected = np.column_stack((p.reshape(len(keys), 8), shifted))
    np.testing.assert_allclose(values[:, 4:], expected, rtol=0, atol=1e-9, equal_nan=False)
    print("Matched paired targets", len(keys), "max difference", abs(values[:, 4:] - expected).max())


def verify_bound(keys, y, p, u):
    """Check weight.py by scalar search on probabilities from the second fit."""
    own, context, _, direct = p.transpose(1, 0, 2)
    pair = np.array([key[0] for key in keys])
    groups = [pair == k for k in FIT["TEST"]]

    def best(masks):
        def objective(b):
            per_row = loss(adjust(context, b*u/np.log(1.5)), y)
            return np.mean([per_row[mask].mean() for mask in masks])
        result = minimize_scalar(objective, bounds=(0., 3.), method="bounded")
        if not result.success or not 0.001 < result.x < 2.999:
            raise ArithmeticError("Check search range")
        return result.fun

    separate = [best([mask]) for mask in groups]
    print("Minimum losses, common and separate", best(groups), np.mean(separate))
    print("H-D", [float((loss(own, y)-loss(direct, y))[mask].mean()) for mask in groups])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("cases", nargs="?", type=Path)
    args = parser.parse_args()
    tags = repaired(args.folder)
    train, test = (FIT["samples"](tags, FIT[k]) for k in ("TRAIN", "TEST"))
    keys, x, y, _ = test
    p, u = FIT["forecast"](train, test)  # T-1286 least squares fit
    if not ((p > 0) & (p < 1)).all():
        raise ArithmeticError("Invalid fitted probability")
    verify_bound(keys, y, p, u)
    f = p[:, 2]
    p[:, 3] = adjust(f, 1 - x.sum(axis=1, keepdims=True))  # replace D by G
    shifted = rotate(tags, keys, x, y, f)
    scores = np.concatenate([loss(p, y[:, None, :]), shifted[:, None, :]], axis=1)
    if not np.isfinite(scores).all():
        raise ArithmeticError("Nonfinite loss")
    print("Train/test windows", len(train[0]), len(keys), "loss H C F G shift")
    means = []
    for group in FIT["TEST"]:
        subset = scores[[k[0] == group for k in keys]]
        means.append(subset.mean(axis=(0, 2)))
        print(group, len(subset), means[-1])
    print("Equal pairs", np.mean(means, axis=0))
    if args.cases:
        compare(args.cases, keys, x, y, p, shifted)


if __name__ == "__main__":
    main()
