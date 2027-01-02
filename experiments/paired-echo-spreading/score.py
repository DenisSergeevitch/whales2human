"""Matched path-length audit of the published T-4436 echo summaries."""

import csv
import gzip
import hashlib
import io
import json
import math
import random
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
PARENT = "experiments/softer-when-faster"
PINS = {
    "blocks": "b633c151f38b63cd65b36496192fd3a3a274d0b5503014d676f3319004d507b4",
    "echoes": "36c48f937f15e628e1c7a316abd239b1a5c5fc96eac9b05d657bfbf039c4e300",
}
KEYS = ("recorder", "recording", "whale", "half")


def rows(name):
    blob = subprocess.check_output(["git", "show", f"{BASE}:{PARENT}/{name}.csv.gz"])
    if hashlib.sha256(blob).hexdigest() != PINS[name]:
        raise ValueError(f"Digest mismatch for {name}")
    return list(csv.DictReader(io.StringIO(gzip.decompress(blob).decode())))


def key(row):
    return tuple(row[field] for field in KEYS)


def joined():
    blocks = rows("blocks")
    echoes = rows("echoes")
    by_key = {key(row): row for row in blocks}
    if len(by_key) != len(blocks) or len({key(row) for row in echoes}) != len(echoes):
        raise ValueError("Duplicate block or echo key")
    if (len(blocks), len(echoes)) != (22978, 9152):
        raise ValueError("Unexpected input row count")
    tracks = defaultdict(list)
    rejected = Counter()
    for echo in echoes:
        locator = key(echo)
        block = by_key[locator]
        recorder, recording = locator[:2]
        day = datetime.strptime(recording[:8], "%Y%m%d")
        numbers = tuple(float(value or "nan") for value in (
            block["gap"], echo["click"], echo["echo"], echo["down"], echo["up"]
        ))
        gap, direct, reflected, down, up = numbers
        if not all(map(math.isfinite, numbers)):
            rejected["nonfinite"] += 1
            continue
        if not (0.35 <= gap <= 2 and int(echo["pairs"]) >= 8
                and 0.50 <= int(block["clicks"]) * gap / 30 <= 1.10):
            rejected["click_coverage"] += 1
            continue
        if (recorder in {"2022", "HAT2018-381"}
                or recorder == "VAC2018-510" and recording[:8] >= "20190711"
                or recorder == "VAC2019-510" and recording[:8] >= "20200630"):
            rejected["recorder_or_date"] += 1
            continue
        tracks[locator[:3]].append((int(block["half"]), math.log2(gap),
                                   direct, reflected, down, up, day))
    return tracks, rejected


def spreading(down, up, min_sum, coefficient):
    if abs(down) > 20 or not abs(down) < up <= 60:
        return None
    d, u = math.radians(down), math.radians(up)
    tangent_sum = math.tan(d) + math.tan(u)
    if tangent_sum < min_sum:
        return None
    horizontal = 2 / tangent_sum
    return tuple(coefficient * math.log10(horizontal / math.cos(a)) for a in (d, u))


def residual(values, halves):
    mid = math.fsum(values) / len(values)
    time = math.fsum(halves) / len(halves)
    offsets = [half - time for half in halves]
    slope = math.fsum(t * (v - mid) for t, v in zip(offsets, values))
    slope /= math.fsum(t * t for t in offsets)
    return [v - mid - slope * t for v, t in zip(values, offsets)]


def components(tracks, min_sum=0.20, coefficient=20, offset=0):
    parts = []
    rejected = Counter()
    for locator, track in sorted(tracks.items()):
        if median(abs(row[4] + offset) for row in track) > 10:
            rejected["outside_horizon"] += len(track)
            continue
        kept = []
        for half, pace, direct, reflected, down, up, day in sorted(track):
            correction = spreading(down + offset, up + offset, min_sum, coefficient)
            if correction is None:
                rejected["geometry"] += 1
                continue
            kept.append((half, pace, direct, reflected, *correction))
        if len(kept) < 5:
            rejected["short_track"] += len(kept)
            continue
        halves, pace, *responses = zip(*kept)
        x = residual(pace, halves)
        xx = math.fsum(v * v for v in x)
        if xx <= 1e-12:
            rejected["constant_pace"] += len(kept)
            continue
        xy = [math.fsum(a * b for a, b in zip(x, residual(y, halves))) for y in responses]
        parts.append((locator[0], track[0][-1], len(kept), (xx, *xy)))
    return parts, rejected


