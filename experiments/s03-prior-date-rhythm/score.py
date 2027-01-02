"""Chronological, equal-budget coda rhythm forecasts from S03."""

import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path
from statistics import mean, median

DIGEST = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
LENGTHS = (4, 5)


def rhythm(gaps):
    largest = max(gaps)
    if largest < Decimal("1.5") * median(gaps):
        return "even"
    positions = ["first", *["interior"] * (len(gaps) - 2), "last"]
    classes = {name for name, gap in zip(positions, gaps) if gap == largest}
    return classes.pop() if len(classes) == 1 else "tied"


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S03 version")
    raw = []
    counts = Counter()
    with path.open(newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            counts["rows"] += 1
            try:
                day = date.fromisoformat(row["date"].strip())
                number = int(row["codanum"])
                if day.year != 2023 or number < 0:
                    raise ValueError
            except ValueError:
                counts["date/id"] += 1
                continue
            raw.append((day, number, row))
    keys = Counter((day, number) for day, number, _ in raw)
    days = {day for day, _, _ in raw}
    calls = []
    for day, number, row in raw:
        if keys[day, number] > 1:
            counts["duplicate key"] += 1
            continue
        try:
            fields = [row[f"ICI{i}"].strip() for i in range(1, 26)]
            gaps = [Decimal(value) if value else None for value in fields]
            while gaps and (gaps[-1] is None or gaps[-1].is_finite() and gaps[-1] == 0):
                gaps.pop()
        except InvalidOperation:
            counts["invalid gap"] += 1
            continue
        if len(gaps) + 1 not in LENGTHS:
            counts["other length"] += 1
            continue
        if any(gap is None or not gap.is_finite() or gap < Decimal(".015") for gap in gaps):
            counts["invalid gap"] += 1
            continue
        calls.append((day, number, tuple(gaps), rhythm(gaps)))
    counts["eligible calls"] = len(calls)
    return sorted(days), sorted(calls), counts


def histograms(calls, *, binary=False, unique=False):
    result = defaultdict(Counter)
    seen = set()
    for day, _, gaps, label in calls:
        if unique and (day, gaps) in seen:
            continue
        seen.add((day, gaps))
        category = "dominant" if binary and label != "even" else label
        result[day, len(gaps) + 1][category] += 1
    return result


def expected_brier(source, target):
    n = source.total()
    k = target.total()
    shares = {label: count / n for label, count in source.items()}
    norm = sum(q * q + q * (1 - q) * (n - 3) / (3 * (n - 1)) for q in shares.values())
    return norm + 1 - 2 * sum(q * target[label] / k for label, q in shares.items())


def forecast(days, profiles, *, separation=2, omit=None):
    eligible = [
        day for day in days if day != omit
        and all(profiles[day, size].total() >= 3 for size in LENGTHS)
    ]
    scored = []
    for target in eligible:
        donors = tuple(day for day in eligible if (target - day).days >= separation)
        if len(donors) < 2:
            continue
        errors = [
            mean(expected_brier(profiles[donor, size], profiles[target, size]) for size in LENGTHS)
            for donor in donors
        ]
        support = tuple(profiles[target, size].total() for size in LENGTHS)
        scored.append((target, donors, support, errors[-1], mean(errors)))
    return scored


def panels(days, calls):
    main = histograms(calls)
    return {
        "primary": forecast(days, main),
        "binary": forecast(days, histograms(calls, binary=True)),
        "four days": forecast(days, main, separation=4),
        "unique": forecast(days, histograms(calls, unique=True)),
        **{f"omit {day}": forecast(days, main, omit=day) for day in days},
    }


def summarize(rows):
    latest = len({donors[-1] for _, donors, *_ in rows})
    n = sum(sum(support) for _, _, support, _, _ in rows)
    recent = mean(row[-2] for row in rows) if rows else float("nan")
    reference = mean(row[-1] for row in rows) if rows else float("nan")
    return len(rows), latest, n, recent, reference, reference - recent


def verdict(results):
    n, donors, _, _, _, gain = results["primary"]
    if n < 8 or donors < 4:
        return "INSUFFICIENT_PRIMARY_SUPPORT"
    if gain < .02:
        return "MISSED_GAIN_THRESHOLD"
    if results["binary"][-1] <= 0:
        return "CONTINUITY_UNRESOLVED"
    for name, (n, donors, _, _, _, gain) in results.items():
        if name.startswith("omit ") and (n < 6 or donors < 3 or gain <= 0):
            return "CONTINUITY_UNRESOLVED"
        if name in ("four days", "unique") and (n < 6 or gain <= 0):
            return "CONTINUITY_UNRESOLVED"
    return "SUPPORTED_ON_REUSED_DATES"


def main(path):
    days, calls, counts = load(path)
    print("Inventory", f"dates={len(days)}", dict(sorted(counts.items())))
    data = panels(days, calls)
    results = {name: summarize(rows) for name, rows in data.items()}
    for name, (n, donors, calls, recent, reference, gain) in results.items():
        print(f"{name}: targets={n} latest_donors={donors} calls={calls} "
              f"latest={recent:.8f} reference={reference:.8f} gain={gain:+.8f}")
    scored = {row[0]: row[1:] for row in data["primary"]}
    for day in days:
        if day not in scored:
            print(day, "abstains")
            continue
        donors, support, recent, reference = scored[day]
        print(f"{day} latest={donors[-1]} donors={len(donors)} n4={support[0]} "
              f"n5={support[1]} gain={reference-recent:+.8f}")
    print("Verdict", verdict(results))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
