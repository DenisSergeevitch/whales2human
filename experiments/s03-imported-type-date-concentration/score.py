"""Replay a frozen, date-balanced S03 template agreement comparison."""
import csv
import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path

S03 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
S02 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}


def read(path, digest):
    content = Path(path).read_bytes()
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError("Input checksum mismatch")
    return csv.DictReader(content.decode("utf-8-sig").splitlines())


def gaps(row):
    return tuple(float(row[f"ICI{i}"]) for i in range(1, 5))


def profile(gaps):
    logs = tuple(map(math.log, gaps))
    mean = sum(logs) / 4
    return tuple(gap - mean for gap in logs)


def templates(path):
    vectors = defaultdict(list)
    stable_vectors = defaultdict(list)
    for row in read(path, S02):
        label = row["coda_type"].strip().removesuffix(".0")
        if (
            row["loc"].strip() != "GAL"
            or row["nclicks"].strip() not in {"5", "5.0"}
            or row["date"].strip().upper() in MISSING
            or label.upper() in MISSING
        ):
            continue
        try:
            values = gaps(row)
        except ValueError:
            continue
        if all(math.isfinite(value) and value > 0.005 for value in values):
            vector = profile(values)
            vectors[label].append(vector)
            if row["year"].strip() not in {"1992", "1993"}:
                stable_vectors[label].append(vector)
    return [centroids(vectors), centroids(stable_vectors)]


def centroids(vectors):
    return {
        label: tuple(sum(column) / len(rows) for column in zip(*rows))
        for label, rows in sorted(vectors.items()) if len(rows) >= 10
    }


def catalogue(path):
    screens = Counter()
    dates = defaultdict(dict)
    seen = set()
    for row in read(path, S03):
        day, key = row["date"].strip(), row["codanum"].strip()
        if len(day) != 8 or not day.isascii() or not day.isdecimal() or not key:
            raise ValueError("Invalid S03 date or coda key")
        day_parsed = date(int(day[:4]), int(day[4:6]), int(day[6:]))
        if not date(2023, 2, 15) <= day_parsed <= date(2023, 5, 4) or (day, key) in seen:
            raise ValueError("Unexpected S03 date or repeated coda key")
        seen.add((day, key))
        if any(row[f"ICI{i}"].strip() for i in range(5, 26)):
            screens["trailing_gap"] += 1
            continue
        try:
            values = gaps(row)
        except ValueError:
            screens["invalid_prefix"] += 1
            continue
        if not all(math.isfinite(value) and value >= 0.015 for value in values):
            screens["short_or_invalid"] += 1
            continue
        dates[day][key] = values
    if len({day for day, _ in seen}) != 23:
        raise ValueError("Unexpected S03 date count")
    for rows in dates.values():
        repeats = set()
        for first, second in combinations(rows, 2):
            if all(abs(x - y) <= 0.002 + 1e-15 for x, y in zip(rows[first], rows[second])):
                repeats.update((first, second))
        screens["possible_repeat"] += len(repeats)
        for key in repeats:
            del rows[key]
    return dates, screens


def assign(vectors, values):
    centered = profile(values)
    return min(vectors, key=lambda key: (math.dist(centered, vectors[key]), key))


def cross(first, second):
    return sum(second[label] for label in first.elements())


def within(counts):
    return sum(count * (count - 1) // 2 for count in counts.values())


def compare(dates, vectors, prefix):
    days = sorted(day for day, rows in dates.items() if len(rows) >= 5)
    if not vectors:
        raise ValueError("Missing historical templates")
    samples = [
        random.Random(f"{prefix}:{day}").sample(sorted(dates[day]), 5)
        for day in days
    ]
    labels = [
        tuple(assign(vectors, dates[day][key]) for key in keys)
        for day, keys in zip(days, samples)
    ]
    counts = list(map(Counter, labels))
    near = []
    far = []
    for left, right in combinations(range(len(days)), 2):
        gap = (date.fromisoformat(days[right]) - date.fromisoformat(days[left])).days
        if gap <= 7:
            near.append((left, right))
        elif gap >= 14:
            far.append((left, right))
    pooled = sorted(label for profile in labels for label in profile)
    result = {
        "dates": len(days),
        "codas": len(pooled),
        "type_totals": sorted(Counter(pooled).values(), reverse=True),
        "supported_templates": len(vectors),
        "near_pairs": len(near),
        "far_pairs": len(far),
    }
    if min(len(days), len(near), len(far)) < 10:
        return result | {"verdict": "SUPPORT_SHORTFALL"}

    n = len(days)
    identity = list(range(n))
    matrix = [[cross(first, second) for second in counts] for first in counts]

    def total(pairs, indices):
        return sum(matrix[indices[i]][indices[j]] for i, j in pairs)

    def scaled_contrast(indices):
        return total(near, indices) * len(far) - total(far, indices) * len(near)

    nsum, fsum = total(near, identity), total(far, identity)
    observed = scaled_contrast(identity)
    wsum = sum(map(within, counts))
    within_rng, date_rng = random.Random(8302), random.Random(8303)
    wtail = dtail = 1
    wnull = dnull = 0
    for _ in range(4999):
        shuffled_labels = pooled.copy()
        within_rng.shuffle(shuffled_labels)
        wcount = sum(within(Counter(shuffled_labels[i:i + 5])) for i in range(0, len(pooled), 5))
        wtail += wcount >= wsum
        wnull += wcount
        shuffled_dates = identity.copy()
        date_rng.shuffle(shuffled_dates)
        dcount = scaled_contrast(shuffled_dates)
        dtail += dcount >= observed
        dnull += dcount

    def leave_out(k):
        selected_near = [(i, j) for i, j in near if k not in (i, j)]
        selected_far = [(i, j) for i, j in far if k not in (i, j)]
        if not selected_near or not selected_far:
            return None
        return total(selected_near, identity) / (25 * len(selected_near)) - total(
            selected_far, identity
        ) / (25 * len(selected_far))

    omissions = [leave_out(k) for k in identity]
    supported = [value for value in omissions if value is not None]
    scale = 25 * len(near) * len(far)
    verdict = (
        "CRITERIA_MET"
        if 20 * observed >= scale and dtail <= 250 and supported and min(supported) > 0
        else "CRITERIA_NOT_MET"
    )
    return result | {
        "within_matches": wsum,
        "near_matches": nsum,
        "far_matches": fsum,
        "within_null_mean": wnull / (4999 * 10 * n),
        "cross_null_mean": dnull / (4999 * scale),
        "within_tail_numerator": wtail,
        "cross_tail_numerator": dtail,
        "cross_contrast": observed / scale,
        "omission_min": min(supported) if supported else None,
        "omission_max": max(supported) if supported else None,
        "omissions_supported": len(supported),
        "verdict": verdict,
    }


def main(s03, s02):
    dates, screens = catalogue(s03)
    base, stable = templates(s02)
    report = {
        "eligible_codas": sum(map(len, dates.values())),
        "screen": screens,
        "panels": {
            "primary": compare(dates, base, 8301),
            "second_draw": compare(dates, base, 8304),
            "rounding": compare(dates, stable, 8301),
        },
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
