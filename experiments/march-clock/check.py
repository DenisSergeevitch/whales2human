"""Do other launches on 26 March pick a recorder clock without using file 18?"""

from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
import hashlib
from itertools import combinations
import math
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXP / "photo-offsets"), str(EXP / "five-dives")]
import run as photo
import match

DAY = date(2015, 3, 26)
TAG, ID = "sw15_085a", "5151"
TARGET, DIVE = 18, 28923
NAME = "D15_20150326_195219"
RANGES = ((20, 80), (0, 120))
LAGS = (155, 156, 157)


def first_files(path):
    for _, r in match.rows(path):
        if r.get("A") == "2015" and r.get("B", "").startswith("1"):
            yield r["D"].strip(), r


def starts(path):
    names = {name for name, _ in first_files(path)}
    ordered = sorted((match.start(name), name) for name in names)
    files = {}
    for i, (stamp, _) in enumerate(ordered, 1):
        if stamp.date() == DAY:
            t = stamp - timedelta(hours=3)
            files[i] = t.hour * 3600 + t.minute * 60 + t.second
    if len(names) != 46 or list(files) != [17, 18, 19, 20] or ordered[TARGET - 1][1] != NAME:
        raise ValueError("check boat file inventory")
    return files, ordered


def identified_fluke(r):
    return r["part"] in photo.FLUKES and r["whale"].isdigit() and int(r["whale"]) > 0


def other_dates(ordered, records, *, thin):
    """Post hoc check on the unadjusted photo clock. No votes for 26 March."""
    by_whale = defaultdict(list)
    for r in records:
        if identified_fluke(r):
            by_whale[r["day"], r["whale"]].append(r["s"])
    shots = defaultdict(set)
    for (day, _), seconds in by_whale.items():
        groups = photo.episodes(seconds) if thin else [seconds]
        for group in groups:
            shots[day].update(group)
    counts = {"before": [], "after": []}
    for i, (stamp, _) in enumerate(ordered, 1):
        t = stamp - timedelta(hours=3)
        if t.date() == DAY:
            continue
        start = t.hour * 3600 + t.minute * 60 + t.second
        gaps = [start - s for s in shots[t.date().isoformat()] if abs(start - s) <= 900]
        if gaps:
            counts["before" if t.date() < DAY else "after"].append(
                (i, t.date(), any(20 <= g <= 80 for g in gaps), any(-150 <= g <= -60 for g in gaps)))
    return counts


def report_other_dates(ordered, records):
    for thin in (True, False):
        counts = other_dates(ordered, records, thin=thin)
        for side, rows in counts.items():
            print("post hoc", "thinned" if thin else "all frames", side, "files, days",
                  len(rows), len({r[1] for r in rows}))
            for j, label in [(2, "20-80 s after"), (3, "60-150 s before")]:
                print(label, "file numbers, days", [r[0] for r in rows if r[j]],
                      len({r[1] for r in rows if r[j]}))
        if thin:
            total = Counter(day for rows in counts.values() for _, day, _, _ in rows)
            hits = Counter(day for rows in counts.values() for _, day, hit, _ in rows if hit)
            for day in sorted(total):
                print("omit", day, "20-80 s hits, files", hits.total() - hits[day], total.total() - total[day])


def split_photos(rows, target):
    other, held = defaultdict(list), defaultdict(list)
    for r in rows:
        w = r["whale"]
        if r["day"] == DAY.isoformat() and identified_fluke(r):
            group = held if abs(r["s"] - target) <= 600 else other
            group[w].append(r["s"])
    return [{w: photo.episodes(v) for w, v in group.items()} for group in (other, held)]


def pair_starts(table, pressure):
    if len(pressure) != 7 or len(table) != 7 or DIVE not in table:
        raise ValueError("check opening inventory")
    near = abs(np.subtract.outer(table, pressure)) <= 5
    if not np.array_equal(near, np.eye(7, dtype=bool)):
        raise ValueError("ambiguous pressure counterpart")
    i = table.index(DIVE)
    return [(v[:i] + v[i + 1:], v[i]) for v in (table, pressure)]


