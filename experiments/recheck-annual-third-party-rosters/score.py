"""Compare two prior-year photo-roster forecasts on the six spent #2427 links."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
LINKS = (2007, 2008, 2009, 2010, 2014, 2015)
FIELDS = ("DateTime", "Encounter", "IDN", "Males")


def read_rosters(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected workbook hash")
    output = defaultdict(set)
    with ZipFile(path) as archive:
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        props = workbook.find("{*}workbookPr")
        if props is not None and props.get("date1904") in ("1", "true"):
            raise ValueError("Expected 1900 workbook dates")
        if [item.get("name") for item in workbook.findall(".//{*}sheet")] != ["Pix"]:
            raise ValueError("Expected the Pix sheet")
        shared = [
            "".join(t.text or "" for t in item.findall(".//{*}t"))
            for item in ET.fromstring(archive.read("xl/sharedStrings.xml"))
        ]
        with archive.open("xl/worksheets/sheet1.xml") as sheet:
            columns = None
            for _, row in ET.iterparse(sheet, events=("end",)):
                if not row.tag.endswith("}row"):
                    continue
                values = {}
                for cell in row:
                    literal = cell.find("{*}v")
                    kind = cell.get("t", "n")
                    if literal is None or kind not in ("n", "s"):
                        continue
                    slot = cell.get("r").rstrip("0123456789")
                    values[slot] = (kind, shared[int(literal.text)] if kind == "s" else literal.text)
                if columns is None:
                    columns = {value: slot for slot, (_, value) in values.items() if value in FIELDS}
                    if set(columns) != set(FIELDS):
                        raise ValueError("Missing workbook fields")
                else:
                    retain_row(values, columns, output)
                row.clear()
    return dict(sorted(output.items()))


def retain_row(values, columns, output):
    try:
        kind, day_value = values[columns["DateTime"]]
        if kind != "n":
            return
        day = date(1899, 12, 30) + timedelta(days=int(float(day_value)))
        encounter, whale, males = (float(values[columns[field]][1]) for field in FIELDS[1:])
    except (KeyError, ValueError, OverflowError):
        return
    if 2005 <= day.year <= 2016 and males == 0 and all(
        value > 0 and value.is_integer() for value in (encounter, whale)
    ):
        output[day, int(encounter)].add(int(whale))


def schedule(rosters):
    months, annual = defaultdict(list), defaultdict(Counter)
    for (day, _), roster in rosters.items():
        months[day.year, day.month].append(roster)
        annual[day.year].update(roster)
    return dict(sorted(months.items())), annual


def counts(months, wanted):
    return Counter(
        (year, a, b)
        for (year, _), rosters in months.items()
        for roster in rosters
        for a, b in combinations(sorted(roster), 2)
        if (year, a, b) in wanted
    )


def margins(rosters):
    return tuple(map(len, rosters)), Counter(whale for roster in rosters for whale in roster)


def reference(months, wanted, seed):
    random = Random(seed)
    state = {month: [set(roster) for roster in entries] for month, entries in months.items()}
    fixed = {month: margins(entries) for month, entries in state.items()}
    draws = []
    for sweep in range(1, 64 + 4 * 128 + 1):
        for rosters in state.values():
            size = len(rosters)
            if size < 2:
                continue
            for _ in range(size):
                i, j = random.sample(range(size), 2)
                first, second = rosters[i], rosters[j]
                shared = first & second
                pool = sorted(first ^ second)
                random.shuffle(pool)
                cut = len(first) - len(shared)
                rosters[i] = shared.union(pool[:cut])
                rosters[j] = shared.union(pool[cut:])
        if sweep > 64 and (sweep - 64) % 4 == 0:
            if any(margins(entries) != fixed[month] for month, entries in state.items()):
                raise ValueError("Fixed roster margins changed")
            draws.append(counts(state, wanted))
    return draws


def condition(rosters):
    months, annual = schedule(rosters)
    possible = {}
    for year in LINKS:
        ids = sorted(a for a in annual[year] if min(annual[year][a], annual[year + 1][a]) >= 3)
        possible[year] = list(combinations(ids, 2))
    wanted = {
        (y, a, b)
        for year, pairs in possible.items()
        for y in (year, year + 1)
        for a, b in pairs
    }
    one, two = (reference(months, wanted, seed) for seed in (660001, 660002))
    observed = counts(months, wanted)
    residuals, gaps = {}, {}
    for key in sorted(wanted):
        year, a, b = key
        first = [draw[key] for draw in one]
        second = [draw[key] for draw in two]
        if 256 - max(Counter(first + second).values()) < 8:
            continue
        total = annual[year][a] + annual[year][b]
        residuals[key] = Fraction(256 * observed[key] - sum(first) - sum(second), 128 * total)
        gaps[key] = Fraction(abs(sum(first) - sum(second)), 64 * total)
    links, funnel = {}, {}
    for year, pairs in possible.items():
        selected = [(a, b) for a, b in pairs if (year, a, b) in residuals and (year + 1, a, b) in residuals]
        whales = len({a for pair in selected for a in pair})
        active = len(selected) >= 10 and whales >= 8
        funnel[year] = dict(attendance_dyads=len(pairs), mobile_dyads=len(selected), whales=whales, used=active)
        if active:
            links[year] = selected
    keys = {(y, a, b) for year, pairs in links.items() for y in (year, year + 1) for a, b in pairs}
    gap = mean(gaps[key] for key in keys) if keys else None
    return links, residuals, funnel, gap


def cosine_squared(focal, candidate):
    dot = sum(count * candidate[other] for other, count in focal.items())
    norm = sum(count * count for count in candidate.values())
    # The shared focal norm cancels when comparing the two nonnegative cosines.
    return Fraction(dot * dot, norm)


def profiles(rosters, trio, strict):
    exclude = set()
    if strict:
        dated = defaultdict(set)
        for (day, _), members in rosters:
            dated[day].update(trio & members)
        exclude = {day for day, members in dated.items() if len(members) >= 2}
    hist = {a: Counter() for a in trio}
    opportunities = Counter()
    for (day, _), members in rosters:
        alone = trio & members
        if len(alone) == 1 and day not in exclude:
            member, = alone
            hist[member].update(members - trio)
            opportunities[member] += 1
    return hist if all(opportunities[a] >= 3 and hist[a] for a in trio) else None


def evaluate(rosters, links, residuals, strict):
    by_year = defaultdict(list)
    for key, roster in rosters.items():
        by_year[key[0].year].append((key, roster))
    result = []
    for year, pairs in links.items():
        partners = defaultdict(set)
        for a, b in pairs:
            partners[a].add(b)
            partners[b].add(a)
        for a, options in sorted(partners.items()):
            for b, c in combinations(sorted(options), 2):
                trio = {a, b, c}
                profile = profiles(by_year[year], trio, strict)
                direct = indirect = target = ""
                if profile is None:
                    status = "profile_support"
                else:
                    prior = [residuals[year, *sorted((a, x))] for x in (b, c)]
                    rival = [cosine_squared(profile[a], profile[x]) for x in (b, c)]
                    direct = b if prior[0] > prior[1] else c if prior[1] > prior[0] else ""
                    indirect = b if rival[0] > rival[1] else c if rival[1] > rival[0] else ""
                    if direct == "" and indirect == "":
                        status = "both_nomination_tie"
                    elif direct == "":
                        status = "direct_nomination_tie"
                    elif indirect == "":
                        status = "indirect_nomination_tie"
                    elif direct == indirect:
                        status = "agreement"
                    else:
                        left = residuals[year + 1, *sorted((a, direct))]
                        right = residuals[year + 1, *sorted((a, indirect))]
                        status = "direct_win" if left > right else "indirect_win" if left < right else "target_tie"
                        target = direct if left > right else indirect if left < right else ""
                result.append((year, a, b, c, status, direct, indirect, target))
    return result


POINTS = {"direct_win": 2, "target_tie": 1, "indirect_win": 0}


def weighted(rows):
    nested = defaultdict(lambda: defaultdict(list))
    for year, a, _, _, status, *_ in rows:
        nested[year][a].append(POINTS[status])
    year_scores = {
        year: mean(Fraction(sum(votes), 2 * len(votes)) for votes in by_focal.values())
        for year, by_focal in nested.items()
    }
    score = mean(year_scores.values()) if year_scores else None
    return score, year_scores


def summary(rows):
    observed = [row for row in rows if row[4] in POINTS]
    score, by_year = weighted(observed)
    table = {}
    for year in LINKS:
        group = [row for row in rows if row[0] == year]
        unique = {row[1] for row in observed if row[0] == year}
        table[year] = dict(Counter(row[4] for row in group), focals=len(unique), direct=decimal(by_year.get(year)))
    detail = dict(
        counts=dict(Counter(row[4] for row in rows)), direct=decimal(score),
        indirect=decimal(1 - score) if score is not None else None,
        years=table, verdict="insufficient_support",
    )
    if not observed:
        return detail
    years = {year for row in observed for year in (row[0], row[0] + 1)}
    whales = Counter(whale for row in observed for whale in row[1:4])
    dominant = min(whales, key=lambda whale: (-whales[whale], whale))
    dyads = {tuple(sorted((row[1], candidate))) for row in observed for candidate in row[2:4]}
    year_scores = [weighted(row for row in observed if y not in (row[0], row[0] + 1))[0] for y in sorted(years)]
    whale_score = weighted(row for row in observed if dominant not in row[1:4])[0]
    dyad_scores = [weighted(row for row in observed if not involves(row, dyad))[0] for dyad in sorted(dyads)]
    detail.update(
        scored=len(observed), delete_year=bounds(year_scores), delete_dyad=bounds(dyad_scores),
        delete_dominant=decimal(whale_score), dominant_case_count=whales[dominant],
        calendar_years=len(years), unique_focal_dyads=len(dyads),
    )
    eligible_links = sum(value["focals"] >= 5 for value in table.values())
    if eligible_links >= 4:
        deletions = year_scores + dyad_scores + [whale_score]
        if score >= Fraction(55, 100) and all(value is not None and value > Fraction(1, 2) for value in deletions):
            detail["verdict"] = "direct_wins"
        elif score <= Fraction(45, 100) and all(value is not None and value < Fraction(1, 2) for value in deletions):
            detail["verdict"] = "indirect_wins"
        else:
            detail["verdict"] = "direction_unresolved"
    return detail


def involves(row, dyad):
    return row[1] in dyad and any(tuple(sorted((row[1], x))) == dyad for x in row[2:4])


def decimal(value):
    return round(float(value), 9) if value is not None else None


def bounds(values):
    present = [value for value in values if value is not None]
    return [decimal(min(present)), decimal(max(present))] if present else None


def report(rosters, output):
    links, residuals, funnel, gap = condition(rosters)
    result = dict(rosters=len(rosters), parent=funnel, reference_gap=decimal(gap))
    if len(links) < 4 or gap is None or gap > Fraction(35, 1000):
        result["verdict"] = "reference_inconclusive"
        return result
    cases = evaluate(rosters, links, residuals, strict=False)
    strict = evaluate(rosters, links, residuals, strict=True)
    result.update(main=summary(cases), date_exclusive=summary(strict))
    if output:
        with output.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(("screen", "year", "focal", "candidate_a", "candidate_b", "status", "direct", "indirect", "target"))
            for name, group in (("main", cases), ("date_exclusive", strict)):
                writer.writerows((name, *row) for row in group)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos", type=Path)
    parser.add_argument("--cases", type=Path, help="Write private nominations and all exclusions")
    args = parser.parse_args()
    print(json.dumps(report(read_rosters(args.photos), args.cases), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
