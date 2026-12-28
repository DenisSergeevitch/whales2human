"""Independently reconstruct T-2844 A, and count support with exact fractions."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction
import hashlib
from itertools import groupby
import json
from operator import itemgetter
from pathlib import Path
import re
from typing import NamedTuple
from xml.etree import ElementTree as XML
from zipfile import ZipFile

EXPECTED = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
XLSX = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


class Pair(NamedTuple):
    day: date
    names: tuple
    stratum: int
    clock_edge: bool
    mate: bool
    together: bool
    witness: tuple


def source_table(path):
    with ZipFile(path) as workbook:
        strings_root = XML.fromstring(workbook.read("xl/sharedStrings.xml"))
        strings = ["".join(node.itertext()) for node in strings_root]
        rows = XML.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
    column_names = {}
    for row in rows.findall("s:sheetData/s:row", XLSX):
        data = {}
        for cell in row:
            key = re.match("[A-Z]+", cell.attrib["r"])[0]
            if cell.get("t") == "inlineStr":
                value = "".join(cell.find("s:is", XLSX).itertext())
            else:
                value = cell.findtext("s:v", namespaces=XLSX)
                if value is None:
                    continue
                if cell.get("t") == "s":
                    value = strings[int(value)]
            data[key] = value
        if not column_names:
            column_names = data
        else:
            yield int(row.get("r")), {column_names[k]: data[k] for k in data.keys() & column_names.keys()}


def observations(path):
    records = []
    ages = defaultdict(Counter)
    fluke = re.compile(
        r"^(?:F|FF|FFF|EF|RDF|LDF|DORSAL F|DORSAL FLUKE|F - DORSAL SIDE|F- LOB|F - LOB|F - NOPIC)$"
        r"|NNF|ESCF|ESF|NN\dF|SLOWF"
    )
    for row_id, fields in source_table(path):
        day = date(1899, 12, 30) + timedelta(days=int(fields["Date"]))
        who = fields.get("IDN", "").strip()
        if who != "0" and who.isdigit():
            ages[day.year, who][(fields.get("Class") or "-")[0].upper()] += 1
        if fields.get("Cluster"):
            records.append((
                day, fields["Cluster"], 1440 * float(fields["TrueTime"]), who, row_id,
                bool(fluke.search(fields.get("Part", ""))),
            ))

    named = defaultdict(list)
    ordered = sorted(records, key=itemgetter(0, 1, 2))
    for (day, cluster), shots in groupby(ordered, itemgetter(0, 1)):
        previous = None
        segment = 0
        for _, _, minute, who, row_id, flukes in shots:
            if previous is not None and minute - previous > 15:
                segment += 1
            previous = minute
            age = ages.get((day.year, who))
            if age is None or 2 * age["C"] > age.total() or 2 * age["M"] > age.total():
                continue
            named[day, who].append((minute, (cluster, segment), flukes, row_id))
    return named


def extract_visits(history):
    active = []
    for record in sorted(history):
        if active and record[0] - active[-1][0] > 15:
            yield active
            active = []
        active.append(record)
    yield active


def clock_bin(minutes):
    return sum(minutes > edge for edge in (10 / 60, 1))


def pairs_from_workbook(path):
    by_date = defaultdict(list)
    for (day, who), history in observations(path).items():
        visits = list(extract_visits(history))
        for i in range(len(visits) - 1):
            last_fluke = next((row for row in reversed(visits[i]) if row[2]), None)
            if last_fluke is None:
                continue
            next_visit = visits[i + 1]
            if 25 <= next_visit[0][0] - last_fluke[0] < 90:
                by_date[day].append((
                    last_fluke, who, {row[1] for row in visits[i]}, next_visit[0],
                    {row[1] for row in next_visit},
                ))

    for day, visits in by_date.items():
        order = sorted(visits, key=lambda item: (item[0][0], item[1]))
        for i, (fluke, who, initial, first_back, back) in enumerate(order):
            for next_fluke, companion, next_initial, companion_first, companion_back in order[i + 1:]:
                gap = next_fluke[0] - fluke[0]
                if gap > 5:
                    break
                if who == companion or abs(first_back[0] - companion_first[0]) > 20:
                    continue
                mate = fluke[1] == next_fluke[1]
                if not mate and not initial.isdisjoint(next_initial):
                    continue
                witness = {
                    who: (fluke[3], first_back[3]), companion: (next_fluke[3], companion_first[3]),
                }
                names = tuple(sorted(witness))
                yield Pair(
                    day, names, clock_bin(gap), min(abs(gap * 60 - x) for x in (10, 60)) <= 1,
                    mate, not back.isdisjoint(companion_back), tuple(witness[name] for name in names),
                )


def percentage(value):
    return round(float(100 * value), 6)


def screen_day(day):
    periods = (
        ("2009-03-18", "2009-03-18"), ("2010-02-03", "2010-02-11"),
        ("2010-03-05", "2010-03-05"), ("2015-02-01", "2015-03-31"),
    )
    return not any(start <= day.isoformat() <= end for start, end in periods)


def tabulate(pool):
    counts = Counter((p.mate, p.day, p.stratum, p.together) for p in pool)
    cells = Counter()
    successes = Counter()
    days = Counter()
    pairs = defaultdict(set)
    for (mate, day, band, success), count in counts.items():
        cells[mate, day, band] += count
        successes[mate, day, band] += count * success
        days[mate, day] += count
    for pair in pool:
        pairs[pair.mate].add(pair.names)

    result = {}
    for arm, flag in (("mates", True), ("nonmates", False)):
        available = {day: count for (mate, day), count in days.items() if mate == flag}
        totals = {day: sum(successes[flag, day, band] for band in range(3)) for day in available}
        rate = sum(Fraction(totals[day], available[day]) for day in available)
        result[arm] = [
            sum(available.values()), len(available), len(pairs[flag]), sum(totals.values()),
            percentage(rate / len(available)) if available else None,
        ]
    target_dates = result["mates"][1]
    if not target_dates:
        return dict(result, support=None, bound=None, supported_difference=None)

    support = Counter()
    matched_cases = matched_controls = matched_cells = single_cells = 0
    matched_days = set()
    mate_rate = matched_mate = control_rate = Fraction(0)
    control_bands = {band for mate, _, band in cells if not mate}
    for (mate, day, band), number in cells.items():
        if not mate:
            continue
        weight = Fraction(1, target_dates * days[True, day])
        mass = number * weight
        hits = successes[True, day, band] * weight
        mate_rate += hits
        if days[False, day]:
            support["date"] += mass
        if band in control_bands:
            support["gap"] += mass
        controls = cells[False, day, band]
        if controls:
            support["joint"] += mass
            matched_mate += hits
            control_rate += mass * Fraction(successes[False, day, band], controls)
            matched_cases += number
            matched_controls += controls
            matched_cells += 1
            matched_days.add(day)
            if controls == 1:
                support["single"] += mass
                single_cells += 1

    upper = mate_rate - control_rate
    return dict(
        result,
        support=[percentage(support[key]) for key in ("date", "gap", "joint", "single")],
        supported_counts=[matched_cases, len(matched_days), matched_cells, matched_controls, single_cells],
        bound=[percentage(upper - (1 - support["joint"])), percentage(upper)],
        supported_difference=percentage((matched_mate - control_rate) / support["joint"]) if matched_cells else None,
    )


def drop_dates(pool):
    dates = {p.day for p in pool}
    results = [tabulate([p for p in pool if p.day != excluded]) for excluded in dates]
    bounds = [r["bound"] for r in results if r["bound"] is not None]
    joint = [r["support"][2] for r in results if r["support"] is not None]
    return {
        "omissions": len(dates),
        "unsupported_omissions": sum(not r.get("supported_counts", [0])[0] for r in results),
        "joint_support_range": [min(joint), max(joint)],
        "outer_bound": [min(a for a, _ in bounds), max(b for _, b in bounds)],
    }


def verify(pool):
    states = tabulate(pool)
    assert len({pair.day for pair in pool}) == 111, "A has a different set size in dates"
    assert states["mates"][:4] == [152, 96, 70, 83], "Mate counts differ from T-2844"
    assert states["nonmates"][:4] == [59, 37, 43, 23], "Non-mate counts differ from T-2844"
    assert round(states["mates"][4] - states["nonmates"][4], 1) == 6.2
    clean = [pair for pair in pool if screen_day(pair.day)]
    sizes = Counter(pair.names for pair in pool)
    max_count = max(sizes.values())
    largest = min(pair for pair, count in sizes.items() if count == max_count)
    margins = Counter((pair.mate, pair.stratum) for pair in pool)
    return {
        "main": states,
        "clock_screened": tabulate(clean),
        "clock_and_internal_edge_screened": tabulate([pair for pair in clean if not pair.clock_edge]),
        "without_largest_dyad": tabulate([pair for pair in pool if pair.names != largest]),
        "DAL": tabulate([pair for pair in pool if pair.day.year <= 2012]),
        "AU": tabulate([pair for pair in pool if pair.day.year >= 2014]),
        "leave_one_date_out_main": drop_dates(pool),
        "leave_one_date_out_clock_screened": drop_dates(clean),
        "departure_gap_margins": [[margins[mate, band] for band in range(3)] for mate in (True, False)],
    }


def self_test():
    one, two = date(2005, 1, 1), date(2005, 1, 2)
    pool = [
        Pair(one, ("1", "2"), 0, True, True, True, ((0, 0), (1, 1))),
        Pair(one, ("2", "3"), 0, True, False, False, ((1, 1), (2, 2))),
        Pair(two, ("1", "2"), 1, False, True, False, ((3, 3), (4, 4))),
    ]
    assert [clock_bin(minute) for minute in (0, 10 / 60, 10.001 / 60, 1, 1.001, 5)] == [0, 0, 1, 1, 2, 2]
    assert tabulate(pool)["bound"] == [0.0, 50.0]
    assert tabulate(pool)["support"] == [50.0, 50.0, 50.0, 50.0]
    assert tabulate([pool[0], pool[2]])["bound"] == [-50.0, 50.0]
    assert tabulate([pool[0], pool[2]])["supported_difference"] is None


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("photos", type=Path)
    options.add_argument("--private-cases", type=Path)
    args = options.parse_args()
    self_test()
    if hashlib.sha256(args.photos.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Workbook does not match the pinned S1645B digest")
    population = list(pairs_from_workbook(args.photos))
    result = verify(population)
    if args.private_cases:
        support = {(pair.day, pair.stratum) for pair in population if not pair.mate}
        private = sorted(
            (pair.witness, pair.day.isoformat(), pair.mate, pair.stratum, pair.together,
             (pair.day, pair.stratum) in support, screen_day(pair.day))
            for pair in population
        )
        args.private_cases.write_text(json.dumps(private) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
