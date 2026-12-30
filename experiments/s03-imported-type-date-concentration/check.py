"""Independent replay using explicit pairs and exact gap comparisons."""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import file_digest
from itertools import combinations, product
from random import Random

S03 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
S02 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}


def rows(path, digest):
    with open(path, "rb") as file:
        if file_digest(file, "sha256").hexdigest() != digest:
            raise ValueError("Input checksum mismatch")
    with open(path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            yield {key: value.strip() for key, value in row.items()}


def normalize(gaps):
    logs = tuple(math.log(gap) for gap in gaps)
    center = math.fsum(logs) / 4
    return tuple(log - center for log in logs)


def historical(path, omit_years):
    bins = defaultdict(list)
    for row in rows(path, S02):
        label = row["coda_type"].removesuffix(".0")
        if (
            row["loc"] == "GAL" and row["nclicks"] in {"5", "5.0"}
            and row["year"] not in omit_years and label.upper() not in MISSING
            and row["date"].upper() not in MISSING
        ):
            gaps = [float(row[f"ICI{i}"] or "nan") for i in range(1, 5)]
            if all(math.isfinite(gap) and gap > 0.005 for gap in gaps):
                bins[label].append(normalize(gaps))
    return {
        label: tuple(math.fsum(column) / len(group) for column in zip(*group))
        for label, group in bins.items() if len(group) >= 10
    }


def observations(path):
    source = defaultdict(dict)
    visited = set()
    for row in rows(path, S03):
        day, key = row["date"], row["codanum"]
        if (
            len(day) != 8 or not day.isascii() or not day.isdecimal()
            or not key or (day, key) in visited or not "20230215" <= day <= "20230504"
        ):
            raise ValueError("Unexpected S03 key")
        datetime.strptime(day, "%Y%m%d")
        visited.add((day, key))
        times = [row[f"ICI{i}"] for i in range(1, 26)]
        if all(times[:4]) and not any(times[4:]):
            gaps = tuple(map(Decimal, times[:4]))
            if all(gap.is_finite() and gap >= Decimal("0.015") for gap in gaps):
                source[day][key] = gaps
    if len({day for day, _ in visited}) != 23:
        raise ValueError("Unexpected coverage")
    return {
        day: {
            key: normalize(gaps)
            for key, gaps in items.items()
            if not any(other != key and max(
                abs(x - y) for x, y in zip(gaps, comparison)
            ) <= Decimal("0.002") for other, comparison in items.items())
        }
        for day, items in source.items()
    }


def sample(source, library, prefix):
    profiles = {}
    for day, items in sorted(source.items()):
        if len(items) < 5:
            continue
        labels = []
        for key in Random(f"{prefix}:{day}").sample(sorted(items), 5):
            labels.append(min(
                (math.fsum((a - b) ** 2 for a, b in zip(items[key], centroid)), label)
                for label, centroid in library.items()
            )[1])
        profiles[day] = tuple(labels)
    return profiles


def recount(profiles):
    days = list(profiles)
    near = []
    far = []
    for left, right in combinations(days, 2):
        gap = (datetime.strptime(right, "%Y%m%d") - datetime.strptime(left, "%Y%m%d")).days
        if 1 <= gap <= 7:
            near.append((left, right))
        if gap >= 14:
            far.append((left, right))

    def pair_matches(pairs):
        return sum(x == y for x, y in pairs)

    total_within = sum(pair_matches(combinations(labels, 2)) for labels in profiles.values())
    pairs = {
        (left, right): pair_matches(product(profiles[left], profiles[right]))
        for left, right in product(days, repeat=2)
    }

    def sum_for(group, assignment):
        return sum(pairs[assignment[left], assignment[right]] for left, right in group)

    identity = dict(zip(days, days))
    nscore = sum_for(near, identity)
    fscore = sum_for(far, identity)
    nbase, fbase = 25 * len(near), 25 * len(far)
    contrast = Fraction(nscore, nbase) - Fraction(fscore, fbase)
    reported = {}
    for day in days:
        kept_near = [pair for pair in near if day not in pair]
        kept_far = [pair for pair in far if day not in pair]
        if kept_near and kept_far:
            reported[day] = {
                "near_pairs_excluded": len(near) - len(kept_near),
                "far_pairs_excluded": len(far) - len(kept_far),
                "omission_contrast": float(
                    Fraction(sum_for(kept_near, identity), 25 * len(kept_near))
                    - Fraction(sum_for(kept_far, identity), 25 * len(kept_far))
                ),
            }
    sorted_labels = sorted(label for labels in profiles.values() for label in labels)
    exact_within_null = sum(math.comb(n, 2) for n in Counter(sorted_labels).values())
    exact_within_null = Fraction(exact_within_null, math.comb(len(sorted_labels), 2))
    within_rng, date_rng = Random(8302), Random(8303)
    wtail, dtail = 1, 1
    for _ in range(4999):
        draw = sorted_labels[:]
        within_rng.shuffle(draw)
        wtail += sum(
            pair_matches(combinations(draw[i:i+5], 2)) for i in range(0, len(draw), 5)
        ) >= total_within
        dates = days[:]
        date_rng.shuffle(dates)
        reassigned = dict(zip(days, dates))
        delta = Fraction(sum_for(near, reassigned), nbase) - Fraction(
            sum_for(far, reassigned), fbase
        )
        dtail += delta >= contrast

    return (
        (len(days), len(sorted_labels), total_within, nscore, fscore, nbase, fbase, wtail, dtail),
        exact_within_null,
        reported,
    )


def main(s03, s02, private_report=None):
    source = observations(s03)
    library = historical(s02, set())
    stable = historical(s02, {"1992", "1993"})
    if sum(map(len, source.values())) != 174 or len(library) != 14 or len(stable) != 14:
        raise ValueError("Eligibility or template recount disagrees")
    reports = {}
    for name, centroids, prefix, expected in (
        ("primary", library, 8301, (14, 70, 58, 248, 289, 775, 1500, 1, 105)),
        ("second_draw", library, 8304, (14, 70, 56, 233, 268, 775, 1500, 1, 91)),
        ("rounding", stable, 8301, (14, 70, 58, 248, 289, 775, 1500, 1, 105)),
    ):
        counts, exact_null, contributions = recount(sample(source, centroids, prefix))
        if counts != expected:
            raise ValueError(f"{name} replay mismatch: {counts}")
        print(f"{name}: {counts}; exact within-date null {float(exact_null):.6f}")
        reports[name] = contributions
    if private_report:
        with open(private_report, "w", encoding="utf-8", newline="\n") as file:
            json.dump(reports, file, indent=2)
            file.write("\n")
    print("INDEPENDENT CHECK PASS")


if __name__ == "__main__":
    main(*sys.argv[1:])
