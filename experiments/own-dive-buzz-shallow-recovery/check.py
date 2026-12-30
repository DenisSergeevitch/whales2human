"""Independently check S23 membership and losses by runs and QR-style least squares."""

import argparse
import csv
from hashlib import file_digest
import itertools
import json
import math
import os
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np


DIGEST = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
BLOCKS = (
    ("sw05_196a",), ("sw08_152a",), ("sw09_141a",), ("sw09_142a",),
    ("sw09_153a",), ("sw09_160a",), ("sw10_147a",), ("sw10_149a", "sw10_150a"),
)


def read_cases(path):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise ValueError("Different S23 version")
    fields = ("sfromtot", "depth", "ODBA", "buzz")
    table = np.genfromtxt(path, delimiter=",", skip_header=1, dtype=str, encoding="utf-8-sig")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream))
    header = [name.strip('"') for name in header]
    tag_col, experiment_col = (header.index(name) for name in ("tagid", "experiment"))
    table = np.char.strip(table, '"')

    def parsed(values):
        missing = np.isin(values, ("", "NA", "NaN", "nan"))
        return np.where(missing, "nan", values).astype(float)

    dispositions = []
    witnesses = []
    for block in BLOCKS:
        key = block[0][:-1] if len(block) == 1 else "sw10_149/150"
        for tag in block:
            subset = table[table[:, tag_col] == tag]
            ticks, depth, effort, flags = parsed(subset[:, [header.index(f) for f in fields]]).T
            order = np.argsort(ticks)
            t, z, e, b = (col[order] for col in (ticks, depth, effort, flags))
            experiment = subset[order, experiment_col]
            if not len(t) or not np.isfinite(t).all() or np.any(np.diff(t) <= 0):
                raise ValueError("Invalid planned clock")
            baseline = experiment == "Baseline"
            contiguous = np.abs(np.diff(t) - 60) <= 0.05
            down = np.isfinite(z) & (z > 10)
            # Split whenever either depth class or temporal coverage changes.
            cuts = np.flatnonzero((down[1:] != down[:-1]) | ~contiguous) + 1
            seen_other = np.maximum.accumulate(~baseline)
            for start, end in itertools.pairwise([0, *cuts, len(t)]):
                if (not down[start] or end == len(t) or not contiguous[end - 1]
                        or not baseline[end] or not np.isfinite(z[end]) or down[end]):
                    continue
                identity = (tag, float(t[end]))
                if (not start or not contiguous[start - 1] or not np.isfinite(z[start - 1])
                        or down[start - 1] or end - start < 10 or max(z[start:end]) < 100
                        or not baseline[start - 1:end + 1].all()):
                    dispositions.append((*identity, "excursion"))
                elif not (np.isfinite(e[start:end]).all() and np.isin(b[start:end], [0, 1]).all()):
                    dispositions.append((*identity, "run fields"))
                elif (end + 10 >= len(t) or not contiguous[end:end + 10].all()
                      or not baseline[end + 1:end + 11].all()
                      or not np.isfinite(z[end + 1:end + 11]).all()):
                    dispositions.append((*identity, "follow-up"))
                else:
                    dispositions.append((*identity, "scored"))
                    features = [
                        z[end], z[end] - z[end - 3], end - start, max(z[start:end]),
                        z[start:end].mean(), e[start:end].mean(),
                        b[end - 5:end].sum(), b[start:end].mean(),
                    ]
                    witnesses.append((*identity, key, features, int(max(z[end + 1:end + 11]) > 10),
                                      not seen_other[end + 10]))
    return dispositions, witnesses


