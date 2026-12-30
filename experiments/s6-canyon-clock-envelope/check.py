"""Exact clock bounds over the published search rectangle and match table."""

import csv
import hashlib
import subprocess
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from itertools import combinations

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
BLOB = "37f2703e611c63768a614fc2f254307f9cb1947c"
DAY, ORIGIN = 86_400, 1_527_000_000
TARGET = int(datetime(2018, 7, 9, 10, 55, tzinfo=timezone.utc).timestamp()) - ORIGIN
# Lags and intercepts in milliseconds, slopes in milliseconds per day.
SLOPE_MIN, SLOPE_MAX, INTERCEPT_MAX = -1500, 490, 119_000
CENTER = 45_000 - Fraction(640 * TARGET, DAY)
PATH, SEARCH, WIDE = 7000, 11_000, 60_000


def read_matches():
    raw = subprocess.check_output(["git", "show", f"{BASE}:experiments/ten-km/clocks.csv"])
    digest = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if digest != BLOB:
        raise ValueError(f"Wrong input blob {digest}")
    rows = []
    for row in csv.DictReader(raw.decode("utf-8").splitlines()):
        stamp = datetime.strptime(row["file"], "%Y%m%d_%H%M%SZ").replace(tzinfo=timezone.utc)
        delay = Fraction(row["delay"]) * 1000
        if delay.denominator != 1:
            raise ValueError("Lag is not an integer number of milliseconds")
        rows.append((int(stamp.timestamp()) - ORIGIN, int(delay), stamp.date()))
    if len(rows) != 138:
        raise ValueError(f"Expected 138 matches, got {len(rows)}")
    return rows


def vertices(rows, radius):
    # Each sloped boundary has equation DAY * intercept = cut - slope * elapsed.
    lines = {(0, 0), (0, DAY * INTERCEPT_MAX)}
    lines.update((elapsed, DAY * (delay + offset)) for elapsed, delay, _ in rows
                 for offset in (-radius, radius))
    for elapsed, cut in sorted(lines):
        for slope in (SLOPE_MIN, SLOPE_MAX):
            yield slope, cut - slope * elapsed, 1
    for (left, bottom), (right, top) in combinations(sorted(lines), 2):
        height, width = top - bottom, right - left
        if width and SLOPE_MIN * width <= height <= SLOPE_MAX * width:
            yield height, bottom * width - height * left, width


def bounds(rows, radius, omit_dates=False):
    dates = sorted({date for _, _, date in rows})
    date_sizes = Counter(date for _, _, date in rows)
    required = {None: 114}
    if omit_dates:
        required.update({date: (114 * (138 - date_sizes[date]) + 137) // 138 for date in dates})
    bins = {case: [None, None] for case in required}
    minimum = min(required.values())
    pieces = [(elapsed, DAY * (delay - radius), DAY * (delay + radius), date)
              for elapsed, delay, date in rows]
    for slope, intercept, den in vertices(rows, radius):
        if not 0 <= intercept <= DAY * INTERCEPT_MAX * den:
            continue
        supported = Counter(date for elapsed, low, high, date in pieces
                            if low * den <= intercept + slope * elapsed <= high * den)
        total = supported.total()
        if total < minimum:
            continue
        target = Fraction(intercept + slope * TARGET, den * DAY)
        for case, threshold in required.items():
            support = total - supported[case]
            if support < threshold:
                continue
            witness = (target, Fraction(slope, den), Fraction(intercept, den * DAY), support)
            lower, upper = bins[case]
            if lower is None or witness < lower:
                bins[case][0] = witness
            if upper is None or witness > upper:
                bins[case][1] = witness
    return bins


def seconds(value):
    return f"{float(value / 1000):.6f}"


def describe(label, pair, required):
    lower, upper = pair
    if lower is None:
        print(f"{label}: no eligible fit (required {required})")
        return
    left, right = lower[0] - PATH, upper[0] + PATH
    print(f"{label}: clock [{seconds(lower[0])}, {seconds(upper[0])}] s; "
          f"direct lag [{seconds(left)}, {seconds(right)}] s")
    print(f"  margins inside strict window: {seconds(left - (CENTER - SEARCH))}, "
          f"{seconds(CENTER + SEARCH - right)} s; +/-60 s covered: {-WIDE <= left <= right <= WIDE}")
    for label, (_, slope, intercept, support) in zip(("lower", "upper"), pair):
        print(f"  {label} witness: b={intercept / 1000}, a={slope / 1000} s/day, "
              f"support={support} (required {required})")


def main():
    rows = read_matches()
    sizes = Counter(date for _, _, date in rows)
    primary = bounds(rows, 8000, omit_dates=True)
    rounded = bounds(rows, 8006)
    print(f"Input: {len(rows)} matches on {len(sizes)} UTC dates")
    print(f"Search at 2018-07-09 10:55 UTC: ({seconds(CENTER - SEARCH)}, "
          f"{seconds(CENTER + SEARCH)}) s")
    describe("Primary", primary[None], 114)
    describe("Rounding", rounded[None], 114)
    margins = []
    for date, count in sorted(sizes.items()):
        pair = primary[date]
        required = (114 * (138 - count) + 137) // 138
        describe(f"Omit {date} ({count}/{len(rows)} removed)", pair, required)
        if pair[0] is not None:
            margins.append((pair[0][0] - PATH - (CENTER - SEARCH),
                            CENTER + SEARCH - pair[1][0] - PATH))
    print(f"Date omissions: {len(margins)}/{len(sizes)} have a fit")
    for label, values in zip(("Lower", "Upper"), zip(*margins)):
        print(f"{label} omission margins: {seconds(min(values))} to {seconds(max(values))} s")


if __name__ == "__main__":
    main()
