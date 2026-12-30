"""T-360 timing audit. Reuse the original risk sets, then filter both arms."""
import argparse
import csv
import hashlib
import math
import sys
from collections import Counter
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from statistics import mean
from typing import NamedTuple

root = Path(__file__).resolve().parents[1]
parent = (root / "joint_search.py").read_bytes().replace(b"\r\n", b"\n")
if hashlib.sha256(parent).hexdigest() != "31093d160dceffc5bae28f59cd60e599f3c404157a11a50907856d5ddeea649b":
    raise ValueError("Restore experiments/joint_search.py from 432b8ec44f0c")
sys.path.insert(0, str(root))
import joint_search as grid

# A buzz and B train IDs in T-385's table "The first seven seconds".
EARLY = {(16170, 42371), (17600, 43592), (14716, 49472), (22142, 60071),
         (22145, 60082), (22589, 61682), (22738, 62392), (22799, 62801),
         (22895, 62922), (20636, 64062), (21130, 67522), (21148, 67652)}
PARENT = {"182": (77, 5, -0.00260091), "186": (97, 14, 0.02642604)}


def positions(path, data):
    """After grid.read verifies SHA-256, check clocks and convert to metres."""
    points = {}
    with path.open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            tag = row["ind"].removeprefix("sw17_")
            if tag not in data:
                continue
            day = datetime(2017, 7, 1 if tag.startswith("182") else 5)
            printed = (datetime.fromisoformat(row["GMTtime"]) - day).total_seconds()
            start = grid.ORIGIN[tag] + float(row["sfromtot"])
            assert math.floor(start) == printed
            lat, lon, z = (float(row[f]) if row[f] not in ("NA", "") else math.nan
                           for f in ("Lat_whale", "Lon_whale", "depth_first"))
            phi, lam = map(math.radians, (lat, lon))
            r = 6371000 - z
            key = int(row[""])
            assert key not in points
            points[key] = (r*math.cos(phi)*math.cos(lam), r*math.cos(phi)*math.sin(lam),
                           r*math.sin(phi))
    for tag, marks in data.items():
        good = [m for m in marks if all(map(math.isfinite, points[m.key]))]
        bad = [(x.key, y.key) for x, y in pairwise(good)
               if math.dist(points[x.key], points[y.key]) > 2000 + (y.start-x.start)/100]
        print(tag, "located", len(good), "of", len(marks), "step flags", bad)
    return points


def shortfall(points, a, b, start, horizon, error=1000, anywhere=False):
    """Positive if even the fastest path is too long. Missing stays NaN."""
    distance = math.dist(points[a.key], points[b.key])
    ages = (start-a.start + abs(start-b.start))/1000
    if anywhere:
        ages += (a.end-a.start + b.end-b.start)/1000
    # A can carry a click no faster by swimming and emitting later.
    # Add B's speed to sound speed for the entire remaining transit.
    return distance - 2*error - 10*(ages+4) - 1610*(horizon+2)


def screened(rows, points, horizon=12, error=1000, anywhere=False):
    return [r for r in rows if shortfall(points, r.a, r.b, r.s, horizon, error, anywhere) > 0]


def from_first(r, points, error=1000, at_end=False):
    """Post hoc. Could B have received even the start of A's regular train?"""
    deadline = r.b.end if at_end else r.s+12000
    return shortfall(points, r.a, r.b, r.a.start, (deadline-r.a.start)/1000, error)


def ending(r):
    return r.lag() <= 12000  # caller has required survival through s+7


class Result(NamedTuple):
    matched: int
    hits: int
    endings: int
    baseline: float
    delta: float  # switch minus control in percentage points


def summarize(pairs):
    hits = sum(ending(r) for r, _ in pairs)
    ends = {r.b.key for x, controls in pairs for r in [x, *controls] if ending(r)}
    if not pairs:
        return Result(0, 0, 0, math.nan, math.nan)
    base = mean(sum(map(ending, controls))/len(controls) for _, controls in pairs)
    return Result(len(pairs), hits, len(ends), base, 100*(hits/len(pairs)-base))


def show(label, rows, details=False):
    pairs = list(grid.matches(rows))
    result = summarize(pairs)
    used = Counter(c for _, group in pairs for c in group)
    n = sum(bool(r.cue) for r in rows)
    print(label, "switch/control", n, len(rows)-n, "used/max reuse", len(used),
          max(used.values(), default=0), result)
    if details:
        for r, controls in pairs:
            print("case", label, r.b.tag, r.cue, r.b.key, r.s-r.b.start,
                  int(ending(r)), sum(map(ending, controls)), len(controls))
    return pairs


