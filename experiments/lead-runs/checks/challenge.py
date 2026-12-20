"""Conditional smoothness bounds for the two S19A April annotation windows."""

import csv
import json
import sys
from decimal import Decimal as D
from itertools import accumulate, combinations
from statistics import median

MS = D(1000)
BASE_OFFSET = D(2000)


def clicked(row):
    return list(accumulate([D(row["TsTo"])] + [D(row[f"ICI{i}"]) for i in range(1, 5)]))


def point(p):
    t, d, coda, click, role = p
    return {
        "b_time": t,
        "offset_after_2000s_ms": d * MS,
        "coda": coda,
        "click": click,
        "b_role": role,
    }


def lipschitz(points, error):
    """Exact lower bound if every observed offset differs from a single path by <=error."""

    def score(pair):
        (a, b) = pair
        return max(D(0), abs(b[1] - a[1]) - 2 * error) / (b[0] - a[0])

    witness = max(combinations(sorted(points), 2), key=score)
    return {"ms_per_second": score(witness) * MS, "points": list(map(point, witness))}


def curvature(points, error):
    """Lower bound on maximum |path''| from three observations and uniform offset error."""

    def score(triple):
        a, b, c = triple
        h = b[0] - a[0]
        k = c[0] - b[0]
        jump = (c[1] - b[1]) / k - (b[1] - a[1]) / h
        return 2 * max(D(0), abs(jump) - 2 * error * (1 / k + 1 / h)) / (h + k)

    witness = max(combinations(sorted(points), 3), key=score)
    return {
        "ms_per_second_squared": score(witness) * MS,
        "points": list(map(point, witness)),
    }


def best_affine(points):
    """Minimum worst offset error for a common linear drift and arbitrary intercept."""
    ts = [(p[0] - points[0][0], p[1]) for p in points]
    slopes = {D(0)} | {(b[1] - a[1]) / (b[0] - a[0]) for a, b in combinations(ts, 2)}

    def width(slope):
        residual = [y - slope * t for t, y in ts]
        return max(residual) - min(residual)

    slope = min(slopes, key=lambda s: (width(s), abs(s)))
    return {
        "slope_ms_per_s": slope * MS,
        "worst_error_ms": width(slope) * MS / 2,
        "flat_worst_error_ms": width(D(0)) * MS / 2,
    }


def main(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    b = rows[2754 - 2 : 2754 - 2 + 16]
    a = rows[2684 - 2 : 2684 - 2 + 16]
    assert all(x["REC"] == "sw091b002_13142" and x["nClicks"] == "5" for x in b)
    assert all(x["REC"] == "sw091a003_15145" and x["nClicks"] == "5" for x in a)
    assert b[0]["TsTo"] == "13166.7178" and a[0]["TsTo"] == "15166.9141"
    assert all(x["Whale"] != y["Whale"] for x, y in zip(b, a))
    by_coda, group = [], {}
    for i, (x, y) in enumerate(zip(b, a), 1):
        pts = [
            (t, u - t - BASE_OFFSET, i, j, x["Whale"])
            for j, (t, u) in enumerate(zip(clicked(x), clicked(y)), 1)
        ]
        med = median(p[1] for p in pts[1:])
        span = max(p[1] for p in pts[1:]) - min(p[1] for p in pts[1:])
        err = max(abs(D(x[f"ICI{k}"]) - D(y[f"ICI{k}"])) for k in range(1, 5))
        group.setdefault(x["Whale"], []).append(med * MS)
        by_coda.append(
            {
                "points": pts,
                "noninitial_median_ms": med * MS,
                "noninitial_spread_ms": span * MS,
                "largest_ici_difference_ms": err * MS,
            }
        )

    points = [p for x in by_coda for p in x["points"]]
    first_twelve = [p for p in points if p[2] <= 12 and p[3] >= 2]
    overlap = [p for p in first_twelve if p[2] <= 2]
    full = [p for p in points if p[2] != 13 and p[3] >= 2]
    # An index shift is tested against a common offset chosen without pairing click indices.
    reference = median(p[1] for p in first_twelve)
    off_index = []
    label_pair_naive = []
    for x, y in zip(b, a):
        xx, yy = clicked(x), clicked(y)
        off_index.extend(
            abs(u - t - BASE_OFFSET - reference) * MS
            for i, t in enumerate(xx)
            for j, u in enumerate(yy)
            if i != j
        )
    for k in range(0, len(b), 2):
        label_pair_naive.extend(
            abs(D(a[k + 1 - i]["TsTo"]) - D(b[k + i]["TsTo"]) - BASE_OFFSET - reference)
            * MS
            for i in range(2)
        )

    result = {
        "by_coda": [{**d, "points": list(map(point, d["points"]))} for d in by_coda],
        "noninitial_coda_medians_ms_by_b_role": group,
        "smallest_within_coda_off_index_residual_ms": min(off_index),
        "smallest_reversed_pair_onset_residual_ms": min(label_pair_naive),
    }
    for tag, rec in [("sw091a", a), ("sw091b", b)]:
        lag = [y - x for x, y in zip(clicked(rec[0]), clicked(rec[1]))]
        result[f"{tag}_opening_copy_lag_spread_ms"] = (max(lag) - min(lag)) * MS
    for label, subset in [
        ("overlapping_opening_noninitial", overlap),
        ("first12_noninitial", first_twelve),
        ("exclude13_noninitial", full),
        ("all16_noninitial", [p for p in points if p[3] >= 2]),
    ]:
        result[label] = {
            error: {
                "slope": lipschitz(subset, D(error) / MS),
                "curvature": curvature(subset, D(error) / MS),
            }
            for error in ("0", "0.1", "0.25", "0.5", "1", "1.5", "2", "2.5")
        }
        result[label]["best_affine"] = best_affine(subset)
    print(json.dumps(result, default=str, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
