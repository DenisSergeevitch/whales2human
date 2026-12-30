"""Forecast absolute lag from earlier depth readings on sw19_241a/b."""

import hashlib
import sys
from bisect import bisect_left
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from itertools import pairwise, product
from math import hypot, isfinite, sqrt
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import numpy as np
import rdata

S = 10**13  # exact S429C ticks per second
MINUTE = 60*S
HOUR = 60*MINUTE
OFFSET = 4230*S
ORIGIN_DS = 307654  # A tag-on plus 1.4 s, in tenths since UTC midnight
TAGS = ("sw19_241a", "sw19_241b")
METHODS = ("fixed", "recent", "old")


class Case(NamedTuple):
    hour: int
    x: float    # first B time, seconds
    lag: float  # A minus adjusted B, seconds
    recent: float
    old: float


def read(root):
    pins = Path(__file__).resolve().parents[1] / "pressure-time.sha256"
    for line in pins.read_text().splitlines():
        sha, name = line.split()
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(f"Check {name}")

    marks = {f'"{tag}"'.encode(): [] for tag in TAGS}
    with (root / "S429C/clall.txt").open("rb") as f:
        for line in f:
            if b'"sw19_241' in line:
                _, stamp, tag, _ = line.split()
                t = Decimal(stamp.decode())*S
                if t != int(t):
                    raise ValueError("Unexpected click precision")
                marks[tag].append(int(t))
    if list(map(len, marks.values())) != [168025, 91942]:
        raise ValueError("Check tag counts")

    m = rdata.read_rda(root / "S160W/Supplementary_data.Rdata")["mtab"]
    if m.datetime.dtype.kind != "f":
        raise ValueError("Expected numeric UTC seconds")
    midnight = datetime(2019, 8, 29, tzinfo=timezone.utc).timestamp()
    pressure = []
    for tag, n in zip(TAGS, (1406, 1254)):
        tag_rows = m.loc[m.ind == tag, ["datetime", "depth_first"]]
        rows = sorted(((round((t-midnight)*10)-ORIGIN_DS)*(S//10), float(z))
                      for t, z in tag_rows.itertuples(index=False, name=None))
        if len(rows) != n or not all(isfinite(z) for _, z in rows):
            raise ValueError("Check pressure coverage")
        if any(b-a != MINUTE for (a, _), (b, _) in pairwise(rows)):
            raise ValueError("Expected a minute grid")
        pressure.append(rows)
    phase = (pressure[1][0][0] - pressure[0][0][0]) % MINUTE
    if phase != 25*S:
        raise ValueError("Unexpected pressure grid offset")
    return [np.sort(np.array(v, dtype=np.int64)) for v in marks.values()], pressure


def groups(t, lo, hi, step):
    if len(t) < 13:
        return 0, np.empty(0, dtype=int), np.empty((0, 12), dtype=np.int64)
    starts = np.flatnonzero((t[:-12] >= lo) & (t[12:] < hi))
    starts = starts[starts % step == 0]
    gaps = np.lib.stride_tricks.sliding_window_view(np.diff(t), 12)[starts]
    ok = (gaps.min(axis=1) >= 3*S//10) & (gaps.max(axis=1) <= 2*S)
    return len(starts), starts[ok], gaps[ok]


def match(query, target, tol, reverse=False):
    _, ai, a = query
    _, bi, b = target
    order = b[:, 0].argsort()
    first = b[order, 0]
    links = []
    for i, g in zip(ai, a):
        if reverse:
            g = g[::-1]
        ids = order[first.searchsorted(g[0]-tol):first.searchsorted(g[0]+tol, "right")]
        good = ids[np.all(np.abs(b[ids]-g) <= tol, axis=1)]
        links.extend((int(i), int(j)) for j in bi[good])
    left = Counter(i for i, _ in links)
    right = Counter(j for _, j in links)
    unique = sorted((j, i) for i, j in links if left[i] == right[j] == 1)
    bad = set()
    for (j, _), (k, _) in pairwise(unique):
        if k-j < 13:
            bad.update((j, k))
    return [(i, j) for j, i in unique if j not in bad], len(left), len(unique)


def gap_at(pressure, cutoff):
    # The two grids have different phases. Interpolate only in the past.
    ends = [bisect_left(rows, (cutoff,)) for rows in pressure]
    if not all(ends):
        return None
    t = min(rows[i-1][0] for rows, i in zip(pressure, ends))
    if cutoff-t > MINUTE:
        return None
    z = []
    for rows, i in zip(pressure, ends):
        b, second = rows[i-1]
        if b == t:
            z.append(second)
        else:
            if i < 2:
                return None
            a, first = rows[i-2]
            if b-a != MINUTE or not a <= t < b:
                return None
            z.append(first + (second-first)*((t-a)/(b-a)))
    return abs(z[0]-z[1])


def checked_gap(pressure, cutoff):
    value = gap_at(pressure, cutoff)
    past = [rows[:bisect_left(rows, (cutoff,))] for rows in pressure]
    if gap_at(past, cutoff) != value:
        raise ValueError("Future rows changed the depth gap")
    for rows in past:
        rows.append((cutoff, -1.0))
    if gap_at(past, cutoff) != value:
        raise ValueError("Reading at cutoff changed the depth gap")
    return value


def sample(marks, pressure, lo, hi, origin, tol, train):
    a, b = marks
    left = groups(a, lo, hi, 13)
    right = groups(b, lo-OFFSET, hi-OFFSET, 1)
    links, any_hit, unique = match(left, right, tol)
    reverse = len(match(left, right, tol, True)[0])
    if train:
        qa = groups(a[a < hi], lo, hi, 13)
        qb = groups(b[b < hi-OFFSET], lo-OFFSET, hi-OFFSET, 1)
        if match(qa, qb, tol)[0] != links:
            raise ValueError("Later clicks changed early links")
    print("whole/eligible A B", left[0], len(left[1]), right[0], len(right[1]),
          "any/unique/kept/reverse", any_hit, unique, len(links), reverse)
    cases = []
    excluded = Counter()
    for i, j in links:
        x = int(b[j])
        cutoff = x + OFFSET - 10*S
        if cutoff >= a[i]:
            excluded["late cutoff"] += 1
            continue
        recent = checked_gap(pressure, cutoff)
        old = checked_gap(pressure, cutoff-10*MINUTE)
        if recent is None or old is None:
            excluded["missing pressure"] += 1
            continue
        hour = 1 + (x+OFFSET-origin)//HOUR
        cases.append(Case(hour, x/S, (int(a[i])-x-OFFSET)/S, recent, old))
    print("excluded", dict(excluded), "kept by hour", dict(Counter(p.hour for p in cases)))
    return cases, reverse


def hours(rows):
    return sorted({p.hour for p in rows})


def by_hour(rows, values, reduce):
    return [reduce(v for p, v in zip(rows, values) if p.hour == h) for h in hours(rows)]


def fit(train, ranges):
    result = []
    clipped = []
    for gaps in ([0]*len(train), [p.recent for p in train], [p.old for p in train]):
        squared = [r*r-g*g for r, g in zip(ranges, gaps)]
        lengths = [sqrt(max(0, v)) for v in squared]
        result.append(median(by_hour(train, lengths, median)))
        clipped.append(sum(v < 0 for v in squared))
    return result, clipped


def fmt(values):
    return " ".join(f"{v:.3f}" for v in values)


def breakdown(test, targets, lengths, speed):
    # Post-score accounting only. Keep both training fits fixed (breakdown.md).
    for name, length in zip(METHODS[1:], lengths):
        scores = []
        for field in ("recent", "old"):
            errors = [1000*abs(hypot(length, getattr(p, field))/speed-y)
                      for p, y in zip(test, targets)]
            scores.append(mean(by_hour(test, errors, mean)))
        print("breakdown", name, "length, recent/old MAE ms", fmt(scores),
              "gain", fmt([scores[1]-scores[0]]))


def compare(train, test, shift=0, ppm=0, speed=1500, detail=False, explain=False):
    def target(p):
        return abs(p.lag - shift - ppm*1e-6*p.x)

    (r, h, stale), clips = fit(train, [speed*target(p) for p in train])
    errors = [[], [], []]
    for p in test:
        predictions = r, hypot(h, p.recent), hypot(stale, p.old)
        for column, distance in zip(errors, predictions):
            column.append(1000*abs(distance/speed-target(p)))
    hourly = [by_hour(test, column, mean) for column in errors]
    fixed, recent, old = map(mean, hourly)
    gains = fixed-recent, old-recent
    if detail:
        print("lengths m", fmt((r, h, stale)), "clipped", *clips)
        for hour, scores in zip(hours(test), zip(*hourly)):
            print("hour", hour, "MAE ms", fmt(scores))
        for name, column in zip(METHODS, errors):
            worst = max(column)
            print(name, "median/max ms", fmt((median(column), worst)),
                  "rank", column.index(worst)+1, "within 100", sum(e <= 100 for e in column))
        for i in (0, 2):
            vs = list(zip(errors[1], errors[i]))
            print("recent vs", METHODS[i], "W/L/T", sum(a < b for a, b in vs),
                  sum(a > b for a, b in vs), sum(a == b for a, b in vs))
    print("d/ppm/c", shift, ppm, speed, "hour means", fmt((fixed, recent, old)),
          "gains", fmt(gains))
    if explain:
        breakdown(test, [target(p) for p in test], (h, stale), speed)
    return gains


def supported(rows, reverse, min_hours):
    return len(rows) >= 10*max(reverse, 1) and len(hours(rows)) >= min_hours


def run(marks, pressure, gap_ms):
    a, b = marks
    q = max(int(a[0]), int(b[0])+OFFSET) + MINUTE + 3*HOUR
    split = q + 5*HOUR
    end = min(int(a[-1]), int(b[-1])+OFFSET) - MINUTE
    tol = gap_ms*(S//1000)
    print("gap tolerance ms", gap_ms, "methods", *METHODS)
    train, rev1 = sample(marks, pressure, q+MINUTE, split, q, tol, True)
    test, rev2 = sample(marks, pressure, split+MINUTE, end, q, tol, False)
    if not supported(train, rev1, 3) or not supported(test, rev2, 4):
        print("Inconclusive: coverage or reversed links")
        return
    main = compare(train, test, detail=True, explain=gap_ms == 5)
    checks = []
    for label, rows in (("train", train), ("test", test)):
        for h in hours(rows):
            kept = [p for p in rows if p.hour != h]
            print("omit", label, h, end=" ")
            checks.extend(compare(kept, test) if label == "train" else compare(train, kept))
    print("Decision", "pass" if min(main) >= 10 and min(checks) > 0 else "fail")
    if gap_ms == 5:
        for d, ppm in product((-0.110, 0, 0.110), (-50, 0, 50)):
            if d or ppm:
                compare(train, test, d, ppm)
        for speed in (1450, 1550):
            compare(train, test, speed=speed)


if __name__ == "__main__":
    marks, pressure = read(Path(sys.argv[1]))
    for tolerance in (5, 2):
        run(marks, pressure, tolerance)