def buzz_hits(pairs, points, by_id, shift=0, verbose=False):
    """For original hits only, replace the landmark with the actual buzz."""
    margins = []
    for r, _ in pairs:
        if not ending(r):
            continue
        buzz = by_id[r.cue]
        if buzz.tag.endswith("a"):
            buzz = buzz._replace(start=buzz.start+shift, end=buzz.end+shift)
        assert r.s < buzz.start <= r.s+5000 and buzz.end > r.s+7000
        lead = (r.b.end-buzz.start)/1000
        margin = shortfall(points, buzz, r.b, buzz.start, lead)
        margins.append(margin)
        if verbose:
            wide = shortfall(points, buzz, r.b, buzz.start, lead, anywhere=True)
            print("hit", r.b.tag, r.cue, r.b.key, lead, round(margin, 2), round(wide, 2),
                  "shared" if (r.cue, r.b.key) in EARLY else "other")
    return margins


def span(values):
    return min(values), max(values)


def ranges(label, results):
    supported = [x for x in results if x.matched >= 15 and x.endings >= 5]
    print(label, "supported", len(supported), "/", len(results),
          "matched", span([x.matched for x in results]),
          "distinct endings", span([x.endings for x in results]),
          "positive", sum(x.delta > 0 for x in supported),
          "delta", span([x.delta for x in supported]) if supported else None)


def audit(day, data, points, by_id, details):
    raw = list(grid.windows(day, data))
    rows = [r for r in raw if r.lag() > 7000]
    original = show(day+"-parent", rows, details)
    result = summarize(original)
    assert (result.matched, result.hits, round(result.delta/100, 8)) == PARENT[day]

    print(day, "ended by decision", Counter(bool(r.cue) for r in raw if r.lag() <= 7000))
    print(day, "missing geometry", sum(not math.isfinite(shortfall(points, r.a, r.b, r.s, 12))
                                       for r in rows))
    show(day+"-decision", screened(rows, points, 7))
    blocked = screened(rows, points)
    print(day, "minimum shortfall by deadline (m)",
          min(shortfall(points, r.a, r.b, r.s, 12) for r in rows))
    rematched = show(day+"-deadline", blocked, details)
    show(day+"-5km", screened(rows, points, error=5000))
    show(day+"-anywhere", screened(rows, points, anywhere=True))
    for side in "ab":
        show(day+side+"-deadline", [r for r in blocked if r.b.tag.endswith(side)])

    kept = {r for r, _ in rematched}
    print(day, "lost switch hits", [(r.cue, r.b.key) for r, _ in original if r not in kept and ending(r)])
    margins = buzz_hits(original, points, by_id, verbose=True)
    print(day, "excluded at 1 and 5 km", sum(v > 0 for v in margins), sum(v > 8000 for v in margins),
          "first possible error (m)", min((max(0, v/2+1000) for v in margins if math.isfinite(v)), default=None))

    earlier = [r for r in rows if from_first(r, points) > 0]
    show(day+"-earlier", earlier, details)
    show(day+"-earlier-5km", [r for r in rows if from_first(r, points, 5000) > 0])
    early = [(r.cue, r.b.key) for r, _ in original
             if ending(r) and from_first(r, points, at_end=True) > 0]
    print(day, "earlier train too late for ending", early)
    # Both sensitivity checks remove complete blocks before re-matching.
    for name, cohort in (("drop", blocked), ("earlier-drop", earlier)):
        drops = [summarize(list(grid.matches([r for r in cohort if r.block != block])))
                 for block in sorted({r.block for r in rows})]
        ranges(day+"-"+name, drops)
    shifts, compatible, omitted = [], [], []
    for shift in range(-2000, 2001, 100):
        moved = [r for r in grid.windows(day, data, shift) if r.lag() > 7000] if shift else rows
        subset = screened(moved, points)
        omitted.append(len(moved)-len(subset))
        shifts.append(summarize(list(grid.matches(subset))))
        margins = buzz_hits(list(grid.matches(moved)), points, by_id, shift)
        compatible.append(sum(not (v > 0) for v in margins))
    ranges(day+"-shift", shifts)
    print(day, "windows not excluded on shifted clocks", span(omitted),
          "original hits allowing arrival or unresolved", span(compatible))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--rows", action="store_true", help="print matched cases including misses")
    args = parser.parse_args()
    marks = grid.read(args.file)
    xyz = positions(args.file, marks)
    index = {m.key: m for seq in marks.values() for m in seq}
    for night in grid.SPAN:
        audit(night, marks, xyz, index, args.rows)
