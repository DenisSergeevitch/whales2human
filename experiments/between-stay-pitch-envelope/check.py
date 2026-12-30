"""Recount independently using a fixed gate direction and chord interpolation."""

import csv
import io
import math
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
EPSILON = 1e-6
GATE_TOLERANCE = 1e-9
REJECTED = {
    ("sw15_090a", 33079, 33596): "third position",
    ("sw16_115a", 3329, 7168): "third position",
}
CAUTION = ("sw15_061c", 3163, 3682)


def csv_rows(filename):
    source = subprocess.check_output(
        ["git", "show", f"{BASE}:experiments/nose-axis/{filename}"], cwd=ROOT
    ).decode("utf-8")
    return list(csv.DictReader(io.StringIO(source)))


def span(row):
    return row["tag"], Decimal(row["from_s"]), Decimal(row["to_s"])


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def product(a, b):
    return sum(a[i] * b[i] for i in range(3))


def normal(a, b):
    return tuple(a[j] * b[k] - a[k] * b[j] for j, k in [(1, 2), (2, 0), (0, 1)])


def blend(a, b, fraction):
    return tuple((1 - fraction) * a[i] + fraction * b[i] for i in range(3))


def normalize(v):
    size = math.sqrt(product(v, v))
    return tuple(x / size for x in v)


def degrees_up(direction, nose):
    return math.degrees(math.atan2(product(direction, nose), math.hypot(*normal(direction, nose))))


def direction(midpoint, off_plane, angle):
    sine = math.sin(math.radians(angle))
    cosine = math.cos(math.radians(angle))
    return tuple(sine * x + cosine * y for x, y in zip(midpoint, off_plane))


def project(a, b):
    midpoint = normalize(blend(a, b, 0.5))
    off_plane = normalize(normal(a, b))
    up = direction(midpoint, off_plane, 5.1)
    down = tuple(-x for x in up)
    endpoint_up = max(degrees_up(up, a), degrees_up(up, b))
    endpoint_down = min(degrees_up(down, a), degrees_up(down, b))
    gate_up = endpoint_up <= 4.9 + GATE_TOLERANCE
    gate_down = endpoint_down >= -4.9 - GATE_TOLERANCE
    require(gate_up == gate_down, "opposite signed gates disagree")
    require(abs(degrees_up(up, midpoint) - 5.1) < EPSILON, "upward gate construction")
    require(abs(degrees_up(down, midpoint) + 5.1) < EPSILON, "downward gate construction")

    upper = degrees_up(midpoint, midpoint) - max(degrees_up(midpoint, a), degrees_up(midpoint, b))
    reverse = tuple(-x for x in midpoint)
    lower = min(degrees_up(reverse, a), degrees_up(reverse, b)) - degrees_up(reverse, midpoint)
    require(abs(upper - lower) < EPSILON, "opposite outward bounds disagree")

    safe_sine = math.sin(math.radians(5.0)) / product(a, midpoint)
    if safe_sine <= 1:
        safe_up = direction(midpoint, off_plane, math.degrees(math.asin(safe_sine)))
        safe_down = tuple(-x for x in safe_up)
        for i in range(101):
            candidate = normalize(blend(a, b, i / 100))
            require(degrees_up(safe_up, candidate) >= 5.0 - EPSILON, "safe upward gate failed")
            require(degrees_up(safe_down, candidate) <= -5.0 + EPSILON, "safe downward gate failed")
    return upper, gate_up


def main():
    tracks = defaultdict(list)
    for row in csv_rows("stays.csv"):
        tag, start, end = span(row)
        vector = normalize(tuple(float(row[f"forward_{axis}"]) for axis in "xyz"))
        tracks[tag].append((start, end, vector))
    adjacent = {}
    for tag, track in tracks.items():
        ordered = sorted(track)
        for (_, left_end, left), (right_start, _, right) in zip(ordered, ordered[1:]):
            if left_end < right_start:
                key = (tag, left_end, right_start)
                require(key not in adjacent, f"duplicate adjacent gap {key}")
                adjacent[key] = (left, right)

    output = subprocess.check_output(
        [sys.executable, "-I", str(Path(__file__).with_name("score.py"))],
        cwd=ROOT,
        encoding="utf-8",
    )
    csv_lines = [line for line in output.splitlines() if line.count(",") == 7]
    primary = {span(row): row for row in csv.DictReader(csv_lines)}
    source = [span(row) for row in csv_rows("gaps.csv")]
    require(len(source) == len(primary) and set(source) == set(primary), "inventory mismatch")

    total = hits = 0
    for key in source:
        result = primary[key]
        if key in REJECTED:
            require(result["status"] == REJECTED[key], f"third position was retained: {key}")
            continue
        expected_status = "061c caution" if key == CAUTION else "retained"
        require(result["status"] == expected_status, f"unverified status for {key}")
        width, hit = project(*adjacent[key])
        require(abs(width - float(result["arc_overshoot_degrees"])) < EPSILON, f"bound mismatch: {key}")
        require(hit == (result["witness"] == "1"), f"witness mismatch: {key}")
        if key != CAUTION:
            hits += hit
            total += 1
    require(f"Witnesses: {hits}/{total} retained gaps" in output, "primary total mismatch")
    print(f"CHECK PASS: {hits}/{total} retained gaps have independently verified signed witnesses")


if __name__ == "__main__":
    main()
