"""Score the frozen reciprocal selection audit from the pinned public table."""

import csv
import gzip
import hashlib
import io
import math
import subprocess
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from statistics import mean

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
TABLE = "experiments/two-landers/table.csv.gz"
SHA256 = "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee"
TILT = "20191105"


@dataclass(frozen=True)
class Window:
    date: str
    track: int
    range384: float
    range705: float
    depth705: float


def load():
    data = subprocess.check_output(["git", "show", f"{BASE}:{TABLE}"])
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Public input digest differs from the plan")
    windows, seen, pairs = [], set(), {}
    for row in csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8"))):
        track = int(row["whale"])
        pair = row["recording_384"], row["recording_705"]
        date = pair[0].split(".")[1][:8]
        stamp, a, b, depth = (
            float(row[key]) for key in ("time", "distance_384", "distance_705", "depth_705")
        )
        key = track, stamp
        if (
            key in seen or pairs.setdefault(track, pair) != pair
            or len(date) != 8 or not date.isdigit() or not "20191028" <= date <= "20191111"
            or not all(map(math.isfinite, (stamp, a, b, depth))) or min(a, b) <= 0
            or not 0 <= depth <= 867 or int(row["clicks"]) < 5
        ):
            raise ValueError(f"Unexpected input at track {track} on {date}")
        windows.append(Window(date, track, a, b, depth))
        seen.add(key)
    if (len(windows), len(pairs), len(set(pairs.values())), len({w.date for w in windows})) != (
        824, 235, 98, 12
    ):
        raise ValueError("Input inventory differs from the plan")
    return windows


def range_at_900(window):
    r, z = window.range705, window.depth705
    tangent = (868 - z) / r
    delay_metres = math.hypot(r, 868 + z) - math.hypot(r, 868 - z)
    low, high = 0.0, 899.0
    for _ in range(40):
        depth = (low + high) / 2
        radius = (900 - depth) / tangent
        excess = math.hypot(radius, 900 + depth) - math.hypot(radius, 900 - depth)
        if excess > delay_metres:
            high = depth
        else:
            low = depth
    return (900 - (low + high) / 2) / tangent


def summarize(rows, tolerance):
    counts, tracks = Counter(), {}
    for window, b in rows:
        gap = window.range384 - b
        vote = int(gap > tolerance) - int(gap < -tolerance)
        counts[vote] += 1
        tracks.setdefault((window.date, window.track), []).append(vote)
    dates = {}
    for (date, _), votes in tracks.items():
        dates.setdefault(date, []).append(Fraction(sum(votes), len(votes)))
    return counts, len(tracks), {date: mean(votes) for date, votes in dates.items()}


def selectors(windows, tolerance, high_water=False, comparisons=False):
    data = [(w, range_at_900(w) if high_water else w.range705) for w in windows]
    filters = {
        "384 far": lambda a, b: a >= 5000,
        "705 far": lambda a, b: b >= 5000,
    }
    if comparisons:
        filters.update({
            "both far": lambda a, b: min(a, b) >= 5000,
            "384 mid": lambda a, b: 2400 <= a < 3200,
        })
    scores = {}
    for label, accepts in filters.items():
        rows = [(w, b) for w, b in data if accepts(w.range384, b)]
        counts, tracks, dates = summarize(rows, tolerance)
        scores[label] = dates
        print(
            f"{label}: {len(rows)} windows, {tracks} tracks, {len(dates)} dates; "
            f"+/-/0 {counts[1]}/{counts[-1]}/{counts[0]}"
        )
    a, b = scores["384 far"], scores["705 far"]
    days = sorted(a.keys() & b.keys())
    if not days:
        print("No common dates")
        return
    signs = sum(a[date] > 0 > b[date] for date in days)
    left, right = mean(a[date] for date in days), mean(b[date] for date in days)
    print(f"Common dates: {len(days)}; scores {float(left):+.4f} / {float(right):+.4f}; both signs {signs}/{len(days)}")
    if comparisons:
        for date in sorted(a.keys() | b.keys()):
            first = f"{float(a[date]):+.4f}" if date in a else "absent"
            second = f"{float(b[date]):+.4f}" if date in b else "absent"
            print(f"{date}: {first} / {second}")
    omissions = [
        (mean(a[date] for date in days if date != omit), mean(b[date] for date in days if date != omit))
        for omit in days if len(days) > 1
    ]
    stable = bool(omissions) and all(x > 0 > y for x, y in omissions)
    if omissions:
        x, y = zip(*omissions)
        print(f"Omit one date: {float(min(x)):+.4f} to {float(max(x)):+.4f} / {float(min(y)):+.4f} to {float(max(y)):+.4f}")
    decision = "insufficient dates"
    if len(days) >= 6:
        decision = (
            "direction reverses" if left > 0 > right and signs * 3 >= len(days) * 2 and stable
            else "reversal criterion missed"
        )
    print(f"Decision: {decision}")


def main():
    windows = load()
    print("Primary, 350 m:")
    selectors(windows, 350, comparisons=True)
    for tolerance in (300, 400):
        print(f"Tolerance {tolerance} m:")
        selectors(windows, tolerance)
    print("Before 5 November, 350 m:")
    selectors([w for w in windows if w.date < TILT], 350)
    print("AMAR705 at 900 m, 350 m:")
    selectors(windows, 350, high_water=True)


if __name__ == "__main__":
    main()