def openings(root):
    if not __debug__:
        raise RuntimeError("input checks require assertions")
    wear = photo.LABELS / "deployments.csv"
    if hashlib.sha256(wear.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != photo.WEAR:
        raise ValueError("check wear table")
    with wear.open() as f:
        bounds = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    if bounds[TAG] != (0, 34153):
        raise ValueError("check deployment bounds")
    pins = {n: h for h, n in map(str.split, (photo.LABELS / "inputs.sha256").read_text().splitlines())}
    pressure = photo.read_depth(root / "S06", "085a", pins, bounds)
    with match.checked(EXP / "labels-use/dives.csv").open() as f:
        deep = [r for r in csv.DictReader(f) if r["tag"] == TAG and int(r["max_depth_m"]) >= 100]
    table = [int(r["start_s"]) for r in deep]
    if not any(int(r["start_s"]) == DIVE and int(r["end_s"]) >= DIVE + 600 for r in deep):
        raise ValueError("check acoustic window")
    print("table", table, "pressure", pressure)
    print("original exact start", "present" if DIVE in pressure else "absent - stop")
    return pair_starts(table, pressure)


def consistent(t, dives, origins):
    return any(lo - 5 <= t - d <= hi + 5 for d in dives for lo, hi in origins)


def readings(episodes, lag, dives, origins, constrain=True):
    # A shot on the slower camera must be advanced to the common time.
    for whale, groups in episodes.items():
        for j, group in enumerate(groups, 1):
            for p in group:
                for shift in sorted({0, lag}):
                    if constrain and whale == ID and not consistent(p + shift, dives, origins):
                        continue
                    yield (whale, j), p + shift


def matches(files, lifts, lag, window):
    lo, hi = window
    return {i: {b: {(ep, f + b - t) for ep, t in lifts if lo <= f + b - t <= hi}
                for b in (0, lag)} for i, f in files.items()}


def choose(rows, lag):
    # Two exclusive files must have distinct possible lifts, one on the worn tag.
    votes = {0: [], lag: []}
    for evidence in rows.values():
        only = [b for b, hits in evidence.items() if hits]
        if len(only) == 1:
            b = only[0]
            votes[b].append({ep for ep, _ in evidence[b]})
    for b, support in votes.items():
        if votes[lag - b]:
            continue
        for left, right in combinations(support, 2):
            if any(x != y and ID in (x[0], y[0]) for x in left for y in right):
                return "ahead" if b == 0 else "behind"
    return None


def launch_test(files, episodes, lag, dives, origins, constrain):
    lifts = list(readings(episodes, lag, dives, origins, constrain))
    choices = []
    for window in RANGES:
        rows = matches(files, lifts, lag, window)
        pick = choose(rows, lag)
        choices.append(pick)
        label = "wearer constrained" if constrain else "free"
        print(label, "lag", lag, "range", window, "choice", pick, "omit each",
              [choose({k: v for k, v in rows.items() if k != i}, lag) for i in files])
        used = defaultdict(set)
        for i, row in rows.items():
            for b, hits in row.items():
                print(" file", i, "add", b, "episode, delay", sorted(hits))
                for ep, _ in hits:
                    used[ep].add(i)
        print("reused", sorted(ep for ep, ids in used.items() if len(ids) > 1))
    return choices


def calibrate(files, episodes, samples):
    clocks, votes = [], []
    for label, (dives, withheld) in zip(("table", "pressure"), samples, strict=True):
        print("source", label, "controls", list(files), "wearer episodes", len(episodes[ID]))
        for lag in (0, *LAGS):
            base, *deleted = photo.clock_sets(episodes[ID], dives, lag)
            score, origins = base
            print("lag", lag, "matches, origins", base)
            for dive, fit in zip(dives, deleted, strict=True):
                print(" omit", dive, "unchanged" if fit == base else fit)
            if lag == 0:
                continue
            clocks.append((label, lag, origins, withheld))
            adequate = score >= 2 and origins[-1][1] - origins[0][0] <= 10
            picks = launch_test(files, episodes, lag, dives, origins, True)
            launch_test(files, episodes, lag, dives, origins, False)
            votes.extend(picks if adequate else [None])
    choice = votes[0] if votes and len(set(votes)) == 1 else None
    return clocks, choice


def acoustic(root, book):
    arrival = []
    for name, r in first_files(book):
        if name == NAME:
            t = float(r.get("E", "nan"))
            if math.isfinite(t) and t >= 0:
                arrival.append(t)
    boat = match.train(arrival, boat=True)
    times = []
    with match.checked(root / "S429C/clall.txt").open() as f:
        next(f)
        for line in f:
            if TAG in line:
                _, t, tag, _ = line.split()
                if tag.strip('"') == TAG and DIVE <= float(t) < DIVE + 600:
                    times.append(float(t))
    tag = match.train(times)
    fits = match.fit(boat[0] - boat[0][0], match.ticks(tag[0] - 1000 * DIVE))
    for mode in ("main", "tight", "fixed"):
        run = match.runs(boat, tag, DIVE, fits[mode], 3 if mode == "tight" else 6)
        print(mode, "boat n", len(boat[0]), "hits, step, shift ticks", fits[mode], "runs", run)
        if mode == "main" and (len(boat[0]) != 191 or fits[mode] != (191, -3, 46178) or run[1] != 87):
            raise ValueError("file 18 timing did not reproduce")
    return {m: DIVE + v[2] / 200 - float(boat[1][0]) for m, v in fits.items()}


def ranges(origins, offset):
    return [(round(a + offset, 3), round(b + offset, 3)) for a, b in origins]


def reveal(clocks, choice, held, start, shifts):
    original = 8 * 3600 + 52 * 60 + 29
    print("original errors", {m: round(original + dt - start, 3) for m, dt in shifts.items()})
    passed = choice is not None
    for label, lag, origins, withheld in clocks:
        photos = {(t, shift) for group in held.get(ID, []) for t in group for shift in (0, lag)
                  if consistent(t + shift, [withheld], origins)}
        print(label, lag, "held photo additions", sorted({shift for _, shift in photos}))
        for b in (0, lag):
            delta = start + b
            delays = ranges([(-hi, -lo) for lo, hi in origins], delta - withheld)
            print(" add", b, "launch minus dive", delays,
                  "minus compatible photo", sorted(delta - t - shift for t, shift in photos),
                  "errors", {m: ranges(origins, dt - delta) for m, dt in shifts.items()})
            if choice == ("ahead" if b == 0 else "behind"):
                # Compare unrounded endpoints. The acoustic start never follows the depth rounding.
                passed &= bool(photos) and all(abs(o + shifts["main"] - delta) <= 120
                                              for span in origins for o in span)
    if choice is None:
        return "recorder unresolved"
    return "conditional link" if passed else "held-out check failed"


def main(root):
    book = root / "S120/IPI_dataset.xlsx"
    files, ordered = starts(book)
    target = files.pop(TARGET)
    records = photo.photographs.rows(root / "S1645B/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx")
    other, held = split_photos(records, target)
    print("episode counts outside, held", *(sum(map(len, group.values())) for group in (other, held)))
    samples = openings(root)
    print("Separate diagnostic using both sets of dive starts")
    clocks, choice = calibrate(files, other, samples)
    print("recorder convention before reveal", choice or "unresolved")
    print("Diagnostic:", reveal(clocks, choice, held, target, acoustic(root, book)))
    report_other_dates(ordered, records)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