def combine(parts):
    return tuple(math.fsum(column) for column in zip(*parts))


def metrics(values):
    xx, direct, reflected, spread_direct, spread_echo = values
    result = {}
    for name, a, b in (
        ("raw", direct, reflected),
        ("spreading", -spread_direct, -spread_echo),
        ("corrected", direct + spread_direct, reflected + spread_echo),
    ):
        result[name] = [a / xx, b / xx, (a + b) / (2 * xx), (a - b) / xx]
    result["raw_minus_corrected"] = [result["spreading"][2]]
    return result


def grouped(parts, week):
    groups = defaultdict(list)
    for _, day, _, values in parts:
        groups[day.isocalendar()[:2] if week else day].append(values)
    return {label: combine(group) for label, group in sorted(groups.items())}


def percentile(values, probability):
    index = probability * (len(values) - 1)
    low = math.floor(index)
    fraction = index - low
    return values[low] * (1 - fraction) + values[math.ceil(index)] * fraction


def quantify(parts, week=False):
    groups = grouped(parts, week)
    report = {
        "rows": sum(part[2] for part in parts),
        "tracks": len(parts),
        "dates": len({part[1] for part in parts}),
        "groups": len(groups),
    }
    if report["tracks"] < 20 or report["dates"] < 10:
        return {**report, "decision": "insufficient coverage"}

    parameters = combine(groups.values())
    observed = metrics(parameters)
    rng = random.Random(4436)
    group_list = list(groups.values())
    n = len(group_list)
    draws = []
    for _ in range(5000):
        sampled = combine(group_list[rng.randrange(n)] for _ in range(n))
        if sampled[0] > 0:
            draws.append(metrics(sampled))
    nonpositive = positive = 0
    for _, _, _, (_, direct, reflected, spread_direct, spread_echo) in parts:
        raw = direct + reflected
        if raw > 0:
            positive += 1
            nonpositive += raw + spread_direct + spread_echo <= 0
    report.update(point=observed, positive_raw_tracks=positive,
                  nonpositive_corrected_of_positive=nonpositive,
                  invalid_draws=5000 - len(draws))
    if len(draws) < 4950:
        return {**report, "decision": "unsupported uncertainty"}

    intervals = {}
    for name, estimates in observed.items():
        intervals[name] = []
        for i in range(len(estimates)):
            values = sorted(draw[name][i] for draw in draws)
            intervals[name].append([percentile(values, p) for p in (0.025, 0.975)])
    answer = "inconclusive"
    direct, echo, common, _ = intervals["corrected"]
    if intervals["raw"][2][0] > 0:
        if common[0] > 0.50 and direct[0] > 0 and echo[0] > 0:
            answer = "remaining shared slope"
        elif all(low >= -0.50 and high <= 0.50 for low, high in (direct, echo)):
            answer = "simple spreading compatible"
    return {**report, "intervals": intervals, "decision": answer}


def score():
    tracks, rejected = joined()
    parts, primary_exclusions = components(tracks)
    result = {
        "join_exclusions": dict(rejected),
        "primary_exclusions": dict(primary_exclusions),
        "primary": quantify(parts),
        "iso_week": quantify(parts, week=True),
    }
    for label, kwargs in (
        ("stronger_geometry", {"min_sum": 0.40}),
        ("cylindrical", {"coefficient": 10}),
        ("minus_one_degree", {"offset": -1}),
        ("plus_one_degree", {"offset": 1}),
    ):
        alternative, _ = components(tracks, **kwargs)
        result[label] = quantify(alternative)
    result["without_blake"] = quantify([p for p in parts if not p[0].startswith("BL")])
    by_date = grouped(parts, week=False)
    if by_date:
        max_day = max(by_date, key=lambda day: by_date[day][0])
        result["max_leverage_date"] = max_day.date().isoformat()
        result["without_max_leverage_date"] = quantify([p for p in parts if p[1] != max_day])
    return result


if __name__ == "__main__":
    print(json.dumps(score(), indent=2, sort_keys=True))
