"""Calibration constraints retain the correlation between intercept and slope."""
from region import box, cut


def residual(row, point):
    offset, drift = point
    return row.b - row.a + offset + row.b * drift / 1_000_000


def constrain(poly, row, bounds):
    lo, hi = bounds
    poly = cut(poly, lambda p: residual(row, p) - lo)
    return cut(poly, lambda p: hi - residual(row, p))


def fit(trial):
    poly = box(trial.offset, trial.drift)
    for anchor in trial.anchors:
        poly = constrain(poly, anchor, anchor.residual)
        if not poly:
            return [], anchor.name
    return poly, None


def extent(poly, row):
    values = [residual(row, p) for p in poly]
    return min(values), max(values)
