"""Independent recount with openpyxl and intersections of per-whale rosters."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean

import openpyxl

PIN = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
LINK_YEARS = (2007, 2008, 2009, 2010, 2014, 2015)
WIN_POINTS = {"direct_win": Fraction(1), "target_tie": Fraction(1, 2), "indirect_win": Fraction(0)}


def positions(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Workbook hash differs")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    if book.sheetnames != ["Pix"] or book.epoch.year != 1899:
        raise ValueError("Unexpected workbook sheets or clock")
    records = book["Pix"].values
    names = next(records)
    columns = [names.index(field) for field in ("DateTime", "Encounter", "IDN", "Males")]
    by_id = defaultdict(set)
    for record in records:
        day, encounter, identity, males = [record[k] for k in columns]
        try:
            encounter, identity, males = map(float, (encounter, identity, males))
        except (ValueError, TypeError):
            continue
        if (
            isinstance(day, datetime) and 2005 <= day.year <= 2016 and
            encounter > 0 and encounter.is_integer() and identity > 0 and identity.is_integer() and males == 0
        ):
            by_id[int(identity)].add((day.date(), int(encounter)))
    book.close()
    return by_id


def make_months(by_id):
    rosters = defaultdict(list)
    for identity, views in by_id.items():
        for key in views:
            rosters[key].append(identity)
    months = defaultdict(list)
    for (day, _), roster in sorted(rosters.items()):
        months[day.year, day.month].append(frozenset(roster))
    return months


def invert(months):
    seen = defaultdict(set)
    for (year, month), entries in months.items():
        for index, roster in enumerate(entries):
            for identity in roster:
                seen[year, identity].add((month, index))
    return seen


def independent_reference(months, targets):
    chains = []
    for seed in (660001, 660002):
        rng = Random(seed)
        cards = {k: list(v) for k, v in months.items()}
        snapshot = {k: (tuple(len(r) for r in v), Counter(i for r in v for i in r)) for k, v in cards.items()}
        draws = defaultdict(list)
        for turn in range(64 + 4 * 128):
            for entries in cards.values():
                population = range(len(entries))
                if len(population) < 2:
                    continue
                for _ in population:
                    i, j = rng.sample(population, 2)
                    first, second = entries[i], entries[j]
                    exclusive = sorted((first - second) | (second - first))
                    rng.shuffle(exclusive)
                    common = first.intersection(second)
                    n = len(first - second)
                    entries[i], entries[j] = common.union(exclusive[:n]), common.union(exclusive[n:])
            if turn >= 64 and (turn - 63) % 4 == 0:
                if any((tuple(len(r) for r in v), Counter(i for r in v for i in r)) != snapshot[k]
                       for k, v in cards.items()):
                    raise ValueError("Reference changed a fixed margin")
                inverted = invert(cards)
                for t in targets:
                    year, a, b = t
                    draws[t].append(len(inverted[year, a].intersection(inverted[year, b])))
        chains.append(draws)
    return chains


def conditioned(by_id):
    months = make_months(by_id)
    annual = invert(months)
    pair_links = {}
    for year in LINK_YEARS:
        eligible = [i for i in sorted(by_id) if len(annual[year, i]) >= 3 and len(annual[year + 1, i]) >= 3]
        pair_links[year] = set(combinations(eligible, 2))
    targets = sorted({(yy, a, b) for y, pairs in pair_links.items() for yy in (y, y + 1) for a, b in pairs})
    chain_a, chain_b = independent_reference(months, targets)
    reference_gap, excess = {}, {}
    for year, a, b in targets:
        key = (year, a, b)
        null = chain_a[key] + chain_b[key]
        if Counter(null).most_common(1)[0][1] > 248:
            continue
        left, right = annual[year, a], annual[year, b]
        scale = Fraction(2, len(left) + len(right))
        excess[key] = scale * (len(left & right) - mean(map(Fraction, null)))
        reference_gap[key] = scale * abs(mean(map(Fraction, chain_a[key])) - mean(map(Fraction, chain_b[key])))
    coverage, kept = {}, {}
    for year, pairs in pair_links.items():
        support = {(a, b) for a, b in pairs if (year, a, b) in excess and (year + 1, a, b) in excess}
        whales = set().union(*support)
        used = len(support) >= 10 and len(whales) >= 8
        coverage[year] = dict(attendance_dyads=len(pairs), mobile_dyads=len(support), whales=len(whales), used=used)
        if used:
            kept[year] = support
    keys = {(test, a, b) for y, pairs in kept.items() for a, b in pairs for test in (y, y + 1)}
    gap = mean(reference_gap[k] for k in keys) if keys else None
    return kept, excess, coverage, gap


def nominations(by_id, links, excess, strict):
    rows = []
    for year, pairs in links.items():
        active = sorted({identity for edge in pairs for identity in edge})
        history = {i: {r for r in photos if r[0].year == year} for i, photos in by_id.items()}
        for trio in combinations(active, 3):
            for focal in trio:
                left, right = sorted(set(trio) - {focal})
                direct_keys = [tuple(sorted((focal, x))) for x in (left, right)]
                if any(key not in pairs for key in direct_keys):
                    continue
                keep = {}
                for identity in trio:
                    others = set().union(*(history[x] for x in trio if x != identity))
                    if strict:
                        bad_dates = {day for day, _ in others}
                        keep[identity] = {key for key in history[identity] if key[0] not in bad_dates}
                    else:
                        keep[identity] = history[identity] - others
                profiles = {
                    member: [len(keep[member] & history[x]) for x in by_id if x not in trio]
                    for member in trio
                }
                direct = indirect = target = ""
                if any(len(keep[i]) < 3 or sum(profiles[i]) == 0 for i in trio):
                    outcome = "profile_support"
                else:
                    norm = {i: sum(n ** 2 for n in profiles[i]) for i in trio}
                    similarities = {}
                    for candidate in (left, right):
                        dot = sum(a * b for a, b in zip(profiles[focal], profiles[candidate], strict=True))
                        similarities[candidate] = Fraction(dot ** 2, norm[focal] * norm[candidate])
                    values = [excess[year, *edge] for edge in direct_keys]
                    direct = pick(left, right, *values)
                    indirect = pick(left, right, similarities[left], similarities[right])
                    if not direct or not indirect:
                        tags = [kind for kind, choice in (("direct", direct), ("indirect", indirect)) if not choice]
                        outcome = (tags[0] if len(tags) == 1 else "both") + "_nomination_tie"
                    elif direct == indirect:
                        outcome = "agreement"
                    else:
                        first = excess[year + 1, *sorted((focal, left))]
                        second = excess[year + 1, *sorted((focal, right))]
                        target = pick(left, right, first, second)
                        outcome = "target_tie" if not target else "direct_win" if target == direct else "indirect_win"
                rows.append((year, focal, left, right, outcome, direct, indirect, target))
    return sorted(rows)


def pick(left, right, first, second):
    if first == second:
        return ""
    return left if first > second else right


def vote(rows):
    per_focal = defaultdict(list)
    for row in rows:
        per_focal[row[:2]].append(WIN_POINTS[row[4]])
    by_link = defaultdict(list)
    for (year, _), values in per_focal.items():
        by_link[year].append(mean(values))
    per_year = {year: mean(values) for year, values in by_link.items()}
    return per_year, mean(per_year.values()) if per_year else None


def rounded(value):
    return None if value is None else round(float(value), 9)


def range_scores(values):
    usable = [value for value in values if value is not None]
    return [rounded(min(usable)), rounded(max(usable))] if usable else None


def summaries(rows):
    kept = [row for row in rows if row[4] in WIN_POINTS]
    per_link, overall = vote(kept)
    metrics = dict(counts=dict(Counter(r[4] for r in rows)), direct=rounded(overall),
                   indirect=rounded(1 - overall) if overall is not None else None)
    years = {}
    for year in LINK_YEARS:
        counts = Counter(r[4] for r in rows if r[0] == year)
        counts.update(dict(focals=len({r[1] for r in kept if r[0] == year})))
        years[year] = dict(counts, direct=rounded(per_link.get(year)))
    metrics.update(years=years, verdict="insufficient_support")
    if not kept:
        return metrics
    by_year, by_whale, by_dyad = defaultdict(set), defaultdict(set), defaultdict(set)
    for position, (year, a, b, c, *_) in enumerate(kept):
        by_year[year].add(position)
        by_year[year + 1].add(position)
        for member in (a, b, c):
            by_whale[member].add(position)
        for x in (b, c):
            by_dyad[tuple(sorted((a, x)))].add(position)
    dominant = sorted(by_whale, key=lambda whale: (-len(by_whale[whale]), whale))[0]
    year_scores = [vote(row for i, row in enumerate(kept) if i not in cut)[1] for cut in by_year.values()]
    dyad_scores = [vote(row for i, row in enumerate(kept) if i not in cut)[1] for cut in by_dyad.values()]
    cut = by_whale[dominant]
    whale_score = vote(row for i, row in enumerate(kept) if i not in cut)[1]
    metrics.update(scored=len(kept), delete_year=range_scores(year_scores), delete_dyad=range_scores(dyad_scores),
                   delete_dominant=rounded(whale_score), dominant_case_count=len(cut),
                   calendar_years=len(by_year), unique_focal_dyads=len(by_dyad))
    if sum(info["focals"] >= 5 for info in years.values()) >= 4:
        band = year_scores + dyad_scores + [whale_score]
        if overall >= Fraction(".55") and None not in band and min(band) > Fraction(".5"):
            metrics["verdict"] = "direct_wins"
        elif overall <= Fraction(".45") and None not in band and max(band) < Fraction(".5"):
            metrics["verdict"] = "indirect_wins"
        else:
            metrics["verdict"] = "direction_unresolved"
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos", type=Path)
    parser.add_argument("--expect", type=Path, help="Check independently computed aggregate JSON")
    parser.add_argument("--cases", type=Path, help="Check every row in the primary replay's private case ledger")
    args = parser.parse_args()
    by_id = positions(args.photos)
    links, excess, coverage, gap = conditioned(by_id)
    report = dict(rosters=len(set().union(*by_id.values())), parent=coverage, reference_gap=rounded(gap))
    if gap is None or gap > Fraction("0.035") or len(links) < 4:
        report["verdict"] = "reference_inconclusive"
        if args.cases is not None:
            raise ValueError("No cases expected for an inconclusive reference")
    else:
        main_cases = nominations(by_id, links, excess, strict=False)
        strict_cases = nominations(by_id, links, excess, strict=True)
        report.update(main=summaries(main_cases), date_exclusive=summaries(strict_cases))
        if args.cases:
            with args.cases.open(encoding="utf-8", newline="") as stream:
                actual = [tuple(row) for row in list(csv.reader(stream))[1:]]
            expected = [
                tuple(map(str, (label, *row)))
                for label, rows in (("main", main_cases), ("date_exclusive", strict_cases))
                for row in rows
            ]
            if Counter(actual) != Counter(expected):
                raise ValueError("Case ledger differs from independent replay")
    encoded = json.dumps(report, sort_keys=True, indent=2)
    if args.expect and json.loads(encoded) != json.loads(args.expect.read_text(encoding="utf-8")):
        raise ValueError("Aggregate report differs from independent replay")
    print(encoded)


if __name__ == "__main__":
    main()
