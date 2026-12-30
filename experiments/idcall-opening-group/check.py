"""Independently reconstruct the intake, matching, votes and aggregate scores."""
import csv
import io
import runpy
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path


def reference(raw, manifest):
    dates = {}
    for line in manifest.decode().splitlines()[1:]:
        area, block, part, _, endpoints = line.split("\t")
        if part in ("train", "test"):
            dates.update({(area, date.fromisoformat(d)): (area, block) for d in endpoints.split(",")})
    sheet = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    columns = next(sheet)
    fields = [columns.index(c) for c in ("recloc", "date", "grpvar", "codanum", "nclicks", "ICI1", "ICI2", "ICI3")]
    first = {}
    for line in sheet:
        area, day, group, key, count, x, y, z = (line[i] for i in fields)
        if count != "4" or area not in ("CAR", "BAL"):
            continue
        month, day, year = map(int, day.split("/"))
        day = date(year, month, day)
        if (area, day) not in dates or area == "CAR" and 2014 <= year <= 2016:
            continue
        first_digit = next(i for i, ch in enumerate(key) if ch in "0123456789")
        suffix, prefix = int(key[first_digit:]), key[:first_digit]
        if suffix <= 0 or prefix not in ("", "DSWP", "EJ", "WAT"):
            raise ValueError("Invalid coda ID")
        key = suffix, prefix
        if area == "BAL" and not prefix and (135 <= suffix <= 148 or 1032 <= suffix <= 1038 or suffix in (278, 279, 1029, 1030)):
            continue
        signature = area, day, group.strip(), tuple(map(Fraction, (x, y, z)))
        if signature not in first or first[signature] > key:
            first[signature] = key
    return first, dates


def recount(rows, dates, omit=None, require_grid=False):
    years = defaultdict(list)
    for (area, day, group, gaps), key in rows.items():
        if day == omit:
            continue
        x, y, z = gaps
        span = x + y + z
        grid = all((gap * 1000) % 1 == 0 for gap in gaps)
        years[area, day.year].append((day, key, group, span, z, grid, (x > y) - (x < y)))

    tallies, record = defaultdict(list), {}
    for (area, _), calls in years.items():
        calls.sort(key=lambda row: (-row[0].toordinal(), row[1]))
        for day, key, group, span, tail, grid, orientation in calls:
            lists = [[], []]
            for peer_day, peer_key, peer_group, peer_span, peer_tail, peer_grid, peer_sign in calls:
                if peer_day >= day or require_grid and grid != peer_grid:
                    continue
                short, long = sorted((span, peer_span))
                cross = abs(span * peer_tail - peer_span * tail)
                product = span * peer_span
                if 5 * long <= 6 * short and 10 * cross <= product:
                    gap = (long - short) / short + cross / product
                    lists[int(group != peer_group)].append((gap, peer_key, peer_sign))
            for bank in lists:
                bank.sort(key=lambda row: row[0])  # Input order already breaks ties.
            count = tuple(len(bank) for bank in lists)
            donors = tuple(tuple(row[1] for row in bank[:3]) for bank in lists)
            decisions = []
            for bank in lists:
                total = sum(row[2] for row in bank[:3])
                decisions.append((total > 0) - (total < 0))
            points = None
            if all(n >= 3 for n in count):
                points = tuple({-1: 0, 0: 1, 1: 2}[orientation * decision] for decision in decisions)
                tallies[dates[area, day], day].append(points)
            record[area, day, key] = count, donors, orientation, tuple(decisions), points

    grouped = defaultdict(list)
    for (block, _), scores in tallies.items():
        grouped[block].append([Fraction(sum(arm), len(scores) * 2) for arm in zip(*scores)])
    components = {block: tuple(sum(arm) / len(days) for arm in zip(*days)) for block, days in grouped.items()}
    return record, components


def main(path):
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    raw, manifest, blocks, expected = scorer["inputs"](path)
    records, repeats = scorer["read"](raw, blocks, expected)
    header, *source_lines = raw.splitlines(keepends=True)
    reverse_raw = header + b"".join(line.rstrip(b"\r\n") + b"\n" for line in reversed(source_lines))
    if scorer["read"](reverse_raw, blocks, expected) != (records, repeats):
        raise RuntimeError("Intake changes when source rows are reversed")
    print("Reversed source rows reproduce the same ordered input")
    observed, dates = reference(raw, manifest)
    identities = {(area, day, key) for (area, day, _, _), key in observed.items()}
    for n, (area, day, key, *_rest) in enumerate(records, start=1):
        if (area, day, key) not in identities:
            raise RuntimeError(f"Different intake at record {n}")
    if len(observed) != len(records):
        raise RuntimeError("Different retained count")
    primary, components = recount(observed, dates)
    eligible = Counter()
    for (_, day, _), row in primary.items():
        if row[-1] is not None:
            eligible[day] += 1
    dominant = min(eligible, key=lambda d: (-eligible[d], d)) if eligible else None
    scenarios = [(None, False, primary, components)]
    if dominant is not None:
        scenarios.append((dominant, False, *recount(observed, dates, omit=dominant)))
    scenarios.append((None, True, *recount(observed, dates, require_grid=True)))
    for omit, grid, rows, by_component in scenarios:
        actual = scorer["evidence"](records, excluded=omit, same_grid=grid)
        summary = scorer["summarize"](actual, blocks)
        if actual != rows or summary[3] != by_component:
            raise RuntimeError(f"Different reconstruction (omit={omit}, grid={grid})")
    print(f"Independent check passed: {len(records)} calls, {sum(eligible.values())} eligible, "
          f"{len(components)} components, {len(scenarios)} comparisons")
    print(f"Manifest intake: {sum(expected.values())}; known BAL repeats removed: {sum(repeats.values())}; "
          f"within-cell equal vectors removed: {sum(expected.values()) - sum(repeats.values()) - len(records)}")
    for (omit, grid, rows, _) in scenarios:
        label = "Same grid" if grid else "Largest date removed" if omit else "Primary"
        scorer["show"](label, scorer["summarize"](rows, blocks))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
