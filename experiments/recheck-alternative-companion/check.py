"""Recount via openpyxl and a direct enumeration of supported opposite arms."""

import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path

from openpyxl import load_workbook


PIN = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
ORIGIN = date(1899, 12, 30)


def identifier(value):
    if isinstance(value, str) and value.isascii() and value.strip().isdecimal():
        value = int(value)
    if isinstance(value, (int, float)) and value == int(value) and value > 0:
        return int(value)
    return None


def clock(value):
    if isinstance(value, time):
        seconds = 3600 * value.hour + 60 * value.minute + value.second
        return seconds + (value.microsecond >= 500000)
    if isinstance(value, (int, float)) and 0 <= value < 1:
        return int((Decimal(str(value)) * 86400).to_integral_value(rounding=ROUND_HALF_UP))
    return None


def excluded(day):
    return (day in (date(2009, 3, 18), date(2010, 3, 5), date(2016, 4, 10))
            or day.year == 2010 and day.month == 2 and 3 <= day.day <= 11
            or day.year == 2015 and day.month in (2, 3))


def read_encounters(path):
    book = load_workbook(path, read_only=True, data_only=True)
    assert book.epoch.date() == ORIGIN
    worksheet = book["Pix"]
    lines = worksheet.values
    headings = next(lines)
    organizations = defaultdict(set)
    records = defaultdict(list)
    for index, values in enumerate(lines, 2):
        row = dict(zip(headings, values))
        day = row["Date"]
        if isinstance(day, datetime):
            day = day.date()
        elif isinstance(day, (int, float)) and day == int(day) and day > 0:
            day = ORIGIN + timedelta(days=int(day))
        else:
            continue
        organization = str(row["Organization"] or "").strip()
        if organization:
            organizations[day].add(organization)
        encounter, cluster = map(identifier, (row["Encounter"], row["Cluster"]))
        second = clock(row["TrueTime"])
        if not encounter or not cluster or second is None or second == 86400:
            continue
        name = identifier(row["IDN"])
        part = str(row["Part"] or "").strip().upper()
        if (name == 9999 or not str(row["Class"] or "").strip().upper().startswith("A")
                or part in ("", "BLANK", "NOPIC")):
            name = None
        records[day, encounter].append((cluster, second, index, name))
    book.close()
    for key, rows in sorted(records.items()):
        day = key[0]
        if excluded(day):
            continue
        if 2005 <= day.year <= 2012 and organizations[day] == {"DAL"}:
            yield key, rows
        elif 2014 <= day.year <= 2016 and organizations[day] == {"AU"}:
            yield key, rows


def intervals(rows):
    names = [{}, {}, {}]
    start = min(row[1] for row in rows)
    last_label = last_second = None
    seen = set()
    for label, seconds, row_id, name in sorted(rows):
        if label != last_label or seconds - last_second > 7200:
            visit_start = seconds
        last_label, last_second = label, seconds
        visit = label, visit_start
        marker = (visit, seconds, name)
        if name is None or marker in seen:
            continue
        seen.add(marker)
        mark = seconds, row_id, visit
        names[0].setdefault(name, []).append(mark)
        if seconds - start < 3600:
            names[1].setdefault(name, []).append(mark)
        if visit_start - start >= 3900 and seconds - start < 14400:
            names[2].setdefault(name, []).append(mark)
    return names


def same_cluster(left, right):
    return any(mark[2] == other[2] for mark, other in product(left, right))


def prior_counts(encounters, year):
    pairs = defaultdict(Counter)
    for (day, _), (all_rows, _, _) in encounters.items():
        if not (day.year < year and (day.year < 2013) == (year < 2013)):
            continue
        for x, y in combinations(sorted(all_rows), 2):
            pairs[x, y]["n"] += 1
            pairs[x, y]["shares"] += same_cluster(all_rows[x], all_rows[y])
    return pairs


def earlier_candidates(pairs, a, b):
    if pairs[tuple(sorted((a, b)))]["n"] < 3:
        return None, set(), {}
    options = {}
    for (x, y), tally in pairs.items():
        if a in (x, y) and b not in (x, y) and tally["n"] >= 3:
            options[y if x == a else x] = Fraction(tally["shares"], tally["n"]), tally["n"]
    candidates = sorted(options, key=lambda name: (-options[name][0], -options[name][1], name))
    if not candidates or options[candidates[0]][0] < Fraction(1, 2):
        return None, set(), options
    c = candidates[0]
    affinity, count = options[c]
    ds = {d for d in options if affinity - options[d][0] >= Fraction(1, 5)
          and options[d][1] * 2 >= count and options[d][1] <= count * 2}
    return c, ds, options


def fits_marks(left, right):
    for first, second in zip(left, right):
        for end in (1, 3):
            if (len(first) <= end) != (len(second) <= end):
                return False
    return True


def effort_band(marks):
    return sum(sum(map(len, marks.values())) >= threshold for threshold in (8, 16, 32))


