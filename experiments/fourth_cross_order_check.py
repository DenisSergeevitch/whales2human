"""T-887. Rebuild eligibility independently and check each date ordering."""

import argparse
import csv
from itertools import product
from math import log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fourth_cross_check as audit


def matrix(data, mode):
    # Independent T-887 extraction works from decimal marks and role flags.
    gaps = {(c["rec"], str(c["row"])): c["g"] for rows in data.values() for c in rows}
    records = []
    for _, group in sorted(audit.design(data, mode)):
        for key, base, target, third, m in group:
            first, middle, last = gaps[key[2], key[4]][:3]
            assert last == third and int(third > m) == base[-1]
            invariant = [log(middle)-log(m), int(middle > m),
                         log(first+last)-log(2*m), abs(log(first)-log(last))]
            records.append((key, base[:-1]+invariant, target, int(last > m), int(first > m)))
    return records


def partial(x, y, features, train, test):
    """Project the candidate columns off the augmented ridge baseline."""
    center, scale = x[train].mean(axis=0), x[train].std(axis=0)
    scale[scale < 1e-12] = 1
    counts = x.shape[1]
    norm = (x-center)/scale
    design = np.vstack([norm[train], np.eye(counts)*np.sqrt(10)])
    target = np.r_[y[train]-y[train].mean(), np.zeros(counts)]
    zscale = features[train].std(axis=0)
    zscale[zscale < 1e-12] = 1
    z = (features-features[train].mean(axis=0))/zscale
    proposals = np.vstack([z[train], np.zeros((counts, z.shape[1]))])
    q, r = np.linalg.qr(design)
    projections = q.T @ np.column_stack((target, proposals))
    fitted = norm[test] @ np.linalg.solve(r, projections)
    residual = proposals-q@projections[:, 1:]
    slope = (target@residual)/(10+(residual*residual).sum(axis=0))
    base = y[train].mean()+fitted[:, 0]
    full = base[:, None]+(z[test]-fitted[:, 1:])*slope

    def loss(prediction):
        return (np.clip(prediction, 0., 1.)-y[test, None])**2

    return loss(base[:, None])[:, 0], loss(full)


def check(mode, data, reference):
    keys, design, result, actual, reverse = zip(*matrix(data, mode))
    day = np.array([k[1] for k in keys])
    dates = sorted(set(day))
    development = [d for d in dates if not d.startswith("2018")]
    patterns = list(product("01", repeat=len(development)))
    codes = ["".join(v) for v in patterns]
    n = len(codes)
    same = np.tile(np.array(actual)[:, None], (1, n)).astype(float)
    for i, d in enumerate(development):
        mask = np.array([v[i] == "1" for v in codes])
        same[np.ix_(day == d, mask)] = np.array(reverse)[day == d, None]
    # May has two endpoint comparisons only.
    same[~np.isin(day, development), -1] = np.array(reverse)[~np.isin(day, development)]
    default = np.isin(day, development)
    predictions = []
    checks = []
    for d in dates:
        test = day == d
        train = default & ~test
        x = same if d in development else same[:, [0, -1]]
        base, full = partial(np.array(design), np.array(result), x, train, test)
        if d in development:
            predictions.append(full.mean(axis=0))
        for j, i in enumerate(np.flatnonzero(test)):
            expected = reference.pop((mode, "case", *keys[i][1:]))
            observed = (result[i], actual[i], reverse[i], base[j], full[j, 0], full[j, -1])
            checks.extend(abs(np.subtract(expected, observed)))
    for code, values in zip(codes, np.array(predictions).T):
        expected = reference.pop((mode, "assignment", code))
        checks.extend(abs(expected-values))
    print(mode, len(keys), "cases", len(predictions)*len(codes), "date scores, max error", max(checks))
    assert max(checks) < 1e-9


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("s19a", "data", "details"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    reference = {}
    with args.details.open(encoding="utf-8") as f:
        for line in csv.reader(f, delimiter="\t"):
            split = 7 if line[1] == "case" else 3
            key = tuple(line[:split])
            if key in reference:
                raise ValueError("Duplicate record")
            reference[key] = np.array(line[split:], dtype=float)
    data = audit.records(args.s19a, args.data)
    for mode in ("all", "disjoint"):
        check(mode, data, reference)
    assert not reference
