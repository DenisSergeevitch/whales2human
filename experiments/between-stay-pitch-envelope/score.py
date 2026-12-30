"""Score the preregistered short-arc pitch bound on public gap metadata."""

import csv
import hashlib
import io
import math
import re
import subprocess
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
ROOT = Path(__file__).resolve().parents[2]
NOSE = "experiments/nose-axis"
BLOBS = {
    f"{NOSE}/stays.csv": "e7b6d9cfd95042b86cf9f62e65ba70e046f88e4f",
    f"{NOSE}/gaps.csv": "f0c0feeecb6111636bd75533f6b6f5f389b55428",
    f"{NOSE}/frame.py": "4acc40dc8da1d9dd6efd8cbf55e59aced15dc656",
    "discoveries/drifting-posture.md": "e843e6a7a04540af937f55f821946dd639c8fc52",
}
THIRD = {("sw15_090a", 33079, 33596), ("sw16_115a", 3329, 7168)}
CAUTION = ("sw15_061c", 3163, 3682)
ARC_TOL = 1e-12
ANGLE_TOL = 1e-9


def read_file(path):
    data = subprocess.run(
        ["git", "show", f"{BASE}:{path}"], cwd=ROOT, check=True, capture_output=True
    ).stdout
    header = f"blob {len(data)}\0".encode("ascii")
    if hashlib.sha1(header + data).hexdigest() != BLOBS[path]:
        raise ValueError(f"Wrong input version for {path}")
    return data


def rows(path):
    return list(csv.DictReader(io.StringIO(read_file(path).decode("utf-8"))))


def locator(row):
    return row["tag"], Decimal(row["from_s"]), Decimal(row["to_s"])


def recording_date(tag):
    year, day = map(int, re.fullmatch(r"sw(\d\d)_(\d\d\d)[a-z]", tag).groups())
    return (date(2000 + year, 1, 1) + timedelta(days=day - 1)).isoformat()


def dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return (y * w - z * v, z * u - x * w, x * v - y * u)


def unit(vector):
    length = math.hypot(*vector)
    if length == 0 or not math.isfinite(length):
        raise ValueError("invalid vector")
    return tuple(x / length for x in vector)


def nose(row):
    return unit(tuple(float(row[f"forward_{axis}"]) for axis in "xyz"))


def pitch(gravity, candidate):
    return math.degrees(math.asin(max(-1.0, min(1.0, dot(gravity, candidate)))))


def evaluate(a, b):
    normal = cross(a, b)
    delta = math.atan2(math.hypot(*normal), dot(a, b))
    if math.pi - delta <= ARC_TOL:
        raise ValueError("antipodal arc")
    if delta <= ARC_TOL:
        return 0.0, 4.9, False

    midpoint = unit(tuple(x + y for x, y in zip(a, b)))
    normal = unit(normal)
    ceiling = math.asin(min(1.0, math.sin(math.radians(4.9)) / math.cos(delta / 2)))
    gravity = tuple(
        math.sin(ceiling) * center + math.cos(ceiling) * perpendicular
        for center, perpendicular in zip(midpoint, normal)
    )
    upper = math.degrees(ceiling)
    if abs(upper - 5.1) <= ANGLE_TOL:
        raise ValueError("gate indeterminate at tolerance")
    witnessed = upper > 5.1
    if witnessed:
        opposite = tuple(-value for value in gravity)
        if not (
            max(pitch(gravity, a), pitch(gravity, b)) <= 4.9 + ANGLE_TOL
            and pitch(gravity, midpoint) >= 5.1 - ANGLE_TOL
            and min(pitch(opposite, a), pitch(opposite, b)) >= -4.9 - ANGLE_TOL
            and pitch(opposite, midpoint) <= -5.1 + ANGLE_TOL
        ):
            raise ValueError("signed witness did not substitute")
    return math.degrees(delta) / 2, upper, witnessed


def audit():
    stays = rows(f"{NOSE}/stays.csv")
    gaps = rows(f"{NOSE}/gaps.csv")
    if len(gaps) != 21 or len({row["tag"] for row in gaps}) != 14:
        raise ValueError("Unexpected source inventory")
    if len({locator(row) for row in gaps}) != len(gaps):
        raise ValueError("Duplicate source gap")
    results = {}
    for tag, start, end in map(locator, gaps):
        key = (tag, start, end)
        if key in THIRD:
            results[key] = ("third position", None)
            continue
        if end <= start:
            results[key] = ("nonpositive gap", None)
            continue
        tagged = sorted((row for row in stays if row["tag"] == tag), key=lambda r: locator(r)[1])
        previous = [i for i, row in enumerate(tagged) if locator(row)[2] == start]
        following = [i for i, row in enumerate(tagged) if locator(row)[1] == end]
        if len(previous) != 1 or len(following) != 1 or following[0] != previous[0] + 1:
            results[key] = ("join abstention", None)
            continue
        try:
            geometry = evaluate(nose(tagged[previous[0]]), nose(tagged[following[0]]))
        except ValueError as error:
            results[key] = (str(error), None)
            continue
        results[key] = ("061c caution" if key == CAUTION else "retained", geometry)
    return results


def main():
    for path in (f"{NOSE}/frame.py", "discoveries/drifting-posture.md"):
        read_file(path)
    results = audit()
    denominators, hits = Counter(), Counter()
    retained_tags = set()
    print("tag,from_s,to_s,date,status,arc_overshoot_degrees,max_interior_pitch_degrees,witness")
    for (tag, start, end), (status, geometry) in results.items():
        group = recording_date(tag)
        if status == "retained":
            denominators[group] += 1
            hits[group] += int(geometry[2])
            retained_tags.add(tag)
        numbers = ",,," if geometry is None else f",{geometry[0]:.9f},{geometry[1]:.9f},{int(geometry[2])}"
        print(f"{tag},{start},{end},{group},{status}{numbers}")
    for group, count in sorted(denominators.items()):
        print(f"{group}: {hits[group]}/{count}")
    total_hits = hits.total()
    omitted = [total_hits - hits[group] for group in denominators]
    print(f"Witnesses: {total_hits}/{denominators.total()} retained gaps on "
          f"{len(retained_tags)} tags and {len(denominators)} dates")
    if omitted:
        print(f"Leave-one-date-out witnesses: {min(omitted)}-{max(omitted)}")


if __name__ == "__main__":
    main()
