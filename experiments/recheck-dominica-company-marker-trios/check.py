"""Reconstruct cases independently using openpyxl and intersections of photo days."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime, time, timedelta
from fractions import Fraction
import hashlib
from itertools import combinations
from pathlib import Path
import re
import sys

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report import Case, compare_private, execute


PHOTO_DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
GENE_DIGEST = "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1"


def records(filename, digest):
    path = Path(filename)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected data at {path}")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        if book.epoch != datetime(1899, 12, 30):
            raise ValueError("Expected the 1900 Excel calendar")
        yield from book.worksheets[0].values
    finally:
        book.close()


def text(item):
    return "" if item is None else str(item).strip()


def name(value):
    if isinstance(value, (int, float)) and value > 0 and int(value) == value:
        return int(value)
    label = text(value)
    return int(label) or None if re.fullmatch(r"[0-9]+", label) else None


def genotype_table(path):
    rows = records(path, GENE_DIGEST)
    headings = next(rows)
    if len(headings) != 41 or headings[0] != "ID#" or headings[2] != "Social Unit":
        raise ValueError("Unexpected genetic table schema")
    samples = defaultdict(list)
    for sample in rows:
        whale = name(sample[0])
        if whale:
            samples[whale].append(sample)
    result = {}
    for whale, rows in samples.items():
        labels = set(filter(None, (text(r[2]) for r in rows)))
        if len(labels) != 1:
            continue
        resolved = []
        for column in range(5, 41, 2):
            pairs = {tuple(sorted((text(r[column]), text(r[column + 1])))) for r in rows}
            valid = {pair for pair in pairs if not set(pair) & {"", "0"}}
            resolved.append(next(iter(valid)) if len(valid) == 1 else None)
        result[whale] = (labels.pop(), resolved)
    return result


def share(one, two):
    remaining = list(two)
    matches = 0
    for allele in one:
        if allele in remaining:
            remaining.remove(allele)
            matches += 1
    return matches


def shared_markers(a, b, c):
    scores = [(share(x, y), share(x, z)) for x, y, z in zip(a, b, c)
              if x and y and z]
    return len(scores), sum(b for b, _ in scores), sum(c for _, c in scores)


def seconds(clock):
    if isinstance(clock, time):
        result = clock.hour * 3600 + clock.minute * 60 + clock.second
        result += clock.microsecond >= 500000
    elif isinstance(clock, (int, float)) and 0 <= clock < 1:
        result = int(clock * 86400 + 0.5)
    elif isinstance(clock, str) and clock.strip() and 0 <= Fraction(clock.strip()) < 1:
        result = int(Fraction(clock.strip()) * 86400 + Fraction(1, 2))
    else:
        return None
    return result if result < 86400 else None


def photo_index(path):
    rows = records(path, PHOTO_DIGEST)
    header = next(rows)
    indices = [header.index(field) for field in ("Date", "TrueTime", "Cluster", "Organization", "Class", "IDN")]
    by_date = defaultdict(list)
    for row in rows:
        day, clock, key, team, flag, identifier = (row[col] for col in indices)
        if day is None:
            continue
        serial = Fraction(day)
        if serial.denominator == 1:
            by_date[(datetime(1899, 12, 30) + timedelta(days=int(serial))).date()].append(
                (seconds(clock), text(key), text(team), text(flag).upper()[:1], name(identifier)))

    teams = {}
    presence = defaultdict(set)
    qualified = defaultdict(set)
    photos = defaultdict(lambda: defaultdict(list))
    clusters = defaultdict(set)
    tallies = defaultdict(list)
    for day, rows in sorted(by_date.items()):
        allowed = "DAL" if 2005 <= day.year <= 2012 else "AU" if 2014 <= day.year <= 2016 else None
        if allowed is None or {team for _, _, team, _, _ in rows if team} != {allowed}:
            continue
        teams[day] = allowed
        times = defaultdict(list)
        for second, label, _, flag, whale in rows:
            if whale is not None:
                tallies[day.year, whale].append(flag)
            if label and second is not None:
                times[label].append((second, whale))
        for label, series in times.items():
            last = None
            part = 0
            for second, whale in sorted(series, key=lambda row: row[0]):
                if last is not None and second - last > 7200:
                    part += 1
                last = second
                if whale is not None:
                    photos[day][whale].append(second)
                    clusters[day, whale].add((label, part))
        for whale, occasions in photos[day].items():
            occasions.sort()
            presence[whale].add(day)
            flags = tallies[day.year, whale]
            if 2 * max(flags.count("C"), flags.count("M")) <= len(flags):
                qualified[whale].add(day)
    return teams, presence, qualified, photos, clusters


def compact(day, trio, photos):
    clocks = [photos[day][whale] for whale in trio]
    for possible_start in sorted(set().union(*clocks)):
        if all(bisect_right(series, possible_start + 3600) > bisect_left(series, possible_start)
               for series in clocks):
            return True
    return False


def find_cases(photo, genotypes, coverage_only):
    teams, presence, qualified, photos, clusters = photo
    funnel = Counter(retained_dates=len(teams), DAL_dates=sum(team == "DAL" for team in teams.values()),
                     AU_dates=sum(team == "AU" for team in teams.values()))
    units = defaultdict(list)
    for whale, (unit, _) in genotypes.items():
        units[unit].append(whale)
    cases = []
    for unit, whales in units.items():
        for trio in combinations(sorted(whales), 3):
            days = sorted(set.intersection(*(presence[whale] for whale in trio)))
            eligible = sorted(set.intersection(*(qualified[whale] for whale in trio)))
            if not eligible:
                continue
            for a in trio:
                b, c = (member for member in trio if member != a)
                loci, gb, gc = shared_markers(*(genotypes[whale][1] for whale in (a, b, c)))
                for index in eligible:
                    funnel["index_cases"] += 1
                    history = [d for d in eligible if d < index and teams[d] == teams[index]]
                    if len(history) < 3:
                        funnel["short_history"] += 1
                        continue
                    if loci < 12:
                        funnel["short_genetics"] += 1
                        continue
                    sb = sum(bool(clusters[d, a] & clusters[d, b]) for d in history)
                    sc = sum(bool(clusters[d, a] & clusters[d, c]) for d in history)
                    disagreement = (sb - sc) * (gb - gc)
                    kind = "opposed" if disagreement < 0 else "agree" if disagreement > 0 else "tie"
                    funnel[kind] += 1
                    target = next((d for d in days if 251 <= (d - index).days <= 800
                                   and teams[d] == teams[index]), None)
                    if target is None:
                        funnel[f"{kind}_no_return"] += 1
                        continue
                    funnel[f"{kind}_returned"] += 1
                    y = [None, None] if coverage_only else [
                        int(bool(clusters[target, a] & clusters[target, candidate])) for candidate in (b, c)]
                    cases.append(Case(index, target, unit, a, b, c, len(history), sb, sc, loci, gb, gc,
                                      y[0], y[1], compact(index, trio, photos) and compact(target, trio, photos)))
    return funnel, cases


def independent_forecasts(case):
    n, b, c = case.history, case.sb, case.sc
    common = Fraction(b + c + 2, 2 * n + 4)
    separate = [Fraction(count + 1, n + 2) for count in (b, c)]
    increment = Fraction(1 if case.gb > case.gc else -1 if case.gb < case.gc else 0, 10)
    shifted = [[float(min(1, max(0, p + offset))) for p, offset in zip(prob, (increment, -increment))]
               for prob in ((common, common), separate)]
    return [[float(common)] * 2, list(map(float, separate)), *shifted]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos")
    parser.add_argument("genetics")
    parser.add_argument("--compare-private-cases")
    parser.add_argument("--coverage-only", action="store_true")
    args = parser.parse_args()
    coverage, cases = find_cases(photo_index(args.photos), genotype_table(args.genetics),
                                 args.coverage_only)
    if args.compare_private_cases:
        compare_private(args.compare_private_cases, cases)
        print(f"Matched every row of the private case file ({len(cases)} cases).")
    execute(coverage, cases, coverage_only=args.coverage_only, forecasts=independent_forecasts)
