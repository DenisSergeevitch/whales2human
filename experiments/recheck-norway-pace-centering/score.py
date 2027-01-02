"""Replay the published anomaly fit and audit early predictions in raw units."""

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import numpy as np

BLOB = (
    "17a427defdd6b1d084c02b253203027dbef7eb91:"
    "experiments/norway-beat/pace-rows.csv"
)
SHA256 = "7bffbe46057e224145a7300aa1777419e76fe76b92bcf8f8eb1295f9471aab81"
DATES = ("2023-12-01", "2023-12-19", "2023-12-24", "2023-12-29", "2024-01-01", "2024-01-11")
KEY = ("encounter", "bin", "track_a", "track_b")
FIELDS = ("db_next", "db_prev", "b_pace", "da_prev", "a_pace")


def load():
    raw = subprocess.check_output(["git", "show", BLOB])
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Pace table digest differs from the frozen plan")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8")))
    if tuple(reader.fieldnames) != (*KEY, *FIELDS, "da_next"):
        raise ValueError("Unexpected pace table schema")
    rows = {date: [] for date in DATES}
    keys = set()
    for row in reader:
        date = row["encounter"]
        key = (date, *(int(row[name]) for name in KEY[1:]))
        if key in keys:
            raise ValueError(f"Duplicate row key {key}")
        keys.add(key)
        rows[date].append((key, [float(row[name]) for name in FIELDS]))
    if len(keys) != 4774 or any(not group for group in rows.values()):
        raise ValueError("Unexpected date coverage or number of rows")
    panels = {date: np.array([values for _, values in group]) for date, group in rows.items()}
    if any(not np.isfinite(panel).all() for panel in panels.values()):
        raise ValueError("Nonfinite used field")
    return rows, panels


def fit(train, n_features, intercept):
    x = train[:, 1 : n_features + 1]
    design = np.column_stack((np.ones(len(x)), x)) if intercept else x
    return np.linalg.lstsq(design, train[:, 0], rcond=None)[0]


def forecast(test, beta, intercept):
    x = test[:, 1 : len(beta) + 1 - intercept]
    if intercept:
        return beta[0] + x @ beta[1:]
    mean = test.mean(axis=0)
    return mean[0] + (x - mean[1 : len(beta) + 1]) @ beta


def audit(rows, panels):
    report, misses = [], []
    for date, test in panels.items():
        bins = np.array([key[1] for key, _ in rows[date]])
        mid = (int(bins.min()) + int(bins.max())) // 2
        early, late = bins < mid, bins > mid
        if not early.any() or not late.any():
            raise ValueError(f"No split support for {date}")
        for method in ("anomaly", "raw"):
            intercept = method == "raw"
            others = [panel for day, panel in panels.items() if day != date]
            train = np.concatenate(others if intercept else [p - p.mean(axis=0) for p in others])
            sse, errors, shifts = [], [], {}
            for n_features in (2, 4):
                beta = fit(train, n_features, intercept)
                pred = forecast(test, beta, intercept)
                loss = (test[:, 0] - pred) ** 2
                errors.append(loss)
                sse.append(float(loss.sum()))
                for col, field in enumerate(FIELDS):
                    changed = test.copy()
                    changed[late, col] += 0.01
                    delta = np.abs(forecast(changed, beta, intercept)[early] - pred[early])
                    shifts[f"{n_features}:{field}"] = [
                        int(np.count_nonzero(delta > 1e-12)),
                        float(delta.max()),
                    ]
            if sse[0] == 0:
                raise ValueError(f"Zero baseline SSE for {date} ({method})")
            if intercept and any(count for count, _ in shifts.values()):
                raise AssertionError("Training-only prediction changed under a suffix edit")
            lost = [key for (key, _), worse in zip(rows[date], errors[1] > errors[0]) if worse]
            misses.extend((method, *key) for key in lost)
            report.append(dict(date=date, method=method, n=len(test), early=int(early.sum()),
                               late=int(late.sum()), sse=sse, gain=1 - sse[1] / sse[0],
                               lost=len(lost), shifts=shifts))
    return report, misses


def summarize(report):
    for method in ("anomaly", "raw"):
        subset = [row for row in report if row["method"] == method]
        n = sum(row["n"] for row in subset)
        gain_total = sum(row["gain"] * row["n"] for row in subset)
        omissions = [(gain_total - row["gain"] * row["n"]) / (n - row["n"]) for row in subset]
        print(f"{method}: {n} rows, row-weighted gain {gain_total / n:+.9f}, "
              f"equal-encounter gain {np.mean([row['gain'] for row in subset]):+.9f}, "
              f"omission range {min(omissions):+.9f} to {max(omissions):+.9f}")
        mse = [sum(row["sse"][i] for row in subset) / n for i in (0, 1)]
        print(f"  pooled MSE {mse[0]:.9f} -> {mse[1]:.9f}")
        for row in subset:
            print(f"  {row['date']} n={row['n']} early={row['early']} late={row['late']} "
                  f"SSE={row['sse'][0]:.9f}/{row['sse'][1]:.9f} "
                  f"gain={row['gain']:+.9f} losses={row['lost']}")
        for key in subset[0]["shifts"]:
            changes = [row["shifts"][key] for row in subset]
            print(f"  {key}: {sum(n for n, _ in changes)} early predictions changed, "
                  f"max {max(x for _, x in changes):.9f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--misses", type=Path)
    args = parser.parse_args()
    report, misses = audit(*load())
    if args.misses:
        with args.misses.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(("method", *KEY))
            writer.writerows(misses)
    if args.json:
        print(json.dumps(report))
    else:
        summarize(report)


if __name__ == "__main__":
    main()
