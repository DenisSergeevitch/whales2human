"""Compare the 2015 boat files with every eligible opening before checking clocks."""

from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
from itertools import combinations
import math
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "five-dives"))
import match

# T-2858 camera fits. No absolute clock for 078c.
CAMERA = {
    "078a": ("08:47:25", "5151"), "078b": ("09:07:45", "5133"),
    "085a": ("08:52:29", "5151"), "090a": ("08:54:11", "5560"),
    "090b": ("09:18:20", "5151"), "090c": ("10:14:00", "6058"),
    "097a": ("11:56:38", "5759"), "100a": ("08:08:36", "5981"),
    "100b": ("08:54:27", "5979"),
}
DAY = {tag: date(2015, 1, 1) + timedelta(days=int(tag[:3]) - 1)
       for tag in [*CAMERA, "078c"]}
ORIGIN = {tag: datetime.fromisoformat(f"{DAY[tag]}T{clock}") for tag, (clock, _) in CAMERA.items()}
MARCH31 = DAY["090a"]


def same_day(value, day):
    try:
        return date(1899, 12, 30) + timedelta(days=int(float(value))) == day
    except (ValueError, OverflowError, TypeError):
        return False


def repeated(trains):
    owners = defaultdict(set)
    for i, train in trains.items():
        if match.eligible(train):
            gaps = np.diff(train[0]).tolist()
            for j in range(len(gaps) - 18):
                owners[tuple(gaps[j:j + 19])].add(i)
    return {pair for files in owners.values() for pair in combinations(sorted(files), 2)}


def camera_start(stamp):
    return stamp - timedelta(hours=3)


def boats(root, year=2015):
    days, arrivals = defaultdict(set), defaultdict(list)
    for _, row in match.rows(root / "S120/IPI_dataset.xlsx"):
        if row.get("A") == str(year) and row.get("B", "").startswith("1"):
            name = row["D"].strip()
            days[name].add(row.get("C"))
            t = float(row.get("E", "nan"))
            if math.isfinite(t) and t >= 0:
                arrivals[name].append(t)

    starts, trains, flags = {}, {}, defaultdict(set)
    for i, (dt, name) in enumerate(sorted((match.start(f), f) for f in days), 1):
        start = camera_start(dt) if year == 2015 else dt
        starts[i] = start
        train = trains[i] = match.train(arrivals[name], boat=True)
        if not all(same_day(v, dt.date()) for v in days[name]):
            flags[i].add("date")
        if start.date() != dt.date() or (len(train[1]) and
                (start + timedelta(seconds=train[1][0] + 180)).date() != dt.date()):
            flags[i].add("midnight")
    pairs = repeated(trains)
    for i, j in pairs:
        flags[i].add("shared")
        flags[j].add("shared")
    print("file pairs sharing 19 gaps", sorted(pairs))
    counts = Counter(dt.date() for dt in starts.values())
    overlap = [counts[d] for d in sorted(set(DAY.values()).intersection(counts))]
    expected = {2015: (46, 17, [2, 4, 8, 2, 6]), 2016: (59, 12, [])}
    if (len(starts), len(counts), overlap) != expected[year]:
        raise ValueError("different first-click inventory")
    return starts, trains, flags


def window(times, left, end):
    return match.train(times[(times >= left) & (times < min(left + 600, end))])