def compare_opportunities(encounters, candidates, flow, explanations):
    scored = []
    for (year, a, b), slots in sorted(candidates.items()):
        c, _, stats = slots[0][1:]
        alternatives = {"C": [], "D": []}
        early_counts = Counter()
        for (key, _, ds, _), (_, early, late) in [(slot, encounters[slot[0]]) for slot in slots]:
            arm = "C" if c in early else "D"
            substitutes = sorted(ds.intersection(early))
            if arm == "D" and not substitutes:
                continue
            flow[f"{arm}_early"] += 1
            early_counts[arm] += 1
            supported = any(abs(x[0] - y[0]) <= 1800 for x, y in product(late.get(a, []), late.get(b, [])))
            if not supported:
                flow[f"{arm}_unsupported"] += 1
            else:
                alternatives[arm].append((key, early, late, substitutes))
            closest = min((abs(x[0] - y[0]) for x, y in product(late.get(a, []), late.get(b, []))),
                          default=None)
            explanations.append({
                "year": year, "focal": a, "partner": b, "known_alternative": c,
                "weaker_alternatives_documented": substitutes, "encounter": key, "arm": arm,
                "early": early, "late_ab": {a: late.get(a, []), b: late.get(b, [])},
                "supported": supported, "closest_late_photo_gap_seconds": closest,
                "support_barriers": (["no_eligible_late_focal"] if a not in late else [])
                    + (["no_eligible_late_partner"] if b not in late else [])
                    + (["late_gap_exceeds_1800_s"] if closest is not None and closest > 1800 else []),
                "historical_affinities": {str(identity): [str(value[0]), value[1]]
                                          for identity, value in sorted(stats.items())},
                "stratum": {"season": year, "named_roster_size": len(early),
                            "total_early_photo_band": effort_band(early),
                            "shared_early_cluster": same_cluster(early[a], early[b]),
                            "early_marks_per_name": {name: len(marks) for name, marks in early.items()}},
            })
        edges = []
        flow["early_opposite_arm_pairs_same_dyad_year"] += early_counts["C"] * early_counts["D"]
        flow["early_dyad_years_with_both_arms"] += bool(early_counts["C"] and early_counts["D"])
        flow["opposite_arm_pairs_same_dyad_year"] += len(alternatives["C"]) * len(alternatives["D"])
        for left, right in product(alternatives["C"], alternatives["D"]):
            ckey, ce, _, _ = left
            dkey, de, _, ds = right
            gap = abs((ckey[0] - dkey[0]).days)
            if gap == 0 or gap > 60 or len(ce) != len(de) or effort_band(ce) != effort_band(de):
                continue
            if same_cluster(ce[a], ce[b]) != same_cluster(de[a], de[b]):
                continue
            for d in ds:
                if d not in ce and fits_marks([ce[a], ce[b], ce[c]], [de[a], de[b], de[d]]):
                    edges.append((gap, abs(stats[c][1] - stats[d][1]), -stats[d][0], d, ckey, dkey))
        used = set()
        for _, _, _, d, ckey, dkey in sorted(edges):
            if used.intersection((ckey, dkey)):
                continue
            used.update((ckey, dkey))
            cm = encounters[ckey][2]
            dm = encounters[dkey][2]
            scored.append((a, b, c, d, ckey, dkey, same_cluster(cm[a], cm[b]), same_cluster(dm[a], dm[b])))
    return scored


def recount_rates(rows):
    if not rows:
        return None
    groups = defaultdict(list)
    for row in rows:
        groups[row[4][0], row[5][0]].append(row)
    seasons = defaultdict(list)
    for (day, _), cases in groups.items():
        seasons[day.year].append([Fraction(sum(row[index] for row in cases), len(cases)) for index in (6, 7)])
    rates = [[sum(group) / len(day_pairs) for group in zip(*day_pairs)] for day_pairs in seasons.values()]
    c, d = [sum(group) / len(rates) for group in zip(*rates)]
    return float(c), float(d), float(d - c)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--against", type=Path)
    args = parser.parse_args()
    if sha256(args.workbook.read_bytes()).hexdigest() != PIN:
        parser.error("workbook hash mismatch")
    encounters = {key: intervals(rows) for key, rows in read_encounters(args.workbook)}
    flow = Counter()
    candidates = defaultdict(list)
    for year in sorted({day.year for day, _ in encounters}):
        pairs = prior_counts(encounters, year)
        selection = {}
        for key, (_, early, _) in encounters.items():
            if key[0].year != year:
                continue
            for a, b in permutations(sorted(early), 2):
                if (a, b) not in selection:
                    selection[a, b] = earlier_candidates(pairs, a, b)
                c, ds, stats = selection[a, b]
                if ds:
                    candidates[year, a, b].append((key, c, ds, stats))
    evidence = []
    rows = compare_opportunities(encounters, candidates, flow, evidence)
    if args.evidence:
        args.evidence.write_text(json.dumps(evidence, default=str, indent=2) + "\n",
                                 encoding="utf-8", newline="\n")
    if args.against:
        with args.against.open(encoding="utf-8") as reference:
            expected = [item["case"][:8] for item in json.load(reference)]
        assert sorted(expected) == sorted(json.loads(json.dumps(rows, default=str)))
    print("INDEPENDENT", json.dumps(
        dict(flow, encounters=len(encounters), matched=len(rows), rates=recount_rates(rows)),
        sort_keys=True,
    ))


if __name__ == "__main__":
    main()
