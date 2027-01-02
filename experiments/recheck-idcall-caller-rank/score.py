"""Replay the frozen IDcall rank comparison with original source files."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median

from openpyxl import load_workbook


PINS = (
    "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
)
TOL = Decimal("0.00101")
EXPECTED = {"F": (48, 3, "1+1+3"), "J": (97, 5, "1+1+3"), "U": (66, 3, "5R1")}


@dataclass(frozen=True)
class Mark:
    line: int
    day: date
    gaps: tuple
    unit: str = ""
    form: str = ""
    code: str = ""
    rec: str = ""


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def sheet_rows(path):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book["FULL"].values
        fields = next(rows)
        yield from (dict(zip(fields, row)) for row in rows)
    finally:
        book.close()


def text(value):
    return "" if value is None else str(value).strip()


def gaps(row):
    try:
        values = tuple(Decimal(text(row[f"ICI{i}"])) for i in range(1, 5))
    except InvalidOperation:
        return ()
    return values if all(v.is_finite() and v > 0 for v in values) else ()


def date_text(raw, *, month_first=False):
    a, b, y = map(int, text(raw).replace("-", "/").split("/"))
    return date(y, a, b) if month_first else date(y, b, a)


def history(rows, sheet=False):
    for line, row in enumerate(rows, 2):
        try:
            day = (date(*(row[k] for k in ("Year", "Month", "Day")))
                   if sheet else date_text(row["Date"]))
        except (ValueError, TypeError):
            continue
        if not 2005 <= day.year <= 2010 or text(row["NumClicks" if sheet else "nClicks"]) != "5":
            continue
        vector = gaps(row)
        if vector:
            yield Mark(line, day, vector, text(row.get("SGUnit" if sheet else "Unit")),
                       text(row.get("CodaType")), text(row.get("IDN")), text(row.get("REC")))


def duplicate_marks(marks):
    freq = Counter((r.day, r.gaps) for r in marks)
    return {r for r in marks if freq[r.day, r.gaps] > 1}


def join(left, right, reject_duplicates=False):
    by_day = defaultdict(list)
    for row in right:
        by_day[row.day].append(row)
    edges = [
        (a, b)
        for a in left
        for b in by_day[a.day]
        if all(abs(u - v) <= TOL for u, v in zip(a.gaps, b.gaps))
    ]
    degree_left = Counter(a for a, _ in edges)
    degree_right = Counter(b for _, b in edges)
    excluded = (duplicate_marks(left) | duplicate_marks(right)) if reject_duplicates else set()
    links = {a: b for a, b in edges if degree_left[a] == degree_right[b] == 1
             and a not in excluded and b not in excluded}
    return links, degree_left, degree_right, excluded


def original_panels(old, sheet):
    old_unique = set(old) - duplicate_marks(old)
    sheet_unique = set(sheet) - duplicate_marks(sheet)
    links, *_ = join(old_unique, sheet_unique)
    eligible = [(a, b.rec) for a, b in links.items()
                if b.rec and a.unit in EXPECTED and a.unit == b.unit and
                re.fullmatch("[0-9]{4}", a.code) and a.code != "0000" and
                a.form and "NOISE" not in a.form.upper()]
    units = defaultdict(set)
    for a, _ in eligible:
        units[a.code].add(a.unit)
    excerpts = defaultdict(lambda: defaultdict(list))
    for a, rec in eligible:
        if len(units[a.code]) == 1:
            excerpts[a.unit, a.form, a.day, rec][a.code].append(a)
    options = defaultdict(dict)
    for (unit, form, day, rec), by_code in excerpts.items():
        for a, b in combinations(sorted(code for code in by_code if len(by_code[code]) >= 2), 2):
            group = by_code[a], by_code[b]
            first, second = map(len, group)
            choice = (-min(first, second), -first - second, rec)
            days = options[unit, form, a, b]
            if day not in days or choice < days[day][0]:
                days[day] = choice, group
    best = {}
    for (unit, form, a, b), days in options.items():
        priority = (-len(days), form, a, b)
        if unit not in best or priority < best[unit][0]:
            best[unit] = priority, days
    panels = {unit: {day: group for day, (_, group) in days.items()}
              for unit, (_, days) in best.items()}
    counts = {unit: (sum(len(a) + len(b) for a, b in days.values()), len(days), best[unit][0][1])
              for unit, days in panels.items()}
    if counts != EXPECTED or len({day for days in panels.values() for day in days}) != 11:
        raise ValueError(f"Frozen #2455 panels did not reconstruct: {counts}")
    return panels


def integral_key(raw):
    try:
        value = Decimal(text(raw))
    except InvalidOperation:
        return None
    return int(value) if value.is_finite() and value > 0 and value == int(value) else None


def idcall(path, days, file_order):
    records = defaultdict(list)
    fifth = []
    id_formats = Counter()
    for line, row in enumerate(csv_rows(path), 2):
        if text(row["recloc"]) != "CAR":
            continue
        try:
            day = date_text(row["date"], month_first=True)
        except ValueError:
            continue
        if day not in days:
            continue
        group = text(row["grpvar"])
        raw_key = text(row["codanum"])
        key = integral_key(raw_key)
        id_formats["positive_integer" if key is not None else
                   "letters_then_digits" if re.fullmatch("[A-Za-z]+[0-9]+", raw_key)
                   else "other_invalid"] += 1
        records[day, group].append((line, raw_key if file_order else key))
        if text(row["nclicks"]) == "5" and (vector := gaps(row)):
            fifth.append(Mark(-line, day, vector, rec=group))
    ranks = {}
    invalid = set()
    for (day, group), rows in records.items():
        keys = {k for _, k in rows}
        if not group or None in keys or "" in keys or len(keys) != len(rows):
            invalid.add((day, group))
            continue
        order = {line: Fraction(i, len(rows)) for i, (line, _) in enumerate(rows, 1)}
        ordered = rows if file_order else sorted(rows, key=lambda item: item[1])
        for i, (line, _) in enumerate(ordered, 1):
            ranks[-line] = (Fraction(i, len(rows)), order[line])
    return fifth, ranks, records, invalid, id_formats


def profile(calls):
    shares = [tuple(Fraction(g) / Fraction(sum(r.gaps)) for g in r.gaps) for r in calls]
    return tuple(sum(column) / len(shares) for column in zip(*shares))


def sign(value):
    return int(value > 0) - int(value < 0)


def gap_vote(panels):
    a, b, c, d = panels
    distance = lambda u, v: sum(abs(x - y) for x, y in zip(u, v))
    return sign((distance(a, d) + distance(b, c)) - (distance(a, c) + distance(b, d)))


def position_vote(panels):
    a, b, c, d = panels
    return sign(b - a) * sign(d - c)


def span_vote(panels):
    a, b, c, d = panels
    return sign((abs(a - d) + abs(b - c)) - (abs(a - c) + abs(b - d)))


def summary(rows, field, flipped=frozenset()):
    counts = defaultdict(list)
    for unit, early, late, votes in rows:
        if votes is not None:
            vote = votes[field]
            if (early in flipped) != (late in flipped):
                vote *= -1
            counts[unit].append(vote)
    if not counts:
        return None
    return sum(Fraction(sum(x + 1 for x in unit), 2 * len(unit))
               for unit in counts.values()) / len(counts)


def replay(paths, file_order=False):
    _, s01, s28v = paths
    old = list(history(csv_rows(s01)))
    panels = original_panels(old, list(history(sheet_rows(s28v), sheet=True)))
    days = sorted({day for by_day in panels.values() for day in by_day})
    new, ranks, roster, invalid, id_formats = idcall(paths[0], set(days), file_order)
    links, old_degree, new_degree, duplicates = join(
        [r for r in old if r.day in days], new, reject_duplicates=True)
    inspections = []
    usable = {}
    group_days = defaultdict(set)
    for day, code in roster:
        if code:
            group_days[code].add(day)
    for unit, by_day in sorted(panels.items()):
        for day, pair in sorted(by_day.items()):
            kept = tuple([r for r in side if r in links] for side in pair)
            groups = {links[r].rec for side in kept for r in side}
            reasons = {}
            for r in sorted(pair[0] + pair[1], key=lambda mark: mark.line):
                reasons[r.line] = (
                    "repeat" if r in duplicates else
                    "missing" if not old_degree[r] else
                    "ambiguous" if r not in links else "linked"
                )
            status = ("few_calls" if min(map(len, kept)) < 2 else
                      "mixed_group" if len(groups) != 1 else
                      "invalid_rank" if any((day, code) in invalid for code in groups) else
                      "eligible")
            if status == "eligible":
                native = tuple([links[r] for r in side] for side in kept)
                usable[unit, day] = (
                    tuple(map(profile, native)),
                    tuple(median(ranks[r.line][0] for r in side) for side in native),
                    tuple(median(Fraction(sum(r.gaps)) for r in side) for side in native),
                    tuple(median(ranks[r.line][1] for r in side) for side in native),
                    tuple(map(profile, kept)),
                )
            inspections.append({
                "unit": unit, "day": day.isoformat(), "before": tuple(map(len, pair)),
                "linked": tuple(map(len, kept)), "status": status,
                "row_status": reasons,
                "links": {r.line: -links[r].line for side in kept for r in side},
                "groups": sorted(groups), "codes": [side[0].code for side in pair],
            })
    rows = []
    metrics = ("shape", "rank", "span", "file_rank", "s01_shape")
    for unit, by_day in sorted(panels.items()):
        for early, late in combinations(sorted(by_day), 2):
            a, b = usable.get((unit, early)), usable.get((unit, late))
            votes = None
            if a is not None and b is not None:
                votes = {name: judge(a[i] + b[i]) for i, (name, judge) in enumerate(zip(
                    metrics, (gap_vote, position_vote, span_vote, position_vote, gap_vote)))}
            rows.append((unit, early, late, votes))
    discord = [row for row in rows if row[3] and row[3]["shape"] * row[3]["rank"] == -1]
    active_dates = sorted({d for _, a, b, _ in discord for d in (a, b)})
    floor = len(discord) >= 6 and len(active_dates) >= 4 and len({r[0] for r in discord}) >= 2
    complete = summary(discord, "shape")
    drop_dates = {d.isoformat(): summary([r for r in discord if d not in r[1:3]], "shape")
                  for d in days}
    drop_units = {u: summary([r for r in discord if r[0] != u], "shape")
                  for u in sorted(panels)}
    drop_groups = {g: summary([r for r in discord if not set(r[1:3]) & ds], "shape")
                   for g, ds in sorted(group_days.items()) if len(ds) > 1}
    tail = None
    if discord:
        tail = [0, 2 ** len(days)]
        for bits in product((False, True), repeat=len(days)):
            swaps = {d for d, flip in zip(days, bits) if flip}
            tail[0] += summary(discord, "shape", swaps) >= complete
    verdict = ("coverage_only" if not floor else "no_advantage" if complete <= Fraction(1, 2)
               else "fragile" if any(v <= Fraction(1, 2) for v in drop_dates.values() if v is not None)
               else "directional_lead")
    public = {
        "roster": {unit: sorted(d.isoformat() for d in by_day) for unit, by_day in panels.items()},
        "overlap": {
            "s01": sum(r.day in days for r in old), "idcall": len(new),
            "s01_with_edge": len(old_degree), "idcall_with_edge": len(new_degree),
            "reciprocal_unique": len(links), "idcall_rank_groups": len(roster),
            "invalid_rank_groups": len(invalid), "groups_on_multiple_dates": len(drop_groups),
            "id_formats": id_formats,
        },
        "panel_status": Counter(p["status"] for p in inspections),
        "locked_call_status": Counter(v for p in inspections for v in p["row_status"].values()),
        "panels": [{k: p[k] for k in ("unit", "day", "before", "linked", "status")}
                   for p in inspections],
        "comparisons": [(u, a.isoformat(), b.isoformat(), votes) for u, a, b, votes in rows],
        "all_scores": {name: summary(rows, name) for name in metrics},
        "discordance": {
            "n": len(discord), "dates": len(active_dates), "units": len({r[0] for r in discord}),
            "shape_correct": sum(r[3]["shape"] == 1 for r in discord),
            "rank_correct": sum(r[3]["rank"] == 1 for r in discord),
            "shape_score": complete, "rank_score": summary(discord, "rank"), "tail": tail,
            "omit_date": drop_dates, "omit_unit": drop_units, "omit_group": list(drop_groups.values()),
        },
        "verdict": verdict,
    }
    return public, inspections


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("idcall", type=Path)
    cli.add_argument("s01", type=Path)
    cli.add_argument("s28v", type=Path)
    cli.add_argument("--cases", type=Path)
    cli.add_argument("--file-order", action="store_true", help="Run the separately planned post hoc diagnostic")
    args = cli.parse_args()
    paths = args.idcall, args.s01, args.s28v
    for path, pin in zip(paths, PINS):
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(f"Unexpected digest: {path.name}")
    result, cases = replay(paths, args.file_order)
    print(json.dumps(result, indent=2, sort_keys=True, default=str))
    if args.cases is not None:
        args.cases.write_text(json.dumps(cases, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
