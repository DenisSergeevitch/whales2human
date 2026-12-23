"""Verify T-852 row predictions using triangular solves and scalar formulas."""

import argparse
import csv
import hashlib
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import fmean, median

import numpy as np


def source(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
    ):
        raise ValueError("Wrong version of Pacific table")
    cells = defaultdict(list)
    with path.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["nclicks"] != "5" or "#N/A" in (r["clan_name"], r["loc"], r["coda_type"]):
                continue
            try:
                day = datetime.strptime(r["date"], "%Y-%m-%d").date()
            except ValueError:
                continue
            g = tuple(float(r[f"ICI{k}"]) for k in range(1, 5))
            if all(t > 0 for t in g):
                cells[day.year, r["loc"]].append((i, day, r["coda_type"], g))
    return cells


def fit(groups):
    """Transform a test vector for four metrics. No explicit matrix inverse."""
    codes = sorted(groups)
    centres = []
    sums = []
    for code in codes:
        x = groups[code]
        mu = list(map(median, zip(*x)))
        centres.append(mu)
        residual = np.subtract(x, mu)
        sums.append(np.einsum("ij,ik->jk", residual, residual))
    pooled = sum(sums) / sum(map(len, groups.values()))
    scale = np.sqrt(pooled.diagonal())
    cov = np.where(np.eye(4), pooled, pooled * .8)
    lower = np.linalg.cholesky(cov)
    rho = fmean(cov[i, j] / (scale[i] * scale[j]) for i in range(4) for j in range(i))
    variance = np.array([.5 * (m.diagonal() / len(groups[c]) + scale**2)
                         for c, m in zip(codes, sums)])
    correction = [math.log(math.prod(v)) for v in variance]

    def classify(values):
        residual = np.subtract(values, centres)
        transformed = np.linalg.solve(lower, residual.T)
        z = residual / scale
        full = (transformed**2).sum(axis=0)
        diag = (z**2).sum(axis=1)
        # For four coordinates, the common-correlation eigenvalue along
        # the all-ones direction is 1+3*rho, with three others 1-rho.
        projection = z.sum(axis=1)**2 / 4
        equal = (diag - projection) / (1-rho) + projection / (1+3*rho)
        local = (residual**2 / variance).sum(axis=1) + correction
        return tuple(codes[np.argmin(d)] for d in (full, diag, equal, local))

    return classify


def verify(cells, details, mode):
    transform = tuple if mode == "seconds" else lambda g: tuple(map(math.log, g))
    by_day = defaultdict(list)
    example = {}
    for (year, loc), rows in cells.items():
        training, coverage = defaultdict(list), defaultdict(set)
        for (y, a), other in cells.items():
            if a == loc or y in range(year-2, year+3) or (mode == "past" and y >= year):
                continue
            for _, day, label, g in other:
                training[label].append(transform(g))
                coverage[label].add(y)
        groups = {k: v for k, v in training.items() if len(v) >= 20 and len(coverage[k]) >= 3}
        if len(groups) < 2:
            continue
        classify = fit(groups)
        for i, day, label, g in rows:
            if label not in groups:
                continue
            pred = classify(transform(g))
            if details.pop((mode, i)) != (label, *pred):
                raise AssertionError((mode, i, label, pred))
            by_day[day].append(tuple(t == label for t in pred))
            if (pred[0] == label) != (pred[2] == label):
                example.setdefault((year, pred[0] == label), (i, label, pred[0], pred[2]))

    yearly = defaultdict(list)
    for day, rows in by_day.items():
        yearly[day.year].append(tuple(map(fmean, zip(*rows))))
    annual = [tuple(map(fmean, zip(*yearly[y]))) for y in sorted(yearly)]
    print(mode, sum(map(len, by_day.values())), "calls,", len(by_day), "dates,", len(annual), "years")
    print("  means", *(f"{fmean(v):.9f}" for v in zip(*annual)))
    advantage = [row[0] - row[2] for row in annual]
    draws = np.random.default_rng(37022).choice(advantage, size=(9999, len(annual)))
    lo, hi = np.quantile(np.mean(draws, axis=1), [.025, .975])
    print(f"  primary {fmean(advantage):+.9f} [{lo:+.9f}, {hi:+.9f}]")
    if mode == "main":
        worst = sorted(yearly)[advantage.index(min(advantage))]
        print("  first loss to shared in worst year (year, CSV row, type, full, shared)",
              worst, *example[worst, False])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("details", type=Path)
    args = parser.parse_args()
    cells = source(args.source)
    details = {}
    with args.details.open(encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        next(reader)
        for mode, row, *codes in reader:
            key = mode, int(row)
            if key in details:
                raise ValueError("Duplicate prediction")
            details[key] = tuple(codes)
    for mode in ("main", "seconds", "past"):
        verify(cells, details, mode)
    if details:
        raise AssertionError("Unexpected extra predictions")
    print("All labels and four predictions per case match.")
