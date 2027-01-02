"""Recompute #1624 secondary gains on the fixed, scored S09 table."""
import csv
import hashlib
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).resolve().parents[1] / "norway-beat/pace-rows.csv"
DIGEST = "7bffbe46057e224145a7300aa1777419e76fe76b92bcf8f8eb1295f9471aab81"
FIELDS = "db_next db_prev b_pace da_prev a_pace".split()


def read():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected pace table")
    with SOURCE.open() as f:
        rows = list(csv.DictReader(f))
    dates = sorted({r["encounter"] for r in rows})
    groups = {d: [r for r in rows if r["encounter"] == d] for d in dates}
    data = {d: np.array([[float(r[k]) for k in FIELDS] for r in group])
            for d, group in groups.items()}
    if not all(np.isfinite(x).all() for x in data.values()):
        raise ValueError("Missing measurement")
    return groups, data


def residuals(train, test, width):
    x = train[:, 1:width]
    slope, _, rank, _ = np.linalg.lstsq(x, train[:, 0], rcond=None)
    if rank < x.shape[1]:
        raise ValueError("Deficient design")
    return test[:, 0] - test[:, 1:width] @ slope


def fold(others, test):
    raw = np.vstack(others)
    within = np.vstack([a - a.mean(0) for a in others])
    centered = test - test.mean(0)
    past = test - raw.mean(0)
    outcome_only = centered.copy()
    outcome_only[:, 0] = past[:, 0]
    errors = []
    for width in (3, 5):
        original = residuals(within, centered, width)
        primary = residuals(within, past, width)
        # Independent normal equations with file intercepts, averaged
        # over training rows to get the intercept for an unseen file.
        x = raw[:, 1:width]
        indicators = np.repeat(np.eye(len(others)), list(map(len, others)), axis=0)
        design = np.column_stack((x, indicators))
        beta = np.linalg.solve(design.T @ design, design.T @ raw[:, 0])
        bias = indicators.mean(0) @ beta[width-1:]
        check = test[:, 0] - test[:, 1:width] @ beta[:width-1] - bias
        np.testing.assert_allclose(check, primary, atol=1e-10, rtol=0)
        np.testing.assert_allclose(original @ original + len(test)*check.mean()**2,
                                   primary @ primary, atol=1e-10, rtol=0)
        errors.append([original, residuals(within, outcome_only, width), primary,
                       residuals(raw - raw.mean(0), past, width)])
    own, both = np.square(errors)
    if np.any(own.sum(axis=1) == 0):
        raise ValueError("Zero baseline error")
    return 1 - both.sum(axis=1)/own.sum(axis=1), own[2], both[2]


def show(label, gains):
    print(label, *(f"{g:+.8f}" for g in gains))


def main():
    groups, data = read()
    print("date original outcome-only training-means pooled")
    for drop in [None, *data]:
        dates = [d for d in data if d != drop]
        scores = []
        for d in dates:
            gains, own, both = fold([data[k] for k in dates if k != d], data[d])
            scores.append(gains)
            if drop is None:
                show(d, gains)
                diff = np.sqrt(both) - np.sqrt(own)
                i = diff.argmax()
                r = groups[d][i]
                print(f"  n={len(diff)} SSE={own.sum():.7f}/{both.sum():.7f}",
                      "better/tied/worse", (diff < 0).sum(), (diff == 0).sum(),
                      (diff > 0).sum(), "worst bin/A/B", r["bin"], r["track_a"],
                      r["track_b"], f"errors={own[i]**.5:.6f}/{both[i]**.5:.6f}")
        avg = np.average(scores, axis=0, weights=[len(data[d]) for d in dates])
        if drop is None and round(float(avg[0]), 4) != -0.0005:
            raise ValueError("Parent score did not reproduce")
        show("omit " + drop if drop else "all", avg)


if __name__ == "__main__":
    main()
