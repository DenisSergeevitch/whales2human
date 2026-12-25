"""Verify the two published summary tables across numerical-library builds."""

import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def compare(reference, result, metrics):
    with reference.open(newline="") as left, result.open(newline="") as right:
        expected, actual = csv.reader(left), csv.reader(right)
        header = next(expected)
        if next(actual, None) != header or not metrics.issubset(header):
            raise ValueError(f"{result.name} has an unexpected header")
        maximum = 0.0
        for line, (x, y) in enumerate(zip(expected, actual, strict=True), start=2):
            for field, a, b in zip(header, x, y, strict=True):
                if field in metrics:
                    error = abs(float(a) - float(b))
                    if math.isfinite(error) and error <= 1e-12:
                        maximum = max(maximum, error)
                        continue
                elif a == b:
                    continue
                raise ValueError(f"{result.name} row {line}, {field} differs from {reference.name}")
    print(f"{result.name} matches {reference.name} (largest absolute error {maximum:.3g})")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    compare(HERE / "dates.csv", out / "by-date.csv", {"coef", "baseline", "personal", "recent"})
    compare(HERE / "balanced.csv", out / "check/balanced.csv", {"same", "other", "all", "mixed_n"})
