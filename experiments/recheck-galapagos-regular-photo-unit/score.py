"""Replay the registered Regular/1987 matched-donor comparison."""

import csv
import hashlib
import json
import subprocess
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from math import sqrt
from statistics import mean


BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
SOURCE = "experiments/galapagos-ocean"
DIGESTS = {
    "data/codas.csv": "503c982ccb7ee25097d26415f39f8c3d7edb9f255d3a73b0a2308d2b3b7d2709",
    "data/pairs.csv": "73bab2daf8c91be2c163a2bd0af3593bf69ea2812aeb9fc574978cca6d918774",
    "context/social_pairs.csv": "29ed7161e8d2d01a5d934029cb82e8e9b14a3945c0af6037ec75ec1d342e3d01",
}
BINS = [str(k) for k in range(2, 10)] + ["10plus"]
PAIR_COLUMNS = ("year", "clan", "date_a", "date_b")
TOLERANCE = 1e-12


def table(filename, columns):
    raw = subprocess.check_output(["git", "show", f"{BASE}:{SOURCE}/{filename}"])
    if hashlib.sha256(raw).hexdigest() != DIGESTS[filename]:
        raise ValueError(f"Digest mismatch in {filename}")
    indexed = {}
    for row in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        key = tuple(row[column] for column in columns)
        if key in indexed:
            raise ValueError(f"Duplicate key {key} in {filename}")
        indexed[key] = row
    return indexed


def load():
    geometry = table("data/pairs.csv", PAIR_COLUMNS)
    social = table("context/social_pairs.csv", PAIR_COLUMNS)
    if geometry.keys() != social.keys():
        raise ValueError("Pair and photo keys disagree")
    summaries = table("data/codas.csv", ("date", "clan"))
    candidates = defaultdict(lambda: ([], []))
    profiles = {}
    counts = Counter()
    for key, pair in geometry.items():
        year, clan, earlier, target = key
        if (year, clan) != ("1987", "REG"):
            continue
        age = (date.fromisoformat(target) - date.fromisoformat(earlier)).days
        distance = Decimal(pair["km"])
        if age <= 0 or age != int(pair["days"]) or not distance.is_finite() or distance < 0:
            raise ValueError(f"Invalid time or distance for {key}")
        for day in (earlier, target):
            if day in profiles:
                continue
            row = summaries[(day, clan)]
            counts_by_length = [int(row[f"n{k}"]) for k in BINS]
            unique_by_length = [int(row[f"unique{k}"]) for k in BINS]
            if (
                sum(counts_by_length) != int(row["n"])
                or not sum(unique_by_length)
                or any(not 0 <= unique <= total for unique, total in zip(unique_by_length, counts_by_length))
            ):
                raise ValueError(f"Invalid histogram on {day}")
            profiles[day] = (counts_by_length, unique_by_length)
        flags = social[key]
        photo, unit, shared, sparse = (
            flags[k] for k in ("both_photo", "both_unit", "shared_unit", "either_lt3_photos")
        )
        if photo not in {"0", "1"} or unit not in {"0", "1"}:
            raise ValueError(f"Invalid coverage flags for {key}")
        if unit == "0":
            if shared or sparse:
                raise ValueError(f"Labels given without coverage for {key}")
            counts["unknown"] += 1
            continue
        if photo != "1" or shared not in {"0", "1"} or sparse not in {"0", "1"}:
            raise ValueError(f"Invalid photo-ID coverage for {key}")
        counts["shared" if shared == "1" else "disjoint"] += 1
        candidates[target][int(shared)].append((earlier, age, distance, sparse == "1"))
    return profiles, candidates, counts


def error(a, b):
    a_total, b_total = sum(a), sum(b)
    return 0.5 * sum((sqrt(x / a_total) - sqrt(y / b_total)) ** 2 for x, y in zip(a, b))


def assess(profiles, candidates, *, omit=None, calipers=True, full_photo=False, unique=False):
    targets = []
    for day in sorted(profiles.keys() - {omit}):
        disjoint, shared = candidates.get(day, ([], []))
        eligible = [
            [donor for donor in group if donor[0] != omit and not (full_photo and donor[3])]
            for group in (shared, disjoint)
        ]
        ranked = []
        for s_day, s_age, s_km, _ in eligible[0]:
            for d_day, d_age, d_km, _ in eligible[1]:
                age_gap, km_gap = abs(s_age - d_age), abs(s_km - d_km)
                if not calipers or (age_gap <= 7 and km_gap <= 25):
                    ranked.append((age_gap, km_gap, s_age + d_age, s_day, d_day))
        record = {
            "target": day,
            "shared_options": len(eligible[0]),
            "disjoint_options": len(eligible[1]),
            "matched_pairs": len(ranked),
        }
        if ranked:
            _, _, _, shared_day, disjoint_day = min(ranked)
            target_profile = profiles[day][unique]
            shared_error = error(target_profile, profiles[shared_day][unique])
            disjoint_error = error(target_profile, profiles[disjoint_day][unique])
            record.update(
                shared_day=shared_day,
                disjoint_day=disjoint_day,
                shared_error=shared_error,
                disjoint_error=disjoint_error,
                gain=disjoint_error - shared_error,
            )
        else:
            record["abstain"] = "no both-state earlier donors" if not all(eligible) else "outside calipers"
        targets.append(record)
    scored = [case for case in targets if "gain" in case]
    n_shared = len({case["shared_day"] for case in scored})
    n_disjoint = len({case["disjoint_day"] for case in scored})
    return {
        "targets": targets,
        "scored": len(scored),
        "shared_donors": n_shared,
        "disjoint_donors": n_disjoint,
        "eligible": len(scored) >= 3 and n_shared >= 2 and n_disjoint >= 2,
        "shared_error": mean(case["shared_error"] for case in scored) if scored else None,
        "disjoint_error": mean(case["disjoint_error"] for case in scored) if scored else None,
        "gain": mean(case["gain"] for case in scored) if scored else None,
        "wins": sum(case["gain"] > TOLERANCE for case in scored),
        "ties": sum(abs(case["gain"]) <= TOLERANCE for case in scored),
        "losses": sum(case["gain"] < -TOLERANCE for case in scored),
    }


def main():
    profiles, candidates, counts = load()
    primary = assess(profiles, candidates)
    deletions = {day: assess(profiles, candidates, omit=day) for day in sorted(profiles)}
    if not primary["eligible"]:
        verdict = "COVERAGE_AUDIT"
    elif primary["gain"] <= TOLERANCE:
        verdict = "MISS"
    elif all(panel["eligible"] and panel["gain"] > TOLERANCE for panel in deletions.values()):
        verdict = "CANDIDATE_ADVANTAGE"
    else:
        verdict = "ROBUSTNESS_UNRESOLVED"
    print(json.dumps({
        "source_pairs": dict(counts),
        "primary": primary,
        "deletions": deletions,
        "no_calipers": assess(profiles, candidates, calipers=False),
        "full_photo": assess(profiles, candidates, full_photo=True),
        "unique": assess(profiles, candidates, unique=True),
        "verdict": verdict,
    }, indent=2))


if __name__ == "__main__":
    main()