def evaluate(cases, by_year=False):
    if not cases:
        return {}, [], []
    groups = np.array([r[2] for r in cases])
    folds = np.array([r[0][2:4] for r in cases]) if by_year else groups
    unique = np.unique(folds)
    if len(unique) < 2:
        return {}, [], []
    data = np.array([r[3] for r in cases])
    label = np.array([r[4] for r in cases])
    fitted = np.empty((len(data), 3))
    slopes = []
    for fold in unique:
        test = folds == fold
        train = ~test
        weights = np.array([(groups[train] == g).sum() ** -0.5 for g in groups[train]])
        x = data[train]
        centre = np.average(x, axis=0, weights=weights ** 2)
        scale = np.sqrt(np.average((x - centre) ** 2, axis=0, weights=weights ** 2))
        constant = np.max(x, axis=0) == np.min(x, axis=0)
        scale[constant] = 1
        z = (data - centre) / scale
        z[:, constant] = 0
        target = label[train]
        fitted[test, 0] = np.average(target, weights=weights ** 2)
        for n in (7, 8):
            design = np.column_stack((np.ones(len(data)), z[:, :n]))
            penalty = np.column_stack((np.zeros(n), np.eye(n)))
            system = np.vstack((design[train] * weights[:, None], penalty))
            beta = np.linalg.lstsq(system, np.r_[target * weights, np.zeros(n)], rcond=None)[0]
            fitted[test, n - 6] = np.clip(design[test] @ beta, 0, 1)
        slopes.append(float(beta[-1]))
    errors = (fitted - label[:, None]) ** 2
    summaries = {}
    for group in np.unique(groups):
        keep = groups == group
        summaries[group] = [int(keep.sum()), int(label[keep].sum()), *errors[keep].mean(axis=0)]
    predictions = sorted((*r[:2], r[4], *p) for r, p in zip(cases, fitted))
    return summaries, slopes, predictions


def close(a, b):
    np.testing.assert_allclose(a, b, atol=1e-10, rtol=0)


def mean_losses(groups):
    return np.mean([r[2:] for r in groups.values()], axis=0) if groups else []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--details", type=Path, help="optional private ledger from score.py")
    args = parser.parse_args()
    dispositions, cases = read_cases(args.input)
    groups, slopes, predictions = evaluate(cases)
    loss = mean_losses(groups)
    if args.details:
        original = json.loads(args.details.read_text(encoding="utf-8"))
        summary = original["summary"]
        assert sorted(dispositions) == sorted((r["tag"], r["time"], r["status"])
                                               for r in original["ledger"])
        expected = sorted((r["tag"], r["time"], r["group"], r["x"], r["y"], r["before_first_other"])
                          for r in original["ledger"] if r["status"] == "scored")
        for independent, scorer in zip(sorted(cases), expected, strict=True):
            assert independent[:3] == scorer[:3] and independent[4:] == tuple(scorer[4:])
            close(independent[3], scorer[3])
        assert groups.keys() == summary.get("groups", {}).keys()
        for group, value in groups.items():
            close(value, summary["groups"][group])
        for independent, scorer in zip(predictions, original["predictions"], strict=True):
            assert independent[:3] == tuple(scorer[:3])
            close(independent[3:], scorer[3:])
        if groups:
            close(loss, summary["losses"])
            before = [r for r in cases if r[5]]
            close(mean_losses(evaluate(before)[0]), summary["before_losses"])
            close(mean_losses(evaluate(cases, by_year=True)[0]), summary["year_losses"])
            assert sum(s < 0 for s in slopes) == summary["negative_slopes"]
            differences = [r[3] - r[4] for r in groups.values()]
            count = sum(np.dot(sign, differences) >= math.fsum(differences) - 1e-12
                        for sign in itertools.product((-1, 1), repeat=len(groups)))
            assert [count, 2 ** len(groups)] == summary["sign_flip"]
            for key, gain in summary["omissions"].items():
                other = mean_losses(evaluate([r for r in cases if r[2] != key])[0])
                if len(other):
                    close(other[1] - other[2], gain)
                else:
                    assert gain is None
            assert [sum((r[j] >= 0.5) != bool(r[2]) for r in predictions) for j in (4, 5)] == summary["misses"]
        print("Independent case ledger and forecast comparison passed.")
    print(f"independent: {len(dispositions)} candidates; {len(cases)} scored; "
          f"{sum(r[4] for r in cases)} departures; {len(groups)} groups")
    if len(loss):
        print(f"Brier: reference={loss[0]:.6f}, rival={loss[1]:.6f}, expanded={loss[2]:.6f}")


if __name__ == "__main__":
    main()
