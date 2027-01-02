"""Reconstruct horizontal ranges at matched B starts. See plan.md."""

import gzip
from itertools import product
from math import cos, radians
from pathlib import Path
import runpy
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohort import EXPERIMENTS, TAGS, recover, verify

ORIGIN = 1567071796.0406263
PRESSURE = 1567071795.4
C = 1500
# Session ends in UTC seconds, with outward-rounded zero-error bounds from #4412.
ENDS = 1567036800 + np.array([62581, 71461, 86400 + 14221])
LIMITS = np.array([[0, 392], [635, 1195], [1728, 2635]])
METHODS = ("fitted", "median", "moving", "unclipped")
SCALE = np.array([111200*cos(radians(69.45)), 111200])


def positions(table, tag, time):
    pick = table["Deploy"] == tag
    rows = np.column_stack([table[k][pick] for k in (time, "Lon", "Lat")])
    rows = rows[np.isfinite(rows).all(axis=1)]
    rows[:, 1:] *= SCALE
    rows = rows[rows[:, 0].argsort()]
    if np.any(np.diff(rows[:, 0]) <= 0):
        raise ValueError("Duplicate position time")
    return rows


def tracks(root):
    reader = runpy.run_path(str(EXPERIMENTS / "tagged-course/norway/table.py"))
    path = root / "S2648R/experiment_clean.RData"
    verify(path, reader["HASH"])
    fields = ("Deploy", "Lat", "Lon", "mid_time", "latlon_class",
              "Startcue", "Startcue_UTC", "Endcue_UTC")
    with gzip.open(path) as f:
        raw = f.read()
    d = reader["frame"](raw, 684560657, fields)
    m = reader["frame"](raw, reader["AT"], ("Deploy", "datetime", "Lat", "Lon"))
    result = []
    for tag, n in zip(TAGS, (34, 24)):
        pick = d["Deploy"] == tag
        start = d["Startcue_UTC"][pick]
        mid = d["mid_time"][pick]
        if tag == TAGS[1] and not np.all(abs(start - d["Startcue"][pick] - ORIGIN) <= .001):
            raise ValueError("B origin mismatch")
        rows = positions(d, tag, "mid_time")
        if (len(mid) != n or len(rows) != n
                or not np.all(d["latlon_class"][pick] == 3)
                or not np.all(abs(mid - (start + d["Endcue_UTC"][pick])/2) <= .001)):
            raise ValueError("Dive positions differ from #4412")
        result.append(rows)
    return result, positions(m, TAGS[0], "datetime")


def position(track, t):
    times = track[:, 0]
    j = np.searchsorted(times, t)
    if j < len(times) and times[j] == t:
        return track[j, 1:], 0.
    if j == 0 or j == len(times):
        return None, None
    span = times[j] - times[j-1]
    point = track[j-1, 1:] + (track[j, 1:] - track[j-1, 1:]) * ((t - times[j-1])/span)
    return point, span


def limits(a, b, t, speed, error):
    # Each observation contributes its own elapsed time to the motion budget.
    dist = np.linalg.norm(a[:, None, 1:] - b[:, 1:], axis=2)
    slack = speed * (abs(a[:, None, 0] - t) + abs(b[:, 0] - t)) + 2*error
    low = max(0., np.max(dist - slack))
    high = np.min(dist + slack)
    extra = 2*error + 2*speed*(abs(t - ENDS) + 1)
    left = max(low, np.max(LIMITS[:, 0] - extra))
    right = min(high, np.min(LIMITS[:, 1] + extra))
    return left, right, left > low or right < high


def compatible(track, speed, error):
    dist = np.linalg.norm(track[:, None, 1:] - track[:, 1:], axis=2)
    return np.all(dist <= speed * abs(track[:, None, 0] - track[:, 0]) + 2*error)


def geometry(rows, paths, speed, error, origin, detail=False):
    changed = tightened = narrow = 0
    estimates = []
    brackets = []
    for rank, case in enumerate(rows, 1):
        t = origin + case.x
        low, high, tighter = limits(*paths, t, speed, error)
        if low > high:
            print("empty intersection at rank", rank)
            return None
        width = 1000 * (np.hypot(high, case.z) - np.hypot(low, case.z)) / C
        tightened += tighter
        narrow += width <= 200
        (a, sa), (b, sb) = (position(track, t) for track in paths)
        if a is None or b is None:
            print("outside position coverage at rank", rank)
            continue
        raw = np.linalg.norm(a - b)
        moved = np.clip(raw, low, high)
        changed += moved != raw
        estimates.append((moved, raw))
        if detail:
            brackets.append((sa, sb))
            print("rank hour", rank, case.hour, "brackets s, limits m, width ms, h m, map",
                  fmt([sa, sb, low, high, width, moved]), int(tighter))
    if brackets:
        print("median bracket minutes A/B", fmt(np.median(brackets, axis=0) / 60))
    print("points/total, map tightenings, clips, widths <= 200 ms",
          len(estimates), len(rows), tightened, changed, narrow)
    if len(estimates) != len(rows):
        return None
    return np.array(estimates)


