"""Replay the T-4400 uniform-ray comparison from checksummed public summaries."""

import csv
import hashlib
import io
import math
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
BOXES_SHA = "7703f2e2025dc7677b1a04e263bcb5afd0262da308c3cb864e467d1c7db7abe1"
C = 1500
V = 20
ALLOWANCE_MS = 52
OFFSET_M = 20
ANGLE_RAD = math.radians(5)
DEPTH = {"BLE": 850, "SAV": 750}


def elevation(hundredths):
    return math.radians((hundredths + 500) / 100)


def azimuth_penalty(hundredths):
    raw = math.radians(hundredths / 100)
    return math.ceil(100 * math.degrees(math.asin(math.sin(ANGLE_RAD) / math.cos(raw))))


def projection_bracket(a_max, eta, bearing_cosine):
    a = min(a_max, math.atan2(eta, bearing_cosine)) if bearing_cosine > 0 else a_max
    z = min(eta, math.tan(a))
    return math.hypot(1, z) - bearing_cosine * math.cos(a) - z * math.sin(a)


def check_bracket(a_max, eta, bearing_cosine):
    # Eliminate A at fixed B first. With A at its cap the B optimum is tan(a_max).
    z = min(math.sin(a_max) / math.cos(a_max), eta)
    a = min(a_max, math.atan2(z, bearing_cosine)) if bearing_cosine > 0 else a_max
    base = math.dist((0, 0), (1, z))
    return math.fsum((base, -math.cos(a) * bearing_cosine, -math.sin(a) * z))


def time_bound(a, b, azimuth, depth, anchor, calculate):
    direct, image, gap_ms = anchor
    if max(a, b, direct, image) + 500 >= 9000:
        return 0.0
    old_range = 2 * depth / (math.tan(elevation(direct)) + math.tan(elevation(image)))
    displacement = (V * (gap_ms + ALLOWANCE_MS) / 1000 + OFFSET_M) / (1 - V / C)
    range_min = old_range - displacement
    if range_min <= 0:
        return 0.0
    azimuth_min = max(0, azimuth - azimuth_penalty(a) - azimuth_penalty(b))
    bearing_cosine = math.cos(math.radians(azimuth_min / 100))
    eta = min(math.tan(elevation(b)), depth / range_min)
    bracket = max(0.0, calculate(elevation(a), eta, bearing_cosine))
    return 1000 * (range_min * bracket - OFFSET_M) / C


def guarded_floor(raw_ms):
    return math.floor(max(0.0, raw_ms - 1))


def run_controls():
    for calculate in (projection_bracket, check_bracket):
        assert abs(calculate(0.3, 0.25, 1.0)) < 1e-14
        assert calculate(0.0, 0.0, -1.0) == 2.0
    for calculate in (projection_bracket, check_bracket):
        assert time_bound(8500, 0, 18000, 850, (0, 0, 1000), calculate) == 0
        assert time_bound(0, 0, 18000, 850, (8400, 8400, 30000), calculate) == 0


def load_boxes():
    root = Path(__file__).resolve().parents[2]
    data = subprocess.check_output(
        ["git", "show", f"{BASE}:experiments/before-reply/boxes.csv"], cwd=root
    )
    if hashlib.sha256(data).hexdigest() != BOXES_SHA:
        raise ValueError("The pinned T-4400 input differs from the registered checksum.")
    reader = csv.DictReader(io.StringIO(data.decode("utf-8")))
    needed = {
        "status", "phase", "index", "device", "day", "file", "anchors", "triplets",
        "A100", "B100", "Z100", "ceiling", "main", "clear", "passed", "min_ms",
    }
    if not reader.fieldnames or not needed.issubset(reader.fieldnames):
        raise ValueError("The public T-4400 input is missing required fields.")
    rows = list(reader)
    assert len(rows) == 82
    assert len({(row["phase"], row["index"]) for row in rows}) == len(rows)
    return [row for row in rows if row["status"] == "scored"]


def score(row, calculate):
    a, b, z, ceiling = (int(row[field]) for field in ("A100", "B100", "Z100", "ceiling"))
    assert 0 <= a <= 9000 and 0 <= b <= 9000 and 0 <= z <= 18000 and ceiling >= 0
    anchors = [tuple(map(int, item.split("/"))) for item in row["triplets"].split()]
    assert len(anchors) == int(row["anchors"]) >= 4
    for direct, image, gap in anchors:
        assert 0 <= direct <= 9000 and 0 <= image <= 9000 and gap > ceiling + 995
    depth = DEPTH[row["device"][:3]]
    raw = [time_bound(a, b, z, depth, anchor, calculate) for anchor in anchors]
    margin_ms = min(map(guarded_floor, raw)) - ceiling - ALLOWANCE_MS
    return margin_ms, raw


def format_counts(counts):
    return (
        f"both={counts[True, True]} uniform_only={counts[False, True]} "
        f"layered_only={counts[True, False]} neither={counts[False, False]}"
    )


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    run_controls()
    rows = load_boxes()
    assert len(rows) == 78 and sum(int(row["anchors"]) for row in rows) == 1272
    assert sum(int(row["main"]) > 0 for row in rows) == 13
    totals = Counter()
    days = defaultdict(Counter)
    files = set()
    clear = Counter()
    max_time_error_ms = 0
    print("phase index UTC_day device file layered_margin_ms uniform_margin_ms clear order")
    for row in rows:
        margin, raw = score(row, projection_bracket)
        other_margin, other_raw = score(row, check_bracket)
        error = max(abs(one - two) for one, two in zip(raw, other_raw, strict=True))
        assert error <= 0.000001
        max_time_error_ms = max(max_time_error_ms, error)
        assert (margin > 0) == (other_margin > 0)
        layered = int(row["main"])
        pair = layered > 0, margin > 0
        totals[pair] += 1
        days[row["day"]][pair] += 1
        files.add((row["phase"], row["device"], row["file"]))
        if pair == (False, True):
            clear[row["clear"] or "unavailable"] += 1
        print(
            row["phase"], row["index"], row["day"], row["device"], row["file"],
            layered, margin, row["clear"] or "-", int(row["min_ms"]) > ALLOWANCE_MS,
        )
    print("\nUTC_day windows both uniform_only layered_only neither")
    for day, counts in sorted(days.items()):
        print(day, sum(counts.values()), *(counts[key] for key in (
            (True, True), (False, True), (True, False), (False, False),
        )))
    dominant = min(days, key=lambda day: (-sum(days[day].values()), day))
    print(f"\n{len(rows)} windows, {len(files)} files, {len(days)} dates, 1272 earlier pairs")
    print(f"Matched {format_counts(totals)}")
    print(
        f"Without {dominant}, {len(rows) - sum(days[dominant].values())} windows: "
        + format_counts(totals - days[dominant])
    )
    print(
        f"New exclusions, published clear={clear['1']}, failed={clear['0']}, "
        f"unavailable={clear['unavailable']}"
    )
    print(f"Independent projection agreement on every window; max error {max_time_error_ms:.3g} ms")


if __name__ == "__main__":
    main()
