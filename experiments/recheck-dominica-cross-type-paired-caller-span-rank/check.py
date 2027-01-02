"""Independently recount the Dominica coverage and signatures from XLSX XML."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from itertools import combinations
from pathlib import Path, PurePosixPath
from random import Random
from statistics import median
from xml.etree import ElementTree
from zipfile import ZipFile


DAYS = """
2005-01-23 2005-02-03 2005-02-07 2005-02-17 2005-03-09 2007-02-15
2008-03-23 2008-05-03 2008-05-04 2009-01-31 2009-02-09 2009-02-18
2010-01-23 2010-01-24 2010-02-01 2010-02-02 2010-02-11 2010-02-12
2010-03-04 2010-03-30 2010-04-13
""".split()


def xlsx_rows(path):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    document_rel = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
    with ZipFile(path) as book:
        root = ElementTree.fromstring(book.read("xl/workbook.xml"))
        for sheet in root.find(ns + "sheets"):
            if sheet.attrib["name"] == "allcodas":
                sheet_id = sheet.attrib[document_rel + "id"]
                break
        else:
            raise ValueError("Missing allcodas worksheet")
        rels = ElementTree.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        target = next(item.attrib["Target"] for item in rels if item.attrib["Id"] == sheet_id)
        sheet_path = target.lstrip("/") if target.startswith("/") else str(PurePosixPath("xl", target))
        shared = []
        if "xl/sharedStrings.xml" in book.namelist():
            strings = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
            for entry in strings:
                shared.append("".join(t.text or "" for t in entry.iter(ns + "t")))
        with book.open(sheet_path) as stream:
            columns = None
            for _, elem in ElementTree.iterparse(stream, events=("end",)):
                if elem.tag != ns + "row":
                    continue
                items = {}
                for cell in elem:
                    column = cell.attrib["r"].rstrip("0123456789")
                    value = cell.findtext(ns + "v", default="")
                    cell_type = cell.attrib.get("t")
                    if cell_type == "s":
                        value = shared[int(value)]
                    elif cell_type == "inlineStr":
                        value = "".join(t.text or "" for t in cell.iter(ns + "t"))
                    items[column] = value.strip()
                if columns is None:
                    columns = items
                else:
                    yield {field: items.get(column, "") for column, field in columns.items()}
                elem.clear()


def index(rows):
    entries = {}
    for row in rows:
        raw = row["codaNUM2018"]
        if raw.isascii() and raw.isdecimal() and 1 <= int(raw) <= 4930:
            key = int(raw)
            if key in entries:
                raise ValueError(f"Repeated key {key}")
            entries[key] = row
    return entries


def read(catalogue, workbook):
    hashes = (
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29",
    )
    for path, expected in zip((catalogue, workbook), hashes):
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Input hash mismatch: {path.name}")
    with catalogue.open(newline="", encoding="utf-8-sig") as stream:
        source = index(csv.DictReader(stream))
    archive = index(xlsx_rows(workbook))
    losses = defaultdict(list)
    valid = {}
    totals = Counter(s01_keys=len(source), s82r_keys=len(archive))
    for key in sorted(set(source) | set(archive)):
        if key not in source:
            losses["missing_s01"].append(key)
            continue
        row = source[key]
        try:
            day = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date().isoformat()
        except ValueError:
            losses["invalid_s01_date"].append(key)
            continue
        if day not in DAYS:
            totals["outside_frozen_dates"] += 1
            continue
        totals["in_scope_s01"] += 1
        if key not in archive:
            losses["missing_s82r"].append(key)
            continue
        aid = archive[key]
        archived_date = (date(1899, 12, 30) + timedelta(days=int(Decimal(aid["Date"])))).isoformat()
        count, code, unit = int(row["nClicks"]), row["IDN"].strip(), row["Unit"].strip()
        if [day, count, code, unit] != [archived_date, int(aid["nClicks"]), aid["IDN"], aid["Unit"]]:
            losses["metadata_disagreement"].append(key)
            continue
        if count not in range(2, 11) or not aid["REC"]:
            losses["missing_recording_or_invalid_count"].append(key)
            continue
        try:
            a, b = [
                tuple(Decimal(entry["ICI" + str(i)]) * 10_000_000 for i in range(1, count))
                for entry in (row, aid)
            ]
        except InvalidOperation:
            losses["invalid_intervals"].append(key)
            continue
        if not all(x.is_finite() and x > 0 for x in a + b):
            losses["invalid_intervals"].append(key)
            continue
        rounded = tuple(round(x) for x in a)
        if min(rounded) <= 0:
            losses["invalid_intervals"].append(key)
            continue
        if max(abs(x-y) for x, y in zip(a, b)) > 1:
            losses["interval_disagreement"].append(key)
            continue
        valid[key] = day, unit, aid["REC"], code, count, row["CodaType"].strip(), rounded
    duplicate_cells = defaultdict(list)
    for key, (day, *_, gaps) in valid.items():
        duplicate_cells[day, gaps].append(key)
    duplicates = sorted(key for keys in duplicate_cells.values() if len(keys) > 1 for key in keys)
    totals["joined"] = len(valid)
    if duplicates:
        losses["exact_repeat"].extend(duplicates)
    for key in duplicates:
        del valid[key]
    totals["deduplicated"] = len(valid)
    totals.update({name: len(keys) for name, keys in losses.items()})
    return valid, dict(totals), losses


def make_panels(records):
    unit_of = defaultdict(set)
    for _, unit, _, code, *_ in records.values():
        if re.fullmatch(r"[A-Z]", unit) and re.fullmatch(r"(?!0000)[0-9]{4}", code):
            unit_of[code].add(unit)
    stage_names = ("day", "shared_rec", "two_each", "five_each", "five_type_each")
    stages = {name: set() for name in stage_names}
    day_entries = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    excluded = defaultdict(list)
    unknown_type = 0

    def valid_type(kind):
        return "NOISE" not in kind.upper() and kind.upper() not in (
            "", "NA", "N/A", "NONE", "UNKNOWN", "NAN", "-",
        )

    for key, (day, unit, rec, code, count, kind, _) in records.items():
        if unit not in unit_of.get(code, ()):
            excluded["invalid_unit_or_code"].append(key)
        elif len(unit_of[code]) > 1:
            excluded["multi_unit_code"].append(key)
        else:
            day_entries[unit, day][code][rec].append((key, count, kind))
            unknown_type += not valid_type(kind)
    panels = {}
    single_rec = []
    for (unit, day), by_code in sorted(day_entries.items()):
        rec_census = Counter(rec for sources in by_code.values() for rec in sources)
        single_rec.extend((unit, day, rec) for rec, n in rec_census.items() if n == 1)
        for left, right in combinations(sorted(by_code), 2):
            pair_day = unit, left, right, day
            stages["day"].add(pair_day)
            candidate = {}
            for recording in by_code[left].keys() & by_code[right].keys():
                stages["shared_rec"].add(pair_day)
                entries = [by_code[code][recording] for code in (left, right)]
                if any(len(items) < 2 for items in entries):
                    continue
                stages["two_each"].add(pair_day)
                if all(sum(clicks == 5 for _, clicks, _ in items) >= 2 for items in entries):
                    stages["five_each"].add(pair_day)
                labels = [{(count, kind) for _, count, kind in items if valid_type(kind)} for items in entries]
                for form in labels[0] & labels[1]:
                    subsets = tuple(tuple(key for key, n, t in items if (n, t) == form) for items in entries)
                    counts = [len(subset) for subset in subsets]
                    if min(counts) >= 2:
                        candidate.setdefault(form, []).append((-min(counts), -sum(counts), recording, subsets))
                        if form[0] == 5:
                            stages["five_type_each"].add(pair_day)
            for form, available in candidate.items():
                _, _, rec, subsets = min(available)
                panels[(*pair_day, form)] = (rec, *subsets)
    per_date = {d: {name: sum(p[-1] == d for p in groups) for name, groups in stages.items()} for d in DAYS}
    counts = {
        "pair_days": {name: len(groups) for name, groups in stages.items()},
        "pair_days_by_date": per_date,
        "single_named_caller_rec_cells": len(single_rec),
        "unknown_type_calls_of_named": unknown_type,
        "named_calls": len(records) - sum(map(len, excluded.values())),
        "name_exclusions": {reason: len(keys) for reason, keys in excluded.items()},
    }
    return panels, counts, {"stages": {k: sorted(v) for k, v in stages.items()},
                            "single_rec": sorted(single_rec), "label_exclusions": excluded}


def links(panels):
    blocks = defaultdict(list)
    for unit, a, b, day, form in sorted(panels):
        blocks[unit, a, b].append((day, form))
    all_counts, five, changed = [], [], []
    for pair, groups in blocks.items():
        for (a, ta), (b, tb) in combinations(groups, 2):
            if a == b:
                continue
            row = (*pair, a, b, ta, tb)
            if ta == tb:
                all_counts.append(row)
                if ta[0] == 5:
                    five.append(row)
            elif ta[0] == tb[0] == 5:
                changed.append(row)
    return changed, five, all_counts


def average(entries, column):
    return sum(entries, Fraction()) / column


def score_links(panels, records, rows, permit_score):
    references = {(row[0], row[1], row[2], row[i], row[j]) for row in rows for i, j in ((3, 5), (4, 6))}
    days = sorted({ref[3] for ref in references})
    source_rows = {key for ref in references for panel in panels[ref][1:] for key in panel}
    cover = {
        "calls": len(source_rows),
        "comparisons": len(rows),
        "date_pairs_within_caller_pairs": len({row[:5] for row in rows}),
        "dates": len(days),
        "forms": len({ref[-1] for ref in references}),
        "pairs": len({ref[:3] for ref in references}),
        "recordings": len({(ref[3], panels[ref][0]) for ref in references}),
        "units": len({ref[0] for ref in references}),
        "opportunities_by_date": {day: sum(row[3] == day or row[4] == day for row in rows) for day in DAYS},
    }
    if permit_score == "gate":
        permit_score = cover["dates"] >= 8 and cover["pairs"] >= 3 and cover["units"] >= 2
    if not rows or not permit_score:
        return {"coverage": cover, "score": None}, {"unscored": rows}

    duration = {ref: [median(Fraction(sum(records[key][-1])) for key in subset)
                     for subset in panels[ref][1:]] for ref in references}
    votes = {}
    for u, a, b, d1, d2, t1, t2 in rows:
        x, y = duration[u, a, b, d1, t1]
        p, q = duration[u, a, b, d2, t2]
        contrast = (y-x) * (q-p)
        votes[u, a, b, d1, d2, t1, t2] = 1 + (contrast > 0) - (contrast < 0)

    def date_scores(exclude):
        pairs = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        for row, vote in votes.items():
            u, a, b, d1, d2 = row[:5]
            if exclude not in (u, d1, d2):
                pairs[u][a, b][d1, d2].append(Fraction(vote, 2))
        return pairs

    blocks = date_scores(None)
    weighted = defaultdict(Fraction)
    for pairs in blocks.values():
        for datepairs in pairs.values():
            for day_pair, values in datepairs.items():
                weighted[day_pair] += average(values, len(values)) / (len(blocks) * len(pairs) * len(datepairs))
    observed = sum(weighted.values())
    # After a date swap of exactly one end, the mean for that date pair becomes 1 minus itself.
    signed_weights = defaultdict(Fraction)
    for pairs in blocks.values():
        for datepairs in pairs.values():
            for day_pair, values in datepairs.items():
                signed_weights[day_pair] += (average(values, len(values)) - Fraction(1, 2)) / (
                    len(blocks) * len(pairs) * len(datepairs))
    edges = [(days.index(a), days.index(b), -2*effect) for (a, b), effect in signed_weights.items() if effect]
    if len(days) <= 16:
        masks, adding, n = range(1 << len(days)), 0, 1 << len(days)
    else:
        rng = Random(261226)
        masks, adding, n = (rng.getrandbits(len(days)) for _ in range(19999)), 1, 19999
    tail = adding + sum(
        sum(change for d1, d2, change in edges if (mask >> d1 ^ mask >> d2) & 1) >= 0
        for mask in masks
    )
    kept = {}
    for omitted in sorted(set(days) | set(blocks)):
        without = date_scores(omitted)
        unit_means = []
        for pairs in without.values():
            pair_means = []
            for datepairs in pairs.values():
                daypair_means = [average(values, len(values)) for values in datepairs.values()]
                pair_means.append(average(daypair_means, len(daypair_means)))
            unit_means.append(average(pair_means, len(pair_means)))
        kept[omitted] = average(unit_means, len(unit_means)) if unit_means else None
    values = [value for value in kept.values() if value is not None]
    return {
        "coverage": cover, "score": str(observed),
        "wins": list(votes.values()).count(2), "losses": list(votes.values()).count(0),
        "ties": list(votes.values()).count(1), "tail": [tail, n + adding],
        "omission_range": [str(min(values)), str(max(values))] if values else None,
        "all_omissions_above_half": all(x is not None and x > Fraction(1, 2) for x in kept.values()),
    }, {"votes": [(*row, vote) for row, vote in votes.items()],
        "omissions": {key: None if value is None else str(value) for key, value in kept.items()}}


def evaluate(records, full=True):
    panels, summary, cases = make_panels(records)
    changed, five, all_counts = links(panels)
    summary["cross"], cross_cases = score_links(panels, records, changed, "gate")
    events = {row[:5] for row in changed}
    five_events = {row[:5] for row in five}
    common = events & five_events
    summary["date_pair_opportunities"] = {"both": len(common), "cross": len(events), "same_five": len(five_events)}
    pair_dates = defaultdict(set)
    for u, a, b, day, (n, _) in panels:
        if n == 5:
            pair_dates[u, a, b].add(day)
    summary["five_typed_pairs_with_repeated_dates"] = sum(len(dates) >= 2 for dates in pair_dates.values())
    cases["results"] = {"cross": cross_cases}
    if full:
        for name, rows, permit in (
            ("same_five", five, True),
            ("same_all", all_counts, True),
            ("common_cross", [row for row in changed if row[:5] in common], summary["cross"]["score"] is not None),
            ("common_same_five", [row for row in five if row[:5] in common], summary["cross"]["score"] is not None),
            ("equal_counts", [row for row in changed if all(
                len(panels[(*row[:3], row[i], row[j])][1]) == len(panels[(*row[:3], row[i], row[j])][2])
                for i, j in ((3, 5), (4, 6)))], "gate"),
        ):
            summary[name], cases["results"][name] = score_links(panels, records, rows, permit)
    cases["panel_calls"] = [(*key, *value) for key, value in sorted(panels.items())]
    return summary, cases


def approximate_duplicates(records):
    # Sweep first gaps within date and length; all coordinates must pass the bound.
    by_day_and_count = defaultdict(list)
    for key, (day, _, rec, _, count, _, gaps) in records.items():
        by_day_and_count[day, count].append((gaps, rec, key))
    flagged = set()
    for group in by_day_and_count.values():
        ordered = sorted(group)
        for i, (a, a_rec, key) in enumerate(ordered):
            for j in range(i + 1, len(ordered)):
                b, b_rec, other = ordered[j]
                if b[0] - a[0] > 10100:
                    break
                if a_rec != b_rec and max(abs(x-y) for x, y in zip(a, b)) <= 10100:
                    flagged.update((key, other))
    return flagged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    records, totals, exclusions = read(args.catalogue, args.workbook)
    summary, cases = evaluate(records)
    near = approximate_duplicates(records)
    filtered, near_cases = evaluate({key: row for key, row in records.items() if key not in near}, full=False)
    summary["join"] = totals
    summary["near_repeat_screen"] = {"removed": len(near), **filtered}
    cross = summary["cross"]
    if cross["score"] is None:
        verdict = "insufficient_coverage"
    elif (Fraction(cross["score"]) >= Fraction(3, 5)
          and Fraction(*cross["tail"]) <= Fraction(1, 20) and cross["all_omissions_above_half"]):
        verdict = "supported_exploratory"
    else:
        verdict = "unsupported_on_this_archive"
    summary["verdict"] = verdict
    print(json.dumps(summary, sort_keys=True))
    if args.cases:
        args.cases.write_text(json.dumps({
            "exclusions": exclusions, "main": cases, "near_repeat_keys": sorted(near),
            "near_repeat_screen": near_cases,
        }, sort_keys=True, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
