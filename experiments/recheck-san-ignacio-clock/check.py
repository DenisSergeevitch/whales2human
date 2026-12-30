"""Compare clock corrections on published transponder batch summaries."""

import argparse
import csv
import math
from dataclasses import dataclass
from datetime import datetime
from itertools import combinations
from pathlib import Path


TARGET_MS = 1.0


@dataclass(frozen=True)
class Batch:
    time: datetime
    median: float
    iqr: float
    correction: tuple[float, float] | None
    rounding: float


def read_batches(path):
    groups = {"RO": [], "GB": []}
    keys = set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            group = row["array"]
            time = datetime.strptime(row["datetime"], "%Y-%m-%dT%H:%M:%S")
            key = group, time
            if key in keys:
                raise ValueError(f"Duplicate batch {group} {time}")
            keys.add(key)
            median, iqr, rounding = (
                float(row[field]) for field in ("median_ms", "iqr_ms", "rounding_ms")
            )
            if not all(math.isfinite(v) for v in (median, iqr, rounding)):
                raise ValueError(f"Nonfinite table value for {group} {time}")
            if iqr < 0 or rounding < 0:
                raise ValueError(f"Negative IQR or precision for {group} {time}")
            lower, upper = row["q_lo_ms"], row["q_hi_ms"]
            correction = None
            if lower or upper:
                correction = float(lower), float(upper)
                if not all(math.isfinite(v) for v in correction) or correction[1] - correction[0] < 2:
                    raise ValueError(f"Invalid curve interval for {group} {time}")
            groups[group].append(Batch(time, median, iqr, correction, rounding))
    return {key: sorted(rows, key=lambda row: row.time) for key, rows in groups.items()}


def feasible(points, error):
    """Find whether there is a slope with a shared admissible intercept."""
    slope_lower, slope_upper = -math.inf, math.inf
    for (left_t, left_low, left_high), (right_t, right_low, right_high) in combinations(points, 2):
        gap = right_t - left_t
        slope_lower = max(slope_lower, (right_low - left_high - 2 * error) / gap)
        slope_upper = min(slope_upper, (right_high - left_low + 2 * error) / gap)
    return slope_lower <= slope_upper


def minimum_error(points):
    lower = 0.0
    upper = max(high for _, _, high in points) - min(low for _, low, _ in points)
    while upper - lower > 0.0000001:
        middle = (lower + upper) / 2
        if feasible(points, middle):
            upper = middle
        else:
            lower = middle
    return (lower + upper) / 2


def independent_minimum(points):
    """Solve every crossing of one lower and one upper slope constraint."""
    lower_envelope, upper_envelope = [], []
    for (left_t, left_low, left_high), (right_t, right_low, right_high) in combinations(points, 2):
        gap = right_t - left_t
        lower_envelope.append(((right_low - left_high) / gap, 2 / gap))
        upper_envelope.append(((right_high - left_low) / gap, 2 / gap))
    return max(
        0.0,
        max((low - high) / (lower_rate + upper_rate)
            for low, lower_rate in lower_envelope for high, upper_rate in upper_envelope),
    )


def ambient_error(rows, allowance):
    return max(
        (abs(a.median - b.median) + allowance(a) + allowance(b)) / 2
        for a, b in combinations(rows, 2)
    )


def points_for(rows, sign, allowance, use_midpoint):
    origin = rows[0].time
    points = []
    for row in rows:
        low, high = row.correction
        if sign < 0:
            low, high = -high, -low
        if use_midpoint:
            low = high = (low + high) / 2
        points.append((
            (row.time - origin).total_seconds() / 86400,
            row.median + low - allowance(row),
            row.median + high + allowance(row),
        ))
    return points


def compare(rows, label, allowance, use_midpoint=False):
    ambient = ambient_error(rows, allowance)
    result = []
    for sign in (1, -1):
        points = points_for(rows, sign, allowance, use_midpoint)
        estimate = minimum_error(points)
        independent = independent_minimum(points)
        if abs(estimate - independent) > 0.001:
            raise RuntimeError("The two affine solvers disagree by more than 0.001 ms")
        result.append(estimate)
    print(f"  {label}: ambient {ambient:.3f} ms; affine + {result[0]:.3f} ms, - {result[1]:.3f} ms")
    return ambient, result


def report(group, batches):
    rows = [row for row in batches if row.correction is not None]
    dates = sorted({row.time.date() for row in rows})
    print(f"{group}: {len(rows)}/{len(batches)} eligible batches, {len(dates)} eligible dates")
    if len(dates) < 3:
        print("  Unresolved: fewer than three eligible dates")
        return

    compare(rows, "Midpoints", lambda row: 0.0, use_midpoint=True)
    compare(rows, "Reading intervals", lambda row: 0.0)
    ambient, affine = compare(rows, "Reading and printing", lambda row: row.rounding)
    compare(rows, "With full IQR", lambda row: row.rounding + row.iqr)
    compare(rows, "With path variation", lambda row: row.rounding + 0.1)
    if ambient <= TARGET_MS and min(affine) > TARGET_MS:
        print("  Both lag conventions require more than 1 ms for the affine fit")
    elif max(affine) <= TARGET_MS:
        print("  Affine fit within 1 ms remains possible under either convention")
    else:
        print("  Necessity of nonlinear correction unresolved")
    for date in dates:
        if len(dates) <= 3:
            print(f"  Without {date}: fewer than three eligible dates")
        else:
            keep = [row for row in rows if row.time.date() != date]
            compare(keep, f"Without {date}", lambda row: row.rounding)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("picks", type=Path)
    args = parser.parse_args()
    for group, batches in read_batches(args.picks).items():
        report(group, batches)
    print("Affine solvers agree to 0.001 ms on all scored comparisons")


if __name__ == "__main__":
    main()
