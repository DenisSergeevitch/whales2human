"""Joint ray reachability for the five published Blake crossing decisions."""

import csv
import gzip
import hashlib
import io
import itertools
import math
import subprocess

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
PINS = {
    "384": "26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377",
    "705": "339a5c423cd4b62cc1b1994bff5b56557b8ac04645fafcd7621d64ed6b777367",
}
CASES = (
    ("20191003T114618Z", 2, (2, 3), "03 Oct 2019", True),
    ("20191003T114618Z", 3, (2, 3), "03 Oct 2019", True),
    ("20191031T114618Z", 3, (0, 4), "31 Oct–02 Nov 2019", False),
    ("20191102T160618Z", 4, (0, 5), "31 Oct–02 Nov 2019", False),
    ("20201024T113957Z", 2, (0, 2), "24 Oct 2020", False),
)
# Name, maximum leg arrival time, extra echo allowance, AMAR705 depth, outer.
SCENARIOS = (
    ("primary", 60, 300, 868, True),
    ("phase slack", 120, 300, 868, True),
    ("AMAR705 depth", 60, 300, 900, True),
    ("printing only", 60, 0, 868, True),
    ("nominal", 60, 0, 868, False),
)
EPS = 1e-7


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def scale(a, r):
    return tuple(x * r for x in a)


def vector(bearing, elevation):
    a, h = map(math.radians, (bearing, elevation))
    return (math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))


def intersect(a, b):
    if a is None or b is None:
        return None
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return (lo, hi) if lo <= hi else None


def sphere_slice(ray, centre, width):
    longitudinal = dot(ray, centre)
    normal = math.dist(centre, scale(ray, longitudinal))
    if normal > width:
        return None
    half = math.sqrt((width - normal) * (width + normal))
    return longitudinal - half, longitudinal + half


def forward_slice(previous, old_ray, new_ray, allowed, radius):
    """Intersect the new ray with the capsule about the reachable old segment."""
    low, high = previous
    pieces = [sphere_slice(new_ray, scale(old_ray, r), radius) for r in (low, high)]
    cosine = min(1.0, dot(old_ray, new_ray))
    if cosine > 0:
        sine = math.dist(new_ray, scale(old_ray, cosine))
        cylinder = (
            low / cosine,
            min(high / cosine, radius / sine if sine else math.inf),
        )
        if cylinder[0] <= cylinder[1]:
            pieces.append(cylinder)
    pieces = [piece for piece in pieces if piece is not None]
    bounds = (min(p[0] for p in pieces), max(p[1] for p in pieces)) if pieces else None
    return intersect(bounds, allowed)


def reach(rays, intervals, radius, project):
    reachable = intervals[0]
    for old, new, allowed in zip(rays, rays[1:], intervals[1:]):
        if reachable is None or allowed is None:
            return False
        reachable = project(reachable, old, new, allowed, radius)
    return reachable is not None


def data():
    rows = {}
    stamps = {case[0] for case in CASES}
    for device, digest in PINS.items():
        year = 2018 if device == "384" else 2019
        path = f"experiments/whale-minutes/minutes/BLE{year}-{device}.csv.gz"
        raw = subprocess.check_output(["git", "show", f"{BASE}:{path}"])
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"Source digest mismatch for {device}")
        for row in csv.DictReader(io.StringIO(gzip.decompress(raw).decode("utf-8"))):
            stamp = row["recording"]
            if stamp in stamps:
                key = device, stamp, int(row["whale"]), int(row["minute"])
                if key in rows:
                    raise ValueError(f"Duplicate row {key}")
                rows[key] = row
    for stamp, m, ids, group, flip in CASES:
        candidates = {device for device, name, _, _ in rows if name == stamp}
        if len(candidates) != 1:
            raise ValueError(f"Recorder ambiguous or absent for {stamp}")
        device, = candidates
        tracks = [[rows[device, stamp, i, j] for j in range(m - 1, m + 4)] for i in ids]
        for row in itertools.chain.from_iterable(tracks):
            if int(row["clicks"]) < 12 or not all(
                math.isfinite(float(row[key])) for key in ("bearing", "height")
            ):
                raise ValueError(f"Missing reliable directions for {stamp} m={m}")
        if all(anchor(track[3], 868) is None for track in tracks):
            raise ValueError(f"No usable echo for {stamp} m={m}")
        yield (stamp, m, ids, group, flip), device, tracks


def anchor(row, depth):
    if not row["range"] or not row["depth"]:
        return None
    horizontal, z = float(row["range"]), depth - float(row["depth"])
    if horizontal < 0 or not all(map(math.isfinite, (horizontal, z))):
        return None
    x, y, _ = scale(vector(float(row["bearing"]), 0), horizontal)
    rounding = 1 + 2 * horizontal * math.sin(math.radians(0.025))
    return (x, y, z), rounding


def directions(rows):
    return [vector(float(row["bearing"]), float(row["height"])) for row in rows]


def travel(allowed):
    return allowed * 2.5 / (1 - 2.5 / 1500)


def path_problem(rows, device, scenario):
    _, seconds, slack, depth705, outer = scenario
    depth = depth705 if device == "705" else 868
    echo = anchor(rows[3], depth)
    if echo is None:
        # A sufficiently small constant radius works without a range measurement.
        return None
    rays = directions(rows)
    cap = travel(seconds)
    centre, rounding = echo
    width = slack + rounding if outer else 0
    radius_bound = math.hypot(*centre) + width + 4 * cap + EPS
    delta = 2 * radius_bound * math.sin(math.radians(0.275)) if outer else 0
    limits = [(0, radius_bound)] * 5
    if not outer:
        limits = [
            (0, min(radius_bound, depth / z if z > 0 else (depth - 1500) / z if z < 0 else math.inf))
            for _, _, z in rays
        ]
    limits[3] = intersect(limits[3], sphere_slice(rays[3], centre, width + delta + EPS))
    return rays, limits, cap + 2 * delta + EPS


def order(tracks, swapped, middle):
    return [
        tracks[i][:2] + [tracks[i ^ middle][2]] + tracks[i ^ swapped][3:]
        for i in (0, 1)
    ]


def compare(tracks, device, solve):
    results = {}
    for scenario in SCENARIOS:
        allocations = []
        for swap in (0, 1):
            # A kept allocation must accommodate both paths at once.
            kept = []
            for mid in (0, 1):
                problems = [path_problem(rows, device, scenario) for rows in order(tracks, swap, mid)]
                if all(problem is None or solve(*problem) for problem in problems):
                    kept.append(mid)
            allocations.append(tuple(kept))
        results[scenario[0]] = tuple(allocations)
    return results


def comparisons(tracks, swap):
    """Parent cone and restored fixed-range checks, at the published settings."""
    cone = []
    for i in (0, 1):
        row = tracks[i ^ swap][3]
        echo = anchor(row, 868)
        if echo:
            (x, y, z), _ = echo
            elevation = math.degrees(math.atan2(z, math.hypot(x, y)))
            gap = min(90, max(0, abs(elevation - float(tracks[i][1]["height"])) - 0.5))
            cone.append(max(0, math.hypot(x, y, z) * math.sin(math.radians(gap)) - 1))
    envelope = max(cone)
    restored = []
    for middle in (0, 1):
        paths = [[scale(ray, 1000) for ray in directions(rows)] for rows in order(tracks, swap, middle)]
        invalid = any(not 0 <= 868 - z <= 1500 for points in paths for _, _, z in points)
        speed = math.inf if invalid else max(
            math.dist(a, b) / 60 for points in paths for a, b in itertools.pairwise(points)
        )
        restored.append(speed)
    return envelope, min(restored)