def fmt(values):
    return " ".join(f"{x:.3f}" for x in values)


def grouped(rows, values, reduce):
    hours = np.array([p.hour for p in rows])
    return np.array([reduce(values[hours == h], axis=0) for h in np.unique(hours)])


def target(rows, offset, ppm):
    return np.array([abs(p.lag - offset - ppm*1e-6*p.x) for p in rows])


def implied_range(rows, offset=0, ppm=0):
    z = np.array([p.z for p in rows])
    return np.sqrt(np.maximum(0, (target(rows, offset, ppm)*C)**2 - z**2))


def fitted(train, offset=0, ppm=0):
    return np.median(grouped(train, implied_range(train, offset, ppm), np.median))


def errors(rows, h, offset=0, ppm=0):
    z = np.array([p.z for p in rows])
    return 1000 * abs(np.hypot(h, z) / C - target(rows, offset, ppm))


def compare(train, test, estimates, offset=0, ppm=0, detail=False):
    fixed = fitted(train, offset, ppm)
    moving, raw = estimates.T
    constant = np.median(moving)
    err = np.column_stack([errors(test, h, offset, ppm) for h in (fixed, constant, moving, raw)])
    per_hour = grouped(test, err, np.mean)
    means = per_hour.mean(axis=0)
    gains = means[:2] - means[2]
    if detail:
        print("horizontal fitted/median m", fmt([fixed, constant]), *METHODS)
        for rank, row in enumerate(err, 1):
            print("rank", rank, "absolute error ms", " ".join(f"{x:.6f}" for x in row))
        for hour, row in zip(sorted({p.hour for p in test}), per_hour, strict=True):
            print("hour", hour, "MAE ms", fmt(row))
        print("within 100 ms", *(err <= 100).sum(axis=0))
        for name, control in zip(METHODS[:2], err.T[:2]):
            diff = err[:, 2] - control
            print("moving vs", name, "W/L/T", (diff < 0).sum(), (diff > 0).sum(), (diff == 0).sum())
        shifts = [grouped(test, errors(test, np.roll(moving, k)), np.mean).mean()
                  for k in range(1, len(test))]
        print("rotations tied or better", sum(x <= means[2] for x in shifts), "of", len(shifts))
        print("two lowest rotation errors ms", fmt(sorted(shifts)[:2]))
    print("offset ppm", offset, ppm, "means ms", fmt(means), "gains", fmt(gains))
    return gains


def hour_spread(delta):
    """Paired hour differences with both controls frozen. Enumerate this six-hour case."""
    n = len(delta)
    if n != 6:
        raise ValueError("Expected six occupied test hours")
    signs = np.array(list(product((-1, 1), repeat=n)))
    flipped = (signs[:, :, None] * delta).mean(axis=1)
    tails = (abs(flipped) >= abs(delta.mean(axis=0))).sum(axis=0)
    draws = np.array(list(product(range(n), repeat=n)))
    intervals = np.percentile(delta[draws].mean(axis=1), [2.5, 97.5], axis=0)
    return tails, intervals


def hindsight_constant(rows):
    # Above the largest implied range every error increases. Search whole metres.
    grid = np.arange(int(np.ceil(implied_range(rows).max())) + 1)
    scores = grouped(rows, errors(rows, grid[:, None]).T, np.mean).mean(axis=0)
    best = scores.argmin()
    return grid[best], scores[best]


