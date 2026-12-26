"""Independent coverage ceiling using photo XML and Cartesian time witnesses."""
import argparse
from collections import Counter, defaultdict
from csv import DictReader
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, ROUND_HALF_UP
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from openpyxl import load_workbook

DIGESTS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29",
    "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
)
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
EPOCH = date(1899, 12, 30)
LABELS = {"4D": "1+3D", "7D1": "7D", "6i": "61", "7i": "7I", "8i": "8I",
          "9i": "9I", "10i": "10I", "6R": "62", "1+32": "1+31"}


def decimal(text):
    try:
        value = Decimal(text)
    except (InvalidOperation, TypeError):
        return None
    return value if value.is_finite() else None


def integer(text):
    value = decimal(text)
    return int(value) if value and value > 0 and value % 1 == 0 else None


def book_xml(path):
    with ZipFile(path) as archive:
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        settings = workbook.find(NS + "workbookPr")
        if settings is not None and settings.get("date1904") in {"1", "true"}:
            raise ValueError("Expected the Excel 1900 date system")
        sheet = next(node for node in workbook.iter(NS + "sheet") if node.get("name") == "Pix")
        relationships = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        target = next(node.get("Target") for node in relationships if node.get("Id") == sheet.get(REL + "id"))
        member = target.lstrip("/") if target.startswith("/") else str(PurePosixPath("xl") / target)
        string_root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
        strings = ["".join(n.text or "" for n in item.iter(NS + "t")) for item in string_root]
        columns = None
        with archive.open(member) as tab:
            for _, row in ET.iterparse(tab, events=("end",)):
                if row.tag != NS + "row":
                    continue
                cells = {}
                for cell in row:
                    code = cell.get("r").rstrip("0123456789")
                    value = cell.findtext(NS + "v", default="")
                    if value and cell.get("t") == "s":
                        value = strings[int(value)]
                    cells[code] = value
                if columns is None:
                    columns = cells
                else:
                    yield {label: cells.get(code, "") for code, label in columns.items()}
                row.clear()


