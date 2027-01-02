"""Joint delay and direction on the AR40 departure. No acoustic observations."""

import csv
import hashlib
import io
import itertools
import math
import sys
import tarfile
from datetime import datetime
from pathlib import Path

LENGTH = {"C": 89.037, "S": 212.097, "D": 257.564, "F": 278.021}
EPS = 1e-10


def track(archive):
    path = Path(__file__).resolve().parents[1] / "whale-minutes/recorders.csv"
    raw = path.read_bytes()
    if (
        hashlib.sha256(raw).hexdigest()
        != "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e"
    ):
        raise ValueError("recorders.csv changed")
    (a,) = [
        r
        for r in csv.DictReader(raw.decode().splitlines())
        if r["recorder"] == "BLE2018-384"
    ]
    lat, lon = float(a["latitude"]), float(a["longitude"])
    with (
        tarfile.open(archive, "r:gz") as bag,
        bag.extractfile("AR40/611086/data/AR40_bestres.geoCSV") as src,
    ):
        raw = src.read()
    if (
        hashlib.sha256(raw).hexdigest()
        != "30caf6ccb9e0b9d3dc6757b614d1da0faf120ba2bf461c13b587716dc7873528"
    ):
        raise ValueError("navigation changed")
    start = datetime(2019, 10, 28, 15, 45, 27)
    fixes = {}
    for row in csv.reader(
        line for line in io.StringIO(raw.decode()) if "2019-10-28T15:" in line
    ):
        if row[3] not in ("1", "2", "4", "5"):
            continue
        t = (datetime.fromisoformat(row[0].removesuffix("Z")) - start).total_seconds()
        if 0 <= t < 207.992:
            x, y = map(float, row[1:3])
            if abs(x) <= 180 and abs(y) <= 90:
                east = (
                    math.radians(x - lon)
                    * 6371000
                    * math.cos(math.radians((y + lat) / 2))
                )
                fixes.setdefault(t, (east, math.radians(y - lat) * 6371000))
    if sorted(map(int, fixes)) != list(range(208)):
        raise ValueError("unexpected coverage")
    return [(t, *fixes[t]) for t in sorted(fixes)]


def slope(times, differences, span):
    # All pairwise residual differences must be within span metres.
    low, high = -math.inf, math.inf
    for i, t in enumerate(times):
        for j in range(i):
            delta = differences[i] - differences[j]
            dt = t - times[j]
            low = max(low, (delta - span) / dt)
            high = min(high, (delta + span) / dt)
            if low > high:
                return None
    return (low + high) / 2


def assess(points, depth, p, q, motion, ms, radians, drift):
    """Reject only by a lower bound. Return a witness only at the center."""
    diff = []
    angle = 0.0
    for _, x, y in points:
        r = math.hypot(x - p[0], y - p[1], depth)
        s = math.hypot(x - q[0], y - q[1], depth)
        diff.append(r - s)
        chord = math.hypot(
            (x - p[0]) / r - (x - q[0]) / s,
            (y - p[1]) / r - (y - q[1]) / s,
            depth / r - depth / s,
        )
        angle = max(angle, math.asin(min(1.0, chord / 2)))
        if angle > radians + motion / (2 * depth) + EPS:
            return False
    rate = 0.0
    if drift:
        times = [t for t, _, _ in points]
        if slope(times, diff, 6 * (ms + EPS) + 2 * motion) is None:
            return False
        rate = slope(times, diff, 6 * ms)
        if rate is None:
            return None
        diff = [d - rate * t for d, t in zip(diff, times)]
    time = (max(diff) - min(diff)) / 6
    if time > ms + motion / 3 + EPS:
        return False
    if time < ms - EPS and angle < radians - EPS:
        return time, math.degrees(angle), rate
    return None


def search(points, pair, ms=1.0, deg=1.0, depth=868.0, drift=False):
    a, b = map(LENGTH.get, pair)
    # A subset may disprove overlap. Only the entire record can prove it.
    subset = points[:: max(1, len(points) // 4)] + [points[-1]]
    boxes = [(math.pi, math.pi)]
    for level in range(23):
        half = math.pi / 2**level
        smaller = []
        for u, v in boxes:
            p = a * math.cos(u), a * math.sin(u)
            q = b * math.cos(v), b * math.sin(v)
            args = depth, p, q, (a + b) * half, ms, math.radians(deg), drift
            result = assess(subset, *args)
            if result is False:
                continue
            if result is not None:
                result = assess(points, *args)
                if result is False:
                    continue
                if result is not None:
                    return "overlap", (u, v, *result)
            smaller.extend(
                (u + i, v + j)
                for i in (-half / 2, half / 2)
                for j in (-half / 2, half / 2)
            )
        if not smaller:
            return "separate", ()
        boxes = smaller
    return "unresolved", ()


def main(points):
    print("One departure, fixes", len(points))
    print(
        "scenario pair decision | witness radians from east, ms, degrees, relative slope m/s"
    )
    assert search(points, "CC")[0] == "overlap"
    tests = [
        ("joint", points, {}),
        ("time", points, {"deg": math.inf}),
        ("direction", points, {"ms": math.inf}),
        ("wide", points, {"deg": 3}),
        ("slow", points, {"ms": 5}),
        ("both", points, {"ms": 5, "deg": 3}),
        ("deep", points, {"depth": 900}),
        ("early", points[:104], {}),
        ("late", points[104:], {}),
        ("still-time", [points[0]] * 208, {"deg": math.inf}),
        ("drift", points, {"drift": True}),
    ]
    for label, sample, options in tests:
        for pair in itertools.combinations(LENGTH, 2):
            verdict, witness = search(sample, pair, **options)
            print(label, "".join(pair), verdict, *(f"{x:.12f}" for x in witness))


if __name__ == "__main__":
    main(track(sys.argv[1]))