def review_checks(train, test, early, moving):
    print("Exploratory checks after scoring")
    fixed = fitted(train)
    for period, rows, h in (("calibration", train, early), ("test", test, moving)):
        r = np.corrcoef(h, implied_range(rows))[0, 1]
        err = np.column_stack([errors(rows, x) for x in (fixed, h)])
        print(period, "range r", f"{r:.6f}", "fitted/moving ms",
              fmt(grouped(rows, err, np.mean).mean(axis=0)))
    z = np.array([p.z for p in test])
    lag = target(test, 0, 0)
    print("lags below moving/depth-only delays", (lag < np.hypot(moving, z)/C).sum(),
          (lag < z/C).sum(), "of", len(test))
    print("test-only constant m and MAE ms", fmt(hindsight_constant(test)))
    controls = np.column_stack([errors(test, x) for x in (fixed, np.median(moving))])
    delta = grouped(test, errors(test, moving)[:, None] - controls, np.mean)
    tails, intervals = hour_spread(delta)
    for i, name in enumerate(METHODS[:2]):
        print("moving minus", name, "by hour ms", fmt(delta[:, i]),
              "two-sided flips", tails[i], "of 64, bootstrap 95% ms", fmt(intervals[:, i]))


def minute_check(test, paths, minute, fixed, estimates):
    # Post-score diagnostic only. See minutes.md for the frozen comparison.
    ranks, shifts, revised = [], [], []
    for i, case in enumerate(test):
        t = ORIGIN + case.x
        fine, span = position(minute, t)
        if fine is None or span > 61:
            print("missing minute rank/hour", i + 1, case.hour)
            continue
        a, _ = position(paths[0], t)
        b, _ = position(paths[1], t)
        ranks.append(i)
        shifts.append(np.linalg.norm(a - fine))
        revised.append(np.linalg.norm(fine - b))
    print("minute positions", len(minute), "covered", len(ranks), "of", len(test))
    if not ranks:
        return
    rows = [test[i] for i in ranks]
    median = np.median(estimates[:, 0])
    raw = estimates[ranks, 1]
    revised = np.array(revised)
    for label, delta in (("position", shifts), ("distance", abs(raw - revised))):
        print(label, "change median/max m", fmt([np.median(delta), max(delta)]),
              "rank", ranks[np.argmax(delta)] + 1)
    z = [p.z for p in rows]
    delay = 1000 * abs(np.hypot(revised, z) - np.hypot(raw, z)) / C
    print("delay change > 100 ms", (delay > 100).sum())
    errors_by_hour = grouped(rows, np.column_stack(
        [errors(rows, h) for h in (fixed, median, raw, revised)]), np.mean)
    print("fitted median dives minute")
    for h, line in zip(sorted({p.hour for p in rows}), errors_by_hour, strict=True):
        print("minute hour", h, fmt(line))
    print("minute means ms", fmt(errors_by_hour.mean(axis=0)))


def run(root):
    train, test = recover(root)
    base = grouped(test, errors(test, fitted(train)), np.mean).mean()
    if round(base, 3) != 369.249:
        raise ValueError("Original hour-weighted score differs")
    paths, minute = tracks(root)
    for speed, error, origin in ((3, 100, ORIGIN), (2, 100, ORIGIN), (5, 100, ORIGIN),
                                 (3, 0, ORIGIN), (3, 250, ORIGIN), (3, 100, PRESSURE)):
        main = (speed, error, origin) == (3, 100, ORIGIN)
        print("speed error origin", speed, error, origin)
        if not all(compatible(p, speed, error) for p in paths):
            print("Reject: speed conflict")
            continue
        if any(lo > hi for lo, hi, _ in (limits(*paths, s, speed, error) for s in ENDS)):
            print("Reject: map conflict")
            continue
        early = geometry(train, paths, speed, error, origin, main)
        estimates = geometry(test, paths, speed, error, origin, main)
        if early is None or estimates is None:
            print("Inconclusive: insufficient coverage or inconsistent bounds")
            continue
        gains = compare(train, test, estimates, detail=main)
        if not main:
            continue
        checks = []
        for label, rows in (("train", train), ("test", test)):
            for hour in sorted({p.hour for p in rows}):
                keep = [p.hour != hour for p in rows]
                kept = [p for p in rows if p.hour != hour]
                print("omit", label, hour, end=" ")
                if label == "train":
                    checks.extend(compare(kept, test, estimates))
                else:
                    checks.extend(compare(train, kept, estimates[keep]))
        print("Decision", "pass" if min(gains) >= 10 and min(checks) > 0 else "fail")
        for offset, ppm in ((-.110, 0), (.110, 0), (0, -50), (0, 50)):
            compare(train, test, estimates, offset, ppm)
        minute_check(test, paths, minute, fitted(train), estimates)
        review_checks(train, test, early[:, 0], estimates[:, 0])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: run.py INPUT_ROOT")
    run(Path(sys.argv[1]))