def read_photos(path):
    numeric = list(book_xml(path))
    by_date, all_rosters = defaultdict(list), defaultdict(set)
    for row in numeric:
        stamp = decimal(row["DateTime"])
        calendar = decimal(row["Date"])
        ident, encounter = integer(row["IDN"]), integer(row["Encounter"])
        if stamp is not None and ident and encounter and decimal(row["Males"]) == 0:
            day = EPOCH + timedelta(days=int(stamp))
            if 2005 <= day.year <= 2016:
                all_rosters[day, encounter].add(ident)
        if calendar is not None and calendar % 1 == 0:
            day = EPOCH + timedelta(days=int(calendar))
            if 2005 <= day.year <= 2012:
                by_date[day].append((ident, encounter, row))
    times, eligible_adults = defaultdict(lambda: defaultdict(set)), set()
    class_counts = defaultdict(list)
    for day, items in sorted(by_date.items()):
        if {row["Organization"].strip() for _, _, row in items if row["Organization"].strip()} != {"DAL"}:
            continue
        for ident, _, row in items:
            if ident:
                class_counts[day.year, ident].append(row["Class"].strip().upper()[:1])
        for ident, encounter, row in items:
            if not ident:
                continue
            classes = class_counts[day.year, ident]
            if max(classes.count("C"), classes.count("M")) <= len(classes) / 2:
                eligible_adults.add((day, ident))
            at = decimal(row["TrueTime"])
            if encounter and row["Cluster"].strip() and at is not None and 0 <= at < 1:
                seconds = int((at * 86400).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
                if seconds < 86400:
                    times[day, encounter][ident].add(seconds)
    return times, eligible_adults, all_rosters


def read_acoustic(catalogue, workbook):
    with catalogue.open(encoding="utf-8-sig", newline="") as file:
        rows = [r for r in DictReader(file) if 1 <= int(r["codaNUM2018"]) <= 4930]
    dates, vectors, cells, filtered = {}, {}, defaultdict(list), set()
    for j, row in enumerate(rows):
        d, m, y = map(int, row["Date"].replace("/", "-").split("-"))
        dates[j] = date(y, m, d)
        n = integer(row["nClicks"])
        if n is not None and 2 <= n <= 10:
            vec = tuple(decimal(row[f"ICI{k}"]) for k in range(1, n))
            if all(x is not None and x > 0 for x in vec):
                vectors[j] = vec
        ident = row["IDN"]
        if (row["Clan"] == "EC1" and "NOISE" not in row["CodaType"].upper()
                and len(ident) == 4 and ident.isascii() and ident.isdigit() and int(ident) not in (0, 9999)):
            cells[row["Unit"], int(ident), dates[j]].append(j)
            if n == 5 and row["CodaType"].strip():
                filtered.add(j)
    buckets = defaultdict(lambda: defaultdict(list))
    for (unit, ident, day), members in cells.items():
        if len(members) >= 3 and unit in {"F", "J", "U"}:
            buckets[unit, day.year][ident].append(day)
    keep = set()
    for (unit, early), first in buckets.items():
        if len(first) < 2:
            continue
        for (late_unit, late), second in buckets.items():
            shared = first.keys() & second.keys()
            if late_unit == unit and late - early >= 2 and shared:
                keep.update((unit, k, day) for k, days in first.items() for day in days)
                keep.update((unit, k, day) for k in shared for day in second[k])
    repetitions = Counter((dates[j], vec) for j, vec in vectors.items())
    books = defaultdict(list)
    book = load_workbook(workbook, read_only=True, data_only=True)
    try:
        lines = book["allcodas"].values
        layout = next(lines)
        for line in lines:
            item = dict(zip(layout, line))
            key = integer(str(item["codaNUM2018"]))
            if key and key <= 4930:
                books[key].append(item)
    finally:
        book.close()
    keys = Counter(int(row["codaNUM2018"]) for row in rows)
    per_day, per_tape = Counter(), Counter()
    for unit, ident, day in keep:
        for j in set(cells[unit, ident, day]) & filtered:
            if j not in vectors or repetitions[day, vectors[j]] != 1:
                continue
            per_day[unit, ident, day] += 1
            row = rows[j]
            key = int(row["codaNUM2018"])
            if keys[key] != 1 or len(books[key]) != 1:
                continue
            x = books[key][0]
            rec = str(x["REC"] or "").strip()
            labels = str(x["ELKI2name"] or "").split()
            label = row["CodaType"].strip()
            if (not isinstance(x["Date"], datetime) or x["Date"].date() != day or x["IDN"] != ident
                    or x["nClicks"] != 5 or str(x["Unit"]).strip() != unit
                    or not labels or labels[-1] not in (label, LABELS.get(label))
                    or rec.upper() in {"", "0", "NA", "N/A", "NAN", "NULL", "NONE", "UNKNOWN"}):
                continue
            try:
                agreement = all(Decimal(str(x[f"ICI{k}"])).quantize(want, rounding=ROUND_HALF_EVEN) == want
                                and Decimal(str(x[f"ICI{k}"])) > 0 for k, want in enumerate(vectors[j], 1))
            except (InvalidOperation, TypeError):
                agreement = False
            if agreement:
                per_tape[unit, ident, day, rec] += 1
    return keep, per_day, per_tape


def witness(sets):
    """Return the earliest start over all feasible choices, via monotone cursors."""
    ordered = [sorted(s) for s in sets]
    cursor = [0] * len(ordered)
    while all(pos < len(times) for pos, times in zip(cursor, ordered)):
        seen = [times[pos] for pos, times in zip(cursor, ordered)]
        if max(seen) - min(seen) <= 3600:
            return min(seen)
        cursor[seen.index(min(seen))] += 1
    return None


def assignments(cells):
    by_person = defaultdict(list)
    for unit, ident, day in cells:
        by_person[ident].append((day, unit))

    def earlier(ident, cutoff):
        labels = {label for day, label in by_person[ident] if day < cutoff}
        return tuple(labels)[0] if len(labels) == 1 else None
    return earlier


def main_recount(photo_windows, adults, cells, tapes):
    earlier = assignments(cells)
    ids = {ident for _, ident, _ in cells}
    trios, pair_days = defaultdict(list), set()
    for (day, enc), per_id in photo_windows.items():
        known = ids & per_id.keys()
        for pair in combinations(sorted(known), 2):
            if witness([per_id[i] for i in pair]) is not None:
                pair_days.add((day, *pair))
        for trio in combinations(sorted(known), 3):
            at = witness([per_id[i] for i in trio])
            if at is not None:
                trios[trio].append((day, at, -enc))
    views = defaultdict(Counter)
    for (unit, ident, day, rec), count in tapes.items():
        if count >= 3:
            views[unit, day, rec][ident] = count
    pairs = defaultdict(list)
    for (unit, day, rec), counts in views.items():
        for first, second in combinations(sorted(counts), 2):
            if (day, first, second) in pair_days:
                pairs[unit, first, second].append((day, counts[first], counts[second]))
    out = {}
    for trio, events in trios.items():
        for year in range(2005, 2011):
            indexed = [e for e in events if e[0].year == year
                       and all((e[0], i) in adults for i in trio)]
            for day, _, _ in sorted(indexed, reverse=True):
                units = {earlier(i, day) for i in trio}
                if len(units) == 1 and None not in units:
                    break
            else:
                continue
            unit, = units
            n_history = len({d for d, _, _ in events if d <= day and all((d, i) in adults for i in trio)})
            returned = any(d.year == year + 1 for d, _, _ in events)
            for focal in trio:
                arms = []
                for partner in set(trio) - {focal}:
                    p, q = sorted((focal, partner))
                    usable = [(d, a, b) for d, a, b in pairs[unit, p, q] if d.year == year and d < day]
                    arms.append((len({d for d, _, _ in usable}), len(usable),
                                 sum(a if focal == p else b for _, a, b in usable),
                                 sum(b if focal == p else a for _, a, b in usable)))
                counts = list(zip(*arms))
                if n_history < 3:
                    why = "prior_photo"
                elif min(counts[1]) == 0:
                    why = "shared_recording"
                elif (max(counts[0]) != min(counts[0]) or max(counts[1]) - min(counts[1]) > 1
                      or any(max(arm) > 2 * min(arm) for arm in counts[2:])):
                    why = "effort_balance"
                elif not returned:
                    why = "no_return"
                else:
                    why = "eligible"
                out[year, *trio, focal] = (why, day.isoformat(), unit, returned)
    return out, sum(map(len, pairs.values()))


def broad_ceiling(adults, rosters, cells, daily):
    """Omit mobility, a requirement that only removes dyads from this ceiling."""
    earlier = assignments(cells)
    seen = defaultdict(set)
    for (day, enc), ids in rosters.items():
        for ident in ids:
            seen[day.year, ident].add((day, enc))
    donors = defaultdict(set)
    for (unit, ident, day), count in daily.items():
        if count >= 3 and (day, ident) in adults:
            donors[day.year, unit, ident].add(day)
    output, keys = {}, set()
    for year in range(2007, 2011):
        cutoff = date(year + 1, 1, 1)
        eligible = sorted({ident for y, ident in seen if y == year and
                           min(len(seen[year, ident]), len(seen.get((year + 1, ident), ()))) >= 3})
        pairs = defaultdict(list)
        for a, b in combinations(eligible, 2):
            unit = earlier(a, cutoff)
            if unit and earlier(b, cutoff) == unit:
                left, right = donors[year, unit, a], donors[year, unit, b]
                if any(x != y for x, y in product(left, right)):
                    pairs[unit].append((a, b))
        supported = [(unit, a, b) for unit, these in pairs.items() if len(these) >= 3 for a, b in these]
        ids = {i for _, a, b in supported for i in (a, b)}
        output[year] = {"ceiling": len(supported), "ids": len(ids),
                        "can_pass": len(supported) >= 5 and len(ids) >= 4}
        keys.update((year, a, b) for _, a, b in supported)
    return output, keys


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("catalogue", "recordings", "photos"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    for path, digest in zip((args.catalogue, args.recordings, args.photos), DIGESTS, strict=True):
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input digest: {path.name}")
    windows, adults, rosters = read_photos(args.photos)
    cells, daily, tapes = read_acoustic(args.catalogue, args.recordings)
    trios, pair_tapes = main_recount(windows, adults, cells, tapes)
    broad, broad_keys = broad_ceiling(adults, rosters, cells, daily)
    kept = [row for row in trios.values() if row[0] == "eligible"]
    report = {"main_statuses": dict(Counter(row[0] for row in trios.values())),
              "main_returned": sum(row[3] for row in trios.values()), "main_upper_bound": len(kept),
              "main_index_dates": len({row[1] for row in kept}), "pair_tapes": pair_tapes,
              "broader_ceiling": broad, "rosters": len(rosters), "cells": len(cells),
              "five_calls": daily.total(), "joined_five_calls": tapes.total()}
    if args.compare:
        prior = json.loads(args.compare.read_text(encoding="utf-8"))
        other = {tuple(entry["key"]): (entry["why"], entry["index"], entry["unit"], entry["returned"])
                 for entry in prior["trios"]}
        if other != trios:
            raise ValueError(f"Main coverage disagreement in {len(other.items() ^ trios.items())} records")
        supported = {tuple(r["key"]) for r in prior["pairs"] if r["why"] == "eligible"}
        if not supported <= broad_keys:
            raise ValueError("Photo overlap cases contradict the coverage ceiling")
        for key in ("rosters", "cells", "five_calls", "joined_five_calls", "pair_tapes"):
            path = {"rosters": "photo_reference", "pair_tapes": "main"}.get(key, "panel")
            if report[key] != prior["summary"][path][key]:
                raise ValueError(f"Disagreement: {key}")
        report["main_rows_reconciled"] = len(trios)
        report["broader_rows_within_ceiling"] = len(supported)
        report["broader_exact_retention"] = supported == broad_keys
    if sum(info["can_pass"] for info in broad.values()) >= 3:
        raise RuntimeError("Conservative annual ceiling does not establish abstention")
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    cli()