def windows(root, delays):
    times = defaultdict(list)
    with match.checked(root / "S429C/clall.txt").open() as f:
        next(f)
        for line in f:
            if "sw15_" in line:
                _, t, name, _ = line.split()
                tag = name.strip('"').removeprefix("sw15_")
                if tag in DAY:
                    times[tag].append(float(t))
    if set(times) != set(DAY):
        raise ValueError("missing click list")
    times = {tag: np.asarray(values) for tag, values in times.items()}
    with match.checked(match.EXPERIMENTS / "behaviour-labels/deployments.csv").open() as f:
        wear = {r["tag"][5:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                for r in csv.DictReader(f) if r["tag"].startswith("sw15_")}
    groups = {delay: {} for delay in delays}
    ends = {}
    with match.checked(match.EXPERIMENTS / "labels-use/dives.csv").open() as f:
        for r in csv.DictReader(f):
            tag = r["tag"].removeprefix("sw15_")
            if tag not in DAY or int(r["max_depth_m"]) < 200:
                continue
            start = int(r["start_s"])
            on, off = wear[tag]
            end = min(off, int(r["end_s"]))
            t = times[tag]
            if tag == "078c":
                t = t[t <= 16346.25]
            for delay, group in groups.items():
                left = start + delay
                train = window(t, left, end)
                if on <= start < off and match.eligible(train):
                    # The clock and matcher both use the left edge, including the delay.
                    group[tag, left] = train
                    ends[tag, left] = min(left + 600, end)
                elif delay == 0:
                    print("excluded opening", tag, start, "kept", len(train[0]))
    return groups, ends, wear


def openings(root):
    groups, ends, wear = windows(root, [0])
    dives = groups[0]
    print("eligible openings", len(dives), sorted(Counter(t for t, _ in dives).items()))
    return dives, ends, wear


def coverage(first, ends, wear):
    seconds = {tag: (first - origin).total_seconds() for tag, origin in ORIGIN.items()
               if origin.date() == first.date()}
    worn = [tag for tag, t in seconds.items() if wear[tag][0] <= t < wear[tag][1]]
    possible = [(tag, a) for (tag, a), b in ends.items()
                if tag in seconds and a - 120 <= seconds[tag] <= b + 120]
    return worn, possible


class Result(NamedTuple):
    winner: tuple
    hits: int
    next_dive: int
    reversed: int
    other_tag: int
    timing: bool
    same_date: bool
    error: float

    def linked(self, shift=0):
        return self.timing and self.same_date and abs(self.error + shift) <= 120


def decide(first, size, forward, backward):
    winner = max(forward, key=lambda key: forward[key][0])
    tag, start = winner
    hits, _, offset = forward[winner]
    rival = max(f[0] for key, f in forward.items() if key != winner)
    reverse = max(f[0] for f in backward.values())
    other = max((f[0] for key, f in forward.items() if key[0] != tag), default=0)
    timing = 5 * hits >= 3 * size and 5 * (hits - max(rival, reverse)) >= size
    error = math.nan
    if tag in ORIGIN:
        predicted = ORIGIN[tag] + timedelta(seconds=start, milliseconds=5 * offset)
        error = (predicted - first).total_seconds()
    return Result(winner, hits, rival, reverse, other, timing, DAY[tag] == first.date(), error)


def fit_windows(boat, dives):
    b = boat[0] - boat[0][0]
    rev = b[-1] - b[::-1]
    fits, backwards = {}, {}
    for key, train in dives.items():
        t = match.ticks(train[0] - key[1] * 1000)
        fits[key] = match.fit(b, t)
        backwards[key] = match.fit(rev, t)
    return fits, backwards


def search(first, boat, dives, fitted=None, modes=("main", "tight", "fixed", "090")):
    fits, backwards = fit_windows(boat, dives) if fitted is None else fitted
    for mode in modes:
        keys = [k for k in dives if mode != "090" or DAY[k[0]] == MARCH31]
        grid = "main" if mode == "090" else mode
        forward = {k: fits[k][grid] for k in keys}
        backward = {k: backwards[k][grid] for k in keys}
        result = decide(first, len(boat[0]), forward, backward)
        key = result.winner
        best = forward[key]
        run = match.runs(boat, dives[key], key[1], best, 3 if grid == "tight" else 6)
        yield mode, result, best, run


def verdict(linked_days, wrong, reachable_days):
    if wrong:
        return "wrong-day pass"
    if len(linked_days) >= 2:
        return "transfer on this panel"
    return "coverage inconclusive" if len(reachable_days) < 2 else "target missed"


def main(root):
    starts, trains, flags = boats(root)
    dives, ends, wear = openings(root)
    photos = list(match.photographs(root))
    reachable = set()
    results = defaultdict(dict)
    for i, start in starts.items():
        boat = trains[i]
        day = start.date()
        if not len(boat[0]):
            print("empty", i, day)
            continue
        first = start + timedelta(seconds=boat[1][0])
        worn, possible = coverage(first, ends, wear)
        photo = match.photo_name(photos, start, boat[1][0])
        size = len(boat[0])
        print("file", i, day, size, "span", boat[0][-1] - boat[0][0], "flags", sorted(flags[i]),
              "worn", worn, "possible", possible, "photo", photo)
        if not match.eligible(boat):
            print("excluded file", i)
            continue
        if possible and not flags[i]:
            reachable.add(day)
        for mode, r, fit, run in search(first, boat, dives):
            if not flags[i]:
                results[mode][i] = r
            print(mode, i, size, *r.winner, r.hits, r.next_dive, r.reversed, r.other_tag,
                  *fit[1:], int(r.timing), int(r.same_date), f"{r.error:.3f}",
                  *(int(r.linked(s)) for s in (-150, 0, 150)), *run)
            if mode == "main" and r.linked():
                print("photo check", i, "likely wearer", CAMERA[r.winner[0]][1], "photo", photo)

    dates = sorted({s.date() for s in starts.values()})
    for day in dates:
        ids = [i for i, s in starts.items() if s.date() == day]
        sample = [results["main"][i] for i in ids if i in results["main"]]
        print("date", day, "files eligible timing full", len(ids), len(sample),
              sum(r.timing for r in sample), sum(r.linked() for r in sample))
    for mode, rows in results.items():
        linked = {i: r.winner for i, r in rows.items() if r.linked()}
        days = {starts[i].date() for i in linked}
        wrong = [i for i, r in rows.items() if r.timing and not r.same_date]
        print(mode, "eligible, timing, wrong day, full, dives, dates", len(rows),
              sum(r.timing for r in rows.values()), wrong, len(linked), len(set(linked.values())), len(days))
        print(mode, "links", linked, "minus/plus 150 s",
              *([i for i, r in rows.items() if r.linked(s)] for s in (-150, 150)))
        if mode == "main":
            print("days with opening coverage", sorted(day.isoformat() for day in reachable))
            print("linked dates omitting each boat day", [len(days - {d}) for d in dates])
            print("Decision:", verdict(days, wrong, reachable))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
