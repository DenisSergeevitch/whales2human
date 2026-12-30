"""Rebuild the published aggregates using exact ranks and interval arithmetic."""
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from random import Random
from statistics import fmean
import sys


def read(path):
    path = Path(path)
    assert sha256(path.read_bytes()).hexdigest() == (
        "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
    )
    copies = set(map(int, (
        "135 136 137 138 139 140 141 142 143 144 145 146 147 148 278 279 "
        "1029 1030 1032 1033 1034 1035 1036 1037 1038 2976 3090 3091 3092 3095 3096 5917 6101"
    ).split()))
    keep, counts = {}, Counter()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        source = sorted(csv.DictReader(handle), key=lambda r: int(r["codanum"]))
    assert len({int(r["codanum"]) for r in source}) == len(source)
    for row in source:
        if row["loc"] != "HEL":
            counts["area"] += 1
        elif row["codacontam"] != "clean":
            counts["flag"] += 1
        elif int(row["codanum"]) in copies:
            counts["documented_copy"] += 1
        else:
            try:
                count = int(row["nclicks"])
                day = date.fromisoformat(f"{int(row['year']):04d}-{int(row['month']):02d}-{int(row['day']):02d}")
                name = row["file"].strip()
                assert name
            except (ValueError, AssertionError):
                counts["metadata"] += 1
                continue
            if count not in range(4, 11):
                counts["count"] += 1
                continue
            try:
                vector = tuple(Fraction(row["ICI" + str(i)]) for i in range(1, count))
            except ValueError:
                counts["gaps"] += 1
                continue
            if min(vector) < Fraction(3, 200):
                counts["gaps"] += 1
            elif max(vector[0], vector[1]) >= Fraction(1, 20):
                counts["opening"] += 1
            elif (day, count, vector) in keep:
                counts["exact_copy"] += 1
            else:
                keep[day, count, vector] = name
    return keep, counts


def ranks(short, long):
    short, long = Counter(b / a for a, b in short), Counter(b / a for a, b in long)
    below = 0
    wins = ties = 0
    for ratio in sorted(short.keys() | long.keys()):
        wins += below * long[ratio]
        ties += short[ratio] * long[ratio]
        below += short[ratio]
    return [sum(short.values()) * sum(long.values()) - wins - ties, ties, wins]


def bounds(short, long):
    d = Fraction(1, 2000)
    result = [0, 0, 0]
    for a, b in long:
        for c, e in short:
            lower, upper = (b - d) / (a + d), (b + d) / (a - d)
            if lower > (e + d) / (c - d):
                result[2] += 1
            elif upper < (e - d) / (c + d):
                result[0] += 1
            else:
                result[1] += 1
    return result


def average(values):
    return sum(values) / len(values)


def recount(rows, offset, compare):
    bins = defaultdict(lambda: [[], []])
    for (day, count, vector), file in rows.items():
        a, b = vector[:2]
        bins[(day, file), (a + b - offset) // Fraction(1, 200)][int(count != 4)].append((a, b))
    per_file = defaultdict(list)
    short_n = long_n = 0
    all_pairs = [0, 0, 0]
    for (file, _), (short, long) in bins.items():
        if short and long:
            pairs = compare(short, long)
            per_file[file].append(Fraction(2 * pairs[2] + pairs[1], 2 * sum(pairs)))
            short_n += len(short)
            long_n += len(long)
            all_pairs = [a + b for a, b in zip(all_pairs, pairs)]
    per_date = defaultdict(list)
    for (day, _), local in per_file.items():
        per_date[day].append(average(local))
    return {
        "short": short_n, "long": long_n, "pairs_loss_tie_win": all_pairs,
        "bands": sum(map(len, per_file.values())), "files": len(per_file),
        "day_auc": [float(average(per_date[day])) for day in sorted(per_date)],
    }


def compare(published, checked):
    if isinstance(checked, dict):
        assert published.keys() == checked.keys()
        for key, val in checked.items():
            compare(published[key], val)
    elif isinstance(checked, list):
        assert len(published) == len(checked)
        for a, b in zip(published, checked):
            compare(a, b)
    elif isinstance(checked, float):
        assert isclose(published, checked, rel_tol=0, abs_tol=1e-12)
    else:
        assert published == checked


def check(path):
    published = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
    rows, exclusions = read(path)
    primary = recount(rows, 0, ranks)
    shifted = recount(rows, Fraction(1, 400), ranks)
    perturbed = recount(rows, 0, bounds)
    days = primary["day_auc"]
    estimate = fmean(days) if days else None
    rng = Random(268120261229)
    ci = []
    if days:
        simulations = sorted(fmean(rng.choice(days) for _ in days) for _ in range(10000))
        ci = [simulations[250], simulations[9749]]
    omitted = [fmean(x for j, x in enumerate(days) if j != i) for i in range(len(days))] if len(days) > 1 else []
    sens = [fmean(x["day_auc"]) if x["day_auc"] else None for x in (shifted, perturbed)]
    verdict = "Unresolved"
    enough = len(days) >= 8 and primary["short"] >= 30 and primary["long"] >= 30
    if enough and ci[1] < 0.55:
        verdict = "Useful effect failed"
    if enough and estimate >= 0.55 and ci[0] > 0.5 and all(
        x is not None and x > 0.5 for x in omitted + sens
    ):
        verdict = "Supported"
    compare(published, {
        "excluded": exclusions, "eligible_short": sum(key[1] == 4 for key in rows),
        "eligible_long": sum(key[1] > 4 for key in rows), "primary": primary, "shifted": shifted,
        "perturbed": perturbed, "auc": estimate, "interval": ci,
        "omissions": omitted, "sensitivity_auc": sens, "verdict": verdict,
    })
    print(f"Independent check: {primary['short']} four-click + {primary['long']} longer; "
          f"{len(days)} dates; AUC {estimate:.4f} vs 0.5000; {verdict}")


if __name__ == "__main__":
    assert ranks([(1, 1), (2, 2), (1, 3)], [(1, 1), (1, 2)]) == [2, 2, 2]
    assert bounds([(Fraction(1, 30), Fraction(1, 30))], [(Fraction(1, 30), Fraction(1, 29))]) == [0, 1, 0]
    check(sys.argv[1])
