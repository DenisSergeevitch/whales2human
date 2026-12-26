"""Replay the T-2844 A cohort and audit joint date and gap support."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
from statistics import mean
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH = date(1899, 12, 30).toordinal()
FLUKES = {
    "F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE",
    "F - DORSAL SIDE", "F- LOB", "F - LOB", "F - NOPIC",
}
MIXED = re.compile(r"NNF|ESCF|ESF|NN\dF|SLOWF")


@dataclass(frozen=True)
class Photo:
    row: int
    day: date
    minute: float
    whale: str
    cluster: str
    kind: str
    fluke: bool


@dataclass(frozen=True)
class Visit:
    first: Photo
    tail: Photo | None
    group: tuple | None
    clusters: frozenset


@dataclass(frozen=True)
class Case:
    day: date
    dyad: tuple
    gap: float
    mate: bool
    shared: bool
    rows: tuple


def read_photos(path):
    with ZipFile(path) as book:
        strings = [
            "".join(n.text or "" for n in entry.iter(NS + "t"))
            for entry in ET.fromstring(book.read("xl/sharedStrings.xml"))
        ]
        with book.open("xl/worksheets/sheet1.xml") as sheet:
            headers = None
            for _, row in ET.iterparse(sheet):
                if row.tag != NS + "row":
                    continue
                values = {}
                for cell in row:
                    column = cell.attrib["r"].rstrip("0123456789")
                    value = cell.findtext(NS + "v")
                    if value is None:
                        value = "".join(node.text or "" for node in cell.iter(NS + "t"))
                    elif cell.get("t") == "s":
                        value = strings[int(value)]
                    if value:
                        values[column] = value
                if headers is None:
                    headers = values
                else:
                    data = {headers[k]: value for k, value in values.items() if k in headers}
                    part = data.get("Part", "")
                    whale = data.get("IDN", "").strip()
                    yield Photo(
                        int(row.attrib["r"]), date.fromordinal(EPOCH + int(data["Date"])),
                        float(data["TrueTime"]) * 1440, whale if whale.isdigit() and whale != "0" else "",
                        data.get("Cluster", ""), (data.get("Class") or "-")[0].upper(),
                        part in FLUKES or MIXED.search(part) is not None,
                    )
                row.clear()


def time_runs(items, time):
    blocks = []
    for item in items:
        if not blocks or time(item) - time(blocks[-1][-1]) > 15:
            blocks.append([])
        blocks[-1].append(item)
    return blocks


def reconstruct(photos):
    kinds = defaultdict(Counter)
    clusters = defaultdict(list)
    for photo in photos:
        if photo.whale:
            kinds[photo.whale, photo.day.year][photo.kind] += 1
        if photo.cluster:
            clusters[photo.day, photo.cluster].append(photo)
    adults = {
        key for key, kinds_by_code in kinds.items()
        if 2 * max(kinds_by_code["C"], kinds_by_code["M"]) <= kinds_by_code.total()
    }

    by_whale = defaultdict(list)
    for (_, cluster), raw in clusters.items():
        blocks = time_runs(sorted(raw, key=lambda photo: photo.minute), lambda photo: photo.minute)
        for number, block in enumerate(blocks):
            for photo in block:
                if (photo.whale, photo.day.year) in adults:
                    by_whale[photo.day, photo.whale].append((photo, (cluster, number)))

    departures = defaultdict(list)
    for (day, whale), appearances in by_whale.items():
        ordered = sorted(appearances, key=lambda pair: (pair[0].minute, pair[1], pair[0].fluke))
        visits = []
        for block in time_runs(ordered, lambda item: item[0].minute):
            tail, cluster = next((item for item in reversed(block) if item[0].fluke), (None, None))
            visits.append(Visit(block[0][0], tail, cluster, frozenset(key for _, key in block)))
        for visit, following in zip(visits, visits[1:]):
            if visit.tail is not None:
                departures[day].append((whale, visit, following))

    cases = []
    for day, events in departures.items():
        for (a, va, na), (b, vb, nb) in combinations(events, 2):
            if a == b:
                continue
            gap = abs(vb.tail.minute - va.tail.minute)
            if gap > 5:
                continue
            mate = va.group == vb.group
            if not mate and va.clusters & vb.clusters:
                continue
            if not (25 <= na.first.minute - va.tail.minute < 90):
                continue
            if not (25 <= nb.first.minute - vb.tail.minute < 90):
                continue
            if abs(na.first.minute - nb.first.minute) > 20:
                continue
            a_rows = (va.tail.row, na.first.row)
            b_rows = (vb.tail.row, nb.first.row)
            rows = (a_rows, b_rows) if a < b else (b_rows, a_rows)
            cases.append(Case(day, tuple(sorted((a, b))), gap, mate, bool(na.clusters & nb.clusters), rows))
    return cases


def gap_bin(gap):
    if gap <= 10 / 60:
        return 0
    if gap <= 1:
        return 1
    return 2


def clean(day):
    clock_or_cluster_days = {date(2009, 3, 18), date(2010, 3, 5)}
    return (
        day not in clock_or_cluster_days
        and not date(2010, 2, 3) <= day <= date(2010, 2, 11)
        and not (day.year == 2015 and day.month in (2, 3))
    )


def summary(cases):
    mates = [case for case in cases if case.mate]
    other = [case for case in cases if not case.mate]
    targets = Counter(case.day for case in mates)
    other_by_date = Counter(case.day for case in other)
    other_by_bin = Counter(gap_bin(case.gap) for case in other)
    cells = defaultdict(list)
    for case in other:
        cells[case.day, gap_bin(case.gap)].append(case.shared)

    stats = {}
    for label, arm in (("mates", mates), ("nonmates", other)):
        by_date = defaultdict(list)
        for case in arm:
            by_date[case.day].append(case.shared)
        stats[label] = [
            len(arm), len(by_date), len({case.dyad for case in arm}),
            sum(case.shared for case in arm),
            round(100 * mean(map(mean, by_date.values())), 6) if arm else None,
        ]
    if not targets:
        stats.update(support=None, bound=None, supported_difference=None)
        return stats

    date_support = gap_support = support = single_support = 0.0
    observed = covered_observed = benchmark = 0.0
    supported = []
    for case in mates:
        weight = 1 / (len(targets) * targets[case.day])
        key = case.day, gap_bin(case.gap)
        observed += weight * case.shared
        date_support += weight * (case.day in other_by_date)
        gap_support += weight * (key[1] in other_by_bin)
        if key in cells:
            supported.append(case)
            support += weight
            single_support += weight * (len(cells[key]) == 1)
            covered_observed += weight * case.shared
            benchmark += weight * mean(cells[key])

    pc = lambda value: round(value * 100, 6)
    matched_cells = {(case.day, gap_bin(case.gap)) for case in supported}
    stats.update(
        support=[pc(date_support), pc(gap_support), pc(support), pc(single_support)],
        supported_counts=[
            len(supported), len({case.day for case in supported}), len(matched_cells),
            sum(len(cells[key]) for key in matched_cells),
            sum(len(cells[key]) == 1 for key in matched_cells),
        ],
        bound=[pc(observed - benchmark - (1 - support)), pc(observed - benchmark)],
        supported_difference=pc((covered_observed - benchmark) / support) if support else None,
    )
    return stats


def envelope(cases):
    trials = [
        summary([case for case in cases if case.day != day])
        for day in sorted({case.day for case in cases})
    ]
    estimable = [trial for trial in trials if trial["bound"] is not None]
    return {
        "omissions": len(trials),
        "unsupported_omissions": sum(
            trial["support"] is None or trial["supported_counts"][0] == 0 for trial in trials
        ),
        "joint_support_range": [
            min(row["support"][2] for row in estimable), max(row["support"][2] for row in estimable),
        ],
        "outer_bound": [min(row["bound"][0] for row in estimable), max(row["bound"][1] for row in estimable)],
    }


def run(cases):
    main = summary(cases)
    if len({case.day for case in cases}) != 111 or main["mates"][:4] != [152, 96, 70, 83] or main["nonmates"][:4] != [59, 37, 43, 23]:
        raise ValueError("The published A cohort or outcomes did not replay.")
    if [round(main[arm][4], 1) for arm in ("mates", "nonmates")] != [52.6, 46.4]:
        raise ValueError("The published date-weighted arm shares did not replay.")
    screened = [case for case in cases if clean(case.day)]
    edge = [case for case in screened if all(abs(case.gap * 60 - limit) > 1 for limit in (10, 60))]
    dyads = Counter(case.dyad for case in cases)
    dominant = min(dyads, key=lambda dyad: (-dyads[dyad], dyad))
    return {
        "main": main,
        "clock_screened": summary(screened),
        "clock_and_internal_edge_screened": summary(edge),
        "without_largest_dyad": summary([case for case in cases if case.dyad != dominant]),
        "DAL": summary([case for case in cases if case.day.year <= 2012]),
        "AU": summary([case for case in cases if case.day.year >= 2014]),
        "leave_one_date_out_main": envelope(cases),
        "leave_one_date_out_clock_screened": envelope(screened),
        "departure_gap_margins": [
            [sum(case.mate == mate and gap_bin(case.gap) == index for case in cases) for index in range(3)]
            for mate in (True, False)
        ],
    }


def self_test():
    first, second = date(2005, 1, 1), date(2005, 1, 2)
    cases = [
        Case(first, (), 10 / 60, True, True, ()),
        Case(first, (), 1.0, True, True, ()),
        Case(first, (), 10 / 60, False, False, ()),
        Case(second, (), 5.0, True, False, ()),
    ]
    result = summary(cases)
    assert [gap_bin(x) for x in (0, 10 / 60, 1, 5)] == [0, 0, 1, 2]
    assert result["support"] == [50.0, 25.0, 25.0, 25.0]
    assert result["bound"] == [-25.0, 50.0]
    assert result["supported_difference"] == 100.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    self_test()
    with args.photos.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise ValueError("Unexpected Photo-ID workbook digest.")
    cases = reconstruct(read_photos(args.photos))
    result = run(cases)
    if args.private_cases:
        control_cells = {(case.day, gap_bin(case.gap)) for case in cases if not case.mate}
        payload = sorted(
            (case.rows, case.day.isoformat(), case.mate, gap_bin(case.gap), case.shared,
             (case.day, gap_bin(case.gap)) in control_cells, clean(case.day))
            for case in cases
        )
        args.private_cases.write_text(json.dumps(payload) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
