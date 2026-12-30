"""Last-minute depth updates on the fixed #4406 cohort. See plan.md."""

from bisect import bisect_left
from collections import Counter
from itertools import product
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "depth-delay"))
import run as parent

S, MINUTE, OFFSET = parent.S, parent.MINUTE, parent.OFFSET
C = 1500
AGES = 60


class Case(NamedTuple):
    hour: int
    x: float
    lag: float
    gaps: np.ndarray  # signed A minus B, latest first


def signed_gap(pressure, cutoff):
    # Preserve direction across a crossing. The parent returns only magnitude.
    magnitude = parent.checked_gap(pressure, cutoff)
    if magnitude is None:
        return None
    last = [bisect_left(rows, (cutoff,)) - 1 for rows in pressure]
    t = min(rows[j][0] for rows, j in zip(pressure, last))
    depths = []
    for rows, j in zip(pressure, last):
        end, z = rows[j]
        if end != t:
            start, previous = rows[j-1]
            z = previous + (z-previous)*((t-start)/(end-start))
        depths.append(z)
    gap = depths[0] - depths[1]
    if abs(gap) != magnitude:
        raise ValueError("Depth lookup differs from #4406")
    return gap


def sample(marks, pressure, ms):
    a, b = marks
    q = max(int(a[0]), int(b[0])+OFFSET) + 10860*S
    split = q + 5*parent.HOUR
    end = min(int(a[-1]), int(b[-1])+OFFSET) - MINUTE
    tol = ms * (S//1000)
    periods = []
    for lo, hi, count in ((q+MINUTE, split, 22 if ms == 5 else 21), (split+MINUTE, end, 20)):
        left = parent.groups(a, lo, hi, 13)
        right = parent.groups(b, lo-OFFSET, hi-OFFSET, 1)
        links, hits, unique = parent.match(left, right, tol)
        decoy = parent.match(left, right, tol, reverse=True)[0]
        print(ms, "ms eligible A/B, any/unique/kept/reversed",
              len(left[1]), len(right[1]), hits, unique, len(links), len(decoy))
        if len(links) != count or decoy:
            raise ValueError("Unexpected matches against #4406")
        if hi == split:
            early_a = parent.groups(a[a < hi], lo, hi, 13)
            early_b = parent.groups(b[b < hi-OFFSET], lo-OFFSET, hi-OFFSET, 1)
            if parent.match(early_a, early_b, tol)[0] != links:
                raise ValueError("Future clicks changed calibration")
        cases = []
        updates = Counter()
        for i, j in links:
            x = int(b[j])
            cutoff = x + OFFSET - 10*S
            if cutoff >= int(a[i]):
                raise ValueError("Pressure cutoff reached the A start")
            gaps = [signed_gap(pressure, cutoff-k*MINUTE) for k in range(AGES+3)]
            if None in gaps:
                print("Inconclusive, missing pressure history at B rank", len(cases)+1)
                return None
            # Descriptive only. Multiple links can share both pressure endpoints.
            updates[tuple(bisect_left(rows, (cutoff,)) for rows in pressure)] += 1
            hour = 1 + (x+OFFSET-q)//parent.HOUR
            cases.append(Case(hour, x/S, (int(a[i])-x-OFFSET)/S, np.array(gaps)))
        print("links by hour", dict(Counter(r.hour for r in cases)),
              "distinct pressure updates", len(updates), "most links at one", max(updates.values()))
        periods.append(cases)
    if [len(parent.hours(rows)) for rows in periods] != [3, 6]:
        raise ValueError("Unexpected occupied hours")
    return periods


def hourly(rows, values, reduce=np.mean):
    hours = np.array([r.hour for r in rows])
    return np.array([reduce(values[hours == h], axis=0) for h in np.unique(hours)])


def target(rows, offset=0, ppm=0):
    return np.array([abs(r.lag - offset - ppm*1e-6*r.x) for r in rows])


def fit(rows, y, age):
    gaps = np.array([r.gaps[age] for r in rows])
    lengths = np.sqrt(np.maximum(0, (C*y)**2 - gaps**2))
    return np.median(hourly(rows, lengths, np.median))


def predictors(gaps):
    latest, hold = gaps[:, :-2], gaps[:, 1:-1]
    return np.stack((latest, hold, 2*hold - gaps[:, 2:]), axis=-1)


def errors(rows, y, length):
    # Axes are links, ages and the three rules (update, hold, trend).
    g = predictors(np.stack([r.gaps for r in rows]))
    return 1000 * abs(np.hypot(length, g)/C - y[:, None, None])


def gains(scores):
    return scores[..., 1:] - scores[..., :1]


def compare(train, test, age=0, offset=0, ppm=0):
    h = fit(train, target(train, offset, ppm), age)
    err = errors(test, target(test, offset, ppm), h)
    return gains(hourly(test, err[:, 0]).mean(axis=0))


def spread(by_hour):
    if len(by_hour) != 6:
        raise ValueError("Expected six test hours")
    draws = np.array(list(product(range(6), repeat=6)))
    return np.percentile(by_hour[draws].mean(axis=1), [2.5, 97.5], axis=0)


def decision(actual, shifted, omissions):
    return (np.all(actual >= 10) and np.all(actual > np.median(shifted, axis=0))
            and np.all(omissions > 0))


def fmt(values):
    return " ".join(f"{v:.3f}" for v in values)


def run(root):
    marks, pressure = parent.read(root)
    sample5 = sample(marks, pressure, 5)
    if sample5 is None:
        return
    train, test = sample5
    y0, y = target(train), target(test)
    h = fit(train, y0, 0)
    err = errors(test, y, h)
    per_hour = hourly(test, err)
    scores = per_hour.mean(axis=0)
    delta = gains(scores)
    gap = np.stack([r.gaps for r in test])[:, :AGES+1]
    lengths = [fit(train, y0, k) for k in range(AGES+1)]
    refit = hourly(test, 1000*abs(np.hypot(lengths, gap)/C - y[:, None])).mean(axis=0)
    fixed = np.median(hourly(train, C*y0, np.median))
    baseline = hourly(test, 1000*abs(fixed/C-y)).mean()
    original = [baseline, scores[0, 0], refit[10]]
    print("parent fixed/recent/old ms", fmt(original))
    if fmt(original) != "406.948 369.249 408.245" or round(scores[10, 0], 3) != 387.429:
        raise ValueError("Parent comparison differs")

    print("common H metres", fmt([h]), "order update hold trend")
    for rank, (case, row) in enumerate(zip(test, err[:, 0]), 1):
        print("link", rank, case.hour, fmt(row))
    for hour, row in zip(parent.hours(test), per_hour[:, 0]):
        print("hour", hour, fmt(row))
    print("mean errors", fmt(scores[0]), "gains", fmt(delta[0]))
    print("within 100 ms", *(err[:, 0] <= 100).sum(axis=0))
    for name, d in zip(("hold", "trend"), gains(err[:, 0]).T):
        print("update vs", name, "W/L/T", sum(d > 0), sum(d < 0), sum(d == 0))
    for label, row in zip(("low", "high"), spread(gains(per_hour[:, 0]))):
        print("hour bootstrap", label, fmt(row))
    print("age, common H error, refitted error, gains vs hold and trend (ms)")
    for k, row in enumerate(delta):
        print("age", k, fmt([scores[k, 0], refit[k], *row]))
    for name, column in (("common", scores[:, 0]), ("refitted", refit)):
        print(name, "older wins", sum(column[1:] < column[0]),
              "best older minute", 1+column[1:].argmin(), "ms", fmt([min(column[1:])]))
    print("older gain medians", fmt(np.median(delta[1:], axis=0)),
          "tie or beat latest", *(delta[1:] >= delta[0]).sum(axis=0))
    omitted = []
    for label, rows in (("calibration", train), ("test", test)):
        for hour in parent.hours(rows):
            keep = [r for r in rows if r.hour != hour]
            pair = compare(keep, test) if rows is train else compare(train, keep)
            omitted.append(pair)
            print("omit", label, hour, fmt(pair))
    passed = decision(delta[0], delta[1:], np.array(omitted))
    print("Freshness decision", "pass" if passed else "fail")

    short = abs(gap[:, 0]) - C*y
    print("depth excess >0 m and >30 m", sum(short > 0), sum(short > 30))
    for age in (1, 10):
        print("H from minute", age, "gains", fmt(compare(train, test, age=age)))
    for d in (-.110, .110):
        print("offset seconds", d, "gains", fmt(compare(train, test, offset=d)))
    drift = np.array([compare(train, test, ppm=p) for p in range(-50, 51)])
    print("both gains >= 10 ms at", np.all(drift >= 10, axis=1).sum(), "of 101 drifts")
    strict = sample(marks, pressure, 2)
    if strict is not None:
        print("2 ms gains", fmt(compare(*strict)))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: age.py INPUT_ROOT")
    run(Path(sys.argv[1]))
