"""Recount through exact distance differences and Hellinger affinity."""

import csv
import io
import json
import subprocess
import sys
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum, isclose, sqrt
from pathlib import Path


INPUT_ROOT = "b03d103cabc09ad190b9404eef9f31bd250adbb5:experiments/galapagos-ocean/"


def read(source, digest):
    original = subprocess.run(["git", "show", INPUT_ROOT + source], check=True, capture_output=True).stdout
    if sha256(original).hexdigest() != digest:
        raise ValueError(f"Unexpected input version: {source}")
    return list(csv.DictReader(io.StringIO(original.decode("utf-8-sig"))))


def index_pairs(rows):
    return {(row["year"], row["clan"], row["date_a"], row["date_b"]): row for row in rows}


def earlier_opportunities(dates, geometry, photo, target, photo_screen):
    for candidate in dates:
        if candidate >= target:
            break
        key = ("1987", "REG", candidate, target)
        if key not in geometry:
            continue
        flags = photo[key]
        if flags["both_photo"] != "1" or flags["both_unit"] != "1":
            continue
        if photo_screen and flags["either_lt3_photos"] != "0":
            continue
        row = geometry[key]
        age = (date.fromisoformat(target) - date.fromisoformat(candidate)).days
        if age != int(row["days"]):
            raise ValueError(f"Incorrect age in {key}")
        yield candidate, int(flags["shared_unit"]), age, Fraction(row["km"])


def affinity_distance(left, right):
    return 1 - fsum(sqrt(a * b) for a, b in zip(left, right)) / sqrt(sum(left) * sum(right))


def recount(profiles, geometry, photo, *, drop=None, calipers=True, photo_screen=False):
    dates = sorted(profiles.keys() - {drop})
    records = []
    for target in dates:
        leads = list(earlier_opportunities(dates, geometry, photo, target, photo_screen))
        n_shared = sum(group for _, group, _, _ in leads)
        possible = []
        for first, second in combinations(leads, 2):
            if first[1] == second[1]:
                continue
            shared, disjoint = (first, second) if first[1] else (second, first)
            gap = abs(shared[2] - disjoint[2])
            distance = abs(shared[3] - disjoint[3])
            if not calipers or (gap <= 7 and distance <= 25):
                possible.append((gap, distance, shared[2] + disjoint[2], shared[0], disjoint[0]))
        case = {
            "target": target,
            "shared_options": n_shared,
            "disjoint_options": len(leads) - n_shared,
            "matched_pairs": len(possible),
        }
        if possible:
            _, _, _, shared, disjoint = sorted(possible)[0]
            a = affinity_distance(profiles[target], profiles[shared])
            b = affinity_distance(profiles[target], profiles[disjoint])
            case.update(shared_day=shared, disjoint_day=disjoint, shared_error=a, disjoint_error=b, gain=b-a)
        else:
            case["abstain"] = (
                "outside calipers" if 0 < n_shared < len(leads) else "no both-state earlier donors"
            )
        records.append(case)
    selected = [case for case in records if "gain" in case]
    supports = {arm: len({case[f"{arm}_day"] for case in selected}) for arm in ("shared", "disjoint")}
    return {
        "targets": records,
        "scored": len(selected),
        "shared_donors": supports["shared"],
        "disjoint_donors": supports["disjoint"],
        "eligible": len(selected) >= 3 and min(supports.values()) >= 2,
        **{
            field: fsum(case[field] for case in selected) / len(selected) if selected else None
            for field in ("shared_error", "disjoint_error", "gain")
        },
        "wins": sum(case["gain"] > 1e-12 for case in selected),
        "losses": sum(case["gain"] < -1e-12 for case in selected),
        "ties": sum(abs(case["gain"]) <= 1e-12 for case in selected),
    }


def compare(expected, actual, field):
    if isinstance(expected, float):
        if not isinstance(actual, float) or not isclose(expected, actual, rel_tol=0, abs_tol=1e-12):
            raise ValueError(f"Divergent score at {field}: {expected} versus {actual}")
    elif isinstance(expected, dict) and isinstance(actual, dict) and expected.keys() == actual.keys():
        for name, value in expected.items():
            compare(value, actual[name], f"{field}.{name}")
    elif isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for number, (left, right) in enumerate(zip(expected, actual)):
            compare(left, right, f"{field}[{number}]")
    elif expected != actual:
        raise ValueError(f"Divergent result at {field}: {expected} versus {actual}")


def main():
    geometry_rows = read("data/pairs.csv", "73bab2daf8c91be2c163a2bd0af3593bf69ea2812aeb9fc574978cca6d918774")
    flag_rows = read("context/social_pairs.csv", "29ed7161e8d2d01a5d934029cb82e8e9b14a3945c0af6037ec75ec1d342e3d01")
    histogram_rows = read("data/codas.csv", "503c982ccb7ee25097d26415f39f8c3d7edb9f255d3a73b0a2308d2b3b7d2709")
    geometry, photo = index_pairs(geometry_rows), index_pairs(flag_rows)
    if len(geometry) != len(geometry_rows) or len(photo) != len(flag_rows) or geometry.keys() != photo.keys():
        raise ValueError("Pair and photo key validation failed")
    target_keys = [key for key in geometry if key[:2] == ("1987", "REG")]
    dates = {day for key in target_keys for day in key[2:]}
    summaries = [row for row in histogram_rows if row["clan"] == "REG" and row["date"] in dates]
    bins = ("2", "3", "4", "5", "6", "7", "8", "9", "10plus")
    raw = {row["date"]: tuple(int(row["n" + length]) for length in bins) for row in summaries}
    unique = {row["date"]: tuple(int(row["unique" + length]) for length in bins) for row in summaries}
    if len(summaries) != len(dates) or raw.keys() != dates:
        raise ValueError("Histogram keys disagree")
    for row in summaries:
        day = row["date"]
        if sum(raw[day]) != int(row["n"]) or not all(0 <= u <= n for u, n in zip(unique[day], raw[day])):
            raise ValueError(f"Invalid counts on {day}")
    primary = recount(raw, geometry, photo)
    deletions = {day: recount(raw, geometry, photo, drop=day) for day in sorted(dates)}
    if not primary["eligible"]:
        verdict = "COVERAGE_AUDIT"
    elif primary["gain"] <= 1e-12:
        verdict = "MISS"
    elif any(not panel["eligible"] or panel["gain"] <= 1e-12 for panel in deletions.values()):
        verdict = "ROBUSTNESS_UNRESOLVED"
    else:
        verdict = "CANDIDATE_ADVANTAGE"
    flag_counts = {
        label: sum(
            photo[key]["shared_unit"] == value for key in target_keys
        )
        for label, value in (("shared", "1"), ("disjoint", "0"), ("unknown", ""))
    }
    expected = {
        "source_pairs": {label: count for label, count in flag_counts.items() if count},
        "primary": primary,
        "deletions": deletions,
        "no_calipers": recount(raw, geometry, photo, calipers=False),
        "full_photo": recount(raw, geometry, photo, photo_screen=True),
        "unique": recount(unique, geometry, photo),
        "verdict": verdict,
    }
    scorer = Path(__file__).with_name("score.py")
    actual = json.loads(subprocess.check_output([sys.executable, "-I", str(scorer)]))
    compare(expected, actual, "result")
    print(
        f"INDEPENDENT CHECK PASS: {len(dates)} dates, {primary['scored']} targets, "
        f"{len(deletions)} deletions, {verdict}"
    )


if __name__ == "__main__":
    main()
