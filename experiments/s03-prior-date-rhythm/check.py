"""Independently match dates and enumerate possible three-coda samples."""

import csv
import runpy
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations_with_replacement
from math import comb, isclose, isnan, prod
from pathlib import Path
from statistics import mean


def read(path):
    digest = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected S03 version")
    groups = defaultdict(list)
    counts = Counter()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            counts["rows"] += 1
            try:
                day = date.fromisoformat(row["date"].strip())
                number = int(row["codanum"])
            except ValueError:
                counts["date/id"] += 1
                continue
            if day.year == 2023 and number >= 0:
                groups[day, number].append(row)
            else:
                counts["date/id"] += 1

    calls = defaultdict(list)
    dates = sorted({key[0] for key in groups})
    for (day, number), group in sorted(groups.items()):
        if len(group) != 1:
            counts["duplicate key"] += len(group)
            continue
        try:
            gaps = {
                i: Decimal(group[0][f"ICI{i}"].strip() or "0")
                for i in range(1, 26)
            }
        except InvalidOperation:
            counts["invalid gap"] += 1
            continue
        end = max((i for i, value in gaps.items() if not value.is_finite() or value != 0), default=0)
        if end not in (3, 4):
            counts["other length"] += 1
            continue
        values = tuple(gaps[i] for i in range(1, end + 1))
        if not all(value.is_finite() and value >= Decimal("0.015") for value in values):
            counts["invalid gap"] += 1
            continue
        ordered = sorted(map(Fraction, values))
        middle = (ordered[(end - 1) // 2] + ordered[end // 2]) / 2
        biggest = ordered[-1]
        owners = {
            "first" if index == 0 else "last" if index == end - 1 else "interior"
            for index, value in enumerate(values) if Fraction(value) == biggest
        }
        label = "even" if 2 * biggest < 3 * middle else next(iter(owners)) if len(owners) == 1 else "tied"
        calls[day, end + 1].append((values, label))
        counts["eligible calls"] += 1
    return dates, calls, counts


def count_patterns(source):
    total = comb(source.total(), 3)
    for draw in combinations_with_replacement(sorted(source), 3):
        selected = Counter(draw)
        ways = prod(comb(source[label], n) for label, n in selected.items())
        if ways:
            yield selected, Fraction(ways, total)


def loss(source, target):
    result = Fraction(0)
    for sample, probability in count_patterns(source):
        for label, count in target.items():
            categories = set(sample) | {label}
            brier = sum(Fraction(sample[category] - 3 * (category == label), 3) ** 2
                        for category in categories)
            result += probability * Fraction(count, target.total()) * brier
    return result


def check_panel(dates, calls, *, binary=False, unique=False, separation=2, omit=None, cache):
    profiles = {}
    for day in dates:
        if day == omit:
            continue
        for length in (4, 5):
            # Identical vectors have an identical rhythm class under this rule.
            rows = set(calls[day, length]) if unique else calls[day, length]
            profiles[day, length] = Counter(
                "dominant" if binary and label != "even" else label for _, label in rows
            )
    eligible = [day for day in dates if min(profiles.get((day, length), Counter()).total()
                                            for length in (4, 5)) >= 3]
    result = []
    for target in eligible:
        cutoff = target - timedelta(days=separation)
        donors = tuple(source for source in eligible if source <= cutoff)
        if len(donors) < 2:
            continue
        errors = {}
        for source in donors:
            key = (binary, unique, source, target)
            if key not in cache:
                cache[key] = mean(loss(profiles[source, length], profiles[target, length])
                                  for length in (4, 5))
            errors[source] = cache[key]
        support = tuple(profiles[target, length].total() for length in (4, 5))
        result.append((target, donors, support, errors[max(donors)], mean(errors.values())))
    return result


def main(path):
    dates, calls, inventory = read(path)
    cache = {}
    panels = {"primary": {}, "binary": {"binary": True}, "four days": {"separation": 4},
              "unique": {"unique": True}, **{f"omit {day}": {"omit": day} for day in dates}}
    checked = {name: check_panel(dates, calls, cache=cache, **options)
               for name, options in panels.items()}

    # Load the scorer only after calculating the independent comparisons.
    score = runpy.run_path(str(Path(__file__).with_name("score.py")))
    score_dates, marks, score_inventory = score["load"](path)
    if dates != score_dates or inventory != score_inventory:
        raise AssertionError("Input inventories differ")
    actual = score["panels"](score_dates, marks)
    discrepancies = []
    panel_gains = {}
    for name, rows in checked.items():
        if len(rows) != len(actual[name]):
            raise AssertionError(f"Different target count in {name}")
        for expected, observed in zip(rows, actual[name]):
            if expected[:3] != observed[:3]:
                raise AssertionError(f"Different target or donor support in {name}")
            discrepancies.extend(abs(float(a) - b) for a, b in zip(expected[3:], observed[3:]))
        recent = mean(row[3] for row in rows) if rows else float("nan")
        reference = mean(row[4] for row in rows) if rows else float("nan")
        support = sum(sum(row[2]) for row in rows)
        summary = (len(rows), len({row[1][-1] for row in rows}), support,
                   float(recent), float(reference), float(reference - recent))
        got = score["summarize"](actual[name])
        if summary[:3] != got[:3] or any(
            not ((isnan(a) and isnan(b)) or isclose(a, b, rel_tol=0, abs_tol=1e-12))
            for a, b in zip(summary[3:], got[3:])
        ):
            raise AssertionError(f"Different aggregate in {name}")
        panel_gains[name] = summary
    max_diff = max(discrepancies, default=0.0)
    if max_diff > 1e-12:
        raise AssertionError("Unexpected loss difference")
    primary_n, primary_donors, _, _, _, primary_gain = panel_gains["primary"]
    if primary_n < 8 or primary_donors < 4:
        verdict = "INSUFFICIENT_PRIMARY_SUPPORT"
    elif primary_gain < .02:
        verdict = "MISSED_GAIN_THRESHOLD"
    else:
        checks = [panel_gains["binary"][-1] > 0]
        for name, (n, donors, _, _, _, gain) in panel_gains.items():
            if name.startswith("omit "):
                checks.append(n >= 6 and donors >= 3 and gain > 0)
            elif name in ("four days", "unique"):
                checks.append(n >= 6 and gain > 0)
        verdict = "SUPPORTED_ON_REUSED_DATES" if all(checks) else "CONTINUITY_UNRESOLVED"
    actual_verdict = score["verdict"]({name: score["summarize"](rows) for name, rows in actual.items()})
    if verdict != actual_verdict:
        raise AssertionError("Verdicts differ")
    print(f"CHECK_PASS panels={len(panels)} targets={primary_n} max_diff={max_diff:.3g} {verdict}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
