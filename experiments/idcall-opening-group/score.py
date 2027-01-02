"""Score earlier-day group and regional histories on the same target calls."""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

SHA = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
MANIFEST = "1fc15e36fc683da81ee187a99e687a0a0255f3c6"
BAL_REPEATS = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039)}


def inputs(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Expected S19 IDcallR v2")
    manifest = subprocess.check_output(["git", "cat-file", "blob", MANIFEST])
    if hashlib.sha1(f"blob {len(manifest)}\0".encode() + manifest).hexdigest() != MANIFEST:
        raise ValueError("Wrong public component manifest")
    with io.StringIO(manifest.decode(), newline="") as stream:
        rows = csv.DictReader(stream, delimiter="\t")
        blocks = {}
        expected = Counter()
        for row in rows:
            if row["split"] not in {"train", "test"}:
                continue
            area = row["area"]
            block = area, row["component"]
            expected[block] = int(row["fours"])
            for date in row["four_dates"].split(","):
                if (area, date) in blocks:
                    raise ValueError("Date in more than one manifest component")
                blocks[area, date] = block
    return raw, manifest, blocks, expected


def read(raw, blocks, expected):
    seen, groups, unique = set(), {}, {}
    counts, repeats = Counter(), Counter()
    with io.StringIO(raw.decode("utf-8-sig"), newline="") as stream:
        for row in csv.DictReader(stream):
            area = row["recloc"]
            if row["nclicks"] != "4" or area not in {"CAR", "BAL"}:
                continue
            day = datetime.strptime(row["date"], "%m/%d/%Y").date()
            if (area, day.isoformat()) not in blocks or area == "CAR" and 2014 <= day.year <= 2016:
                continue
            block = blocks[area, day.isoformat()]
            match = re.fullmatch(r"(DSWP|EJ|WAT)?([0-9]+)", row["codanum"])
            if match is None or int(match[2]) <= 0:
                raise ValueError("Invalid selected coda ID")
            key = int(match[2]), match[1] or ""
            gaps = tuple(F(row[f"ICI{i}"]) for i in range(1, 4))
            group = row["grpvar"].strip()
            if not group or (area, key) in seen or min(gaps) <= 0:
                raise ValueError("Invalid selected record")
            seen.add((area, key))
            if groups.setdefault((area, group), block) != block:
                raise ValueError("Recurring group crosses components")
            counts[block] += 1
            if area == "BAL" and not key[1] and key[0] in BAL_REPEATS:
                repeats[area] += 1
                continue
            vector = (area, day, group, gaps)
            unique[vector] = min(unique.get(vector, key), key)

    if counts != expected:
        raise ValueError("Four-click intake differs from published manifest")
    records = []
    for (area, day, group, gaps), key in unique.items():
        span = sum(gaps)
        grid = all((gap * 1000).denominator == 1 for gap in gaps)
        sign = int(gaps[0] > gaps[1]) - int(gaps[0] < gaps[1])
        records.append((area, day, key, group, span, gaps[-1] / span, grid, sign))
    return sorted(records), repeats


def evidence(records, excluded=None, same_grid=False):
    pool = defaultdict(list)
    outcomes = {}
    for area, day, key, group, span, tail, grid, sign in records:
        if day == excluded:
            continue
        bins = [[], []]
        for donor_day, donor_key, donor_group, length, share, on_grid, orient in pool[area, day.year]:
            if donor_day >= day or same_grid and grid != on_grid:
                continue
            span_ratio = max(length, span) / min(length, span)
            tail_diff = abs(share - tail)
            if span_ratio <= F(6, 5) and tail_diff <= F(1, 10):
                bins[group != donor_group].append(
                    (span_ratio - 1 + tail_diff, -donor_day.toordinal(), donor_key, orient)
                )
        quotas = tuple(len(items) for items in bins)
        picked = tuple(sorted(items)[:3] for items in bins)
        votes = tuple((sum(d[-1] for d in arm) > 0) - (sum(d[-1] for d in arm) < 0)
                      for arm in picked)
        scores = tuple(1 if sign * vote == 0 else 2 * int(sign == vote) for vote in votes)
        outcomes[area, day, key] = (quotas, tuple(tuple(d[2] for d in arm) for arm in picked),
                                    sign, votes, scores if min(quotas) >= 3 else None)
        pool[area, day.year].append((day, key, group, span, tail, grid, sign))
    return outcomes


def summarize(answers, blocks):
    coverage = Counter()
    per_date = defaultdict(list)
    ties = Counter()
    for (area, day, _), (quotas, _, actual, guesses, scores) in answers.items():
        coverage[area, quotas[0] < 3, quotas[1] < 3] += 1
        if scores is not None:
            per_date[area, day].append(scores)
            ties["target"] += int(actual == 0)
            ties["same"] += int(guesses[0] == 0)
            ties["other"] += int(guesses[1] == 0)
    parts = defaultdict(list)
    for (area, day), scores in per_date.items():
        parts[blocks[area, day.isoformat()]].append(tuple(F(sum(arm), 2 * len(arm)) for arm in zip(*scores)))
    components = {k: tuple(map(mean, zip(*v))) for k, v in parts.items()}
    largest = Counter()
    for (_, day), scores in per_date.items():
        largest[day] += len(scores)
    dominant = min(largest, key=lambda date: (-largest[date], date)) if largest else None
    return coverage, per_date, ties, components, dominant


def show(label, result):
    coverage, dates, ties, components, dominant = result
    print(f"{label}: {sum(map(len, dates.values()))} eligible / {sum(coverage.values())} calls, "
          f"{len(dates)} area-dates, {len(components)} components")
    for area in ("BAL", "CAR"):
        cells = [coverage[area, same, other] for same, other in
                 [(False, False), (True, False), (False, True), (True, True)]]
        eligible = [v for k, v in components.items() if k[0] == area]
        print(f"{area}: {cells} [eligible, same short, other short, both short]; "
              f"{len(eligible)} components; scores {percentages(eligible)}")
    keys = sorted(components)
    values = [components[k] for k in keys]
    print(f"Scores (same vs other): {percentages(values)}. Ties: {dict(ties)}")
    if len(values) > 1:
        deletions = [mean(a - b for j, (a, b) in enumerate(values) if j != k)
                     for k in range(len(values))]
        for (area, start), points in zip(keys, deletions):
            print(f"Omit {area} {start}: {points * 100.0:+.4f} points")
        gain = mean(a - b for a, b in values)
        passes = len(values) >= 6 and gain >= F(1, 20) and min(deletions) > 0
        print(f"Gain {gain * 100.0:+.4f} points; component deletion range "
              f"{min(deletions) * 100.0:+.4f} to {max(deletions) * 100.0:+.4f}; "
              f"gate: {'coverage only' if len(values) < 6 else 'passes' if passes else 'misses'}")
    if dominant:
        print(f"Largest target calendar date: {dominant}")


def percentages(rows):
    if not rows:
        return "no eligible calls"
    return " vs ".join(f"{mean(values) * 100.0:.4f}%" for values in zip(*rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    raw, _, blocks, expected = inputs(args.input)
    records, repeats = read(raw, blocks, expected)
    primary = evidence(records)
    full = summarize(primary, blocks)
    print(f"Manifest intake: {sum(expected.values())}; known BAL repeats removed: {sum(repeats.values())}; "
          f"within-cell equal vectors removed: {sum(expected.values()) - sum(repeats.values()) - len(records)}")
    show("Primary", full)
    if full[-1] is not None:
        show("Largest date removed", summarize(evidence(records, excluded=full[-1]), blocks))
    show("Same grid", summarize(evidence(records, same_grid=True), blocks))
    if args.private_cases:
        args.private_cases.write_text(json.dumps([
            [area, day.isoformat(), key, record] for (area, day, key), record in primary.items()
        ], indent=2) + "\n", encoding="utf-8")
