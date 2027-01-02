"""Recount coverage through workbook XML and interval bins; intake adapted from the #2455 checker."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import median
from xml.etree import ElementTree
from zipfile import ZipFile


PINS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
)
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
TOLERANCE = Decimal("0.00101")
UNITS = ("F", "J", "U")


def workbook(path):
    with ZipFile(path) as archive:
        shared = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
        strings = ["".join(tag.text or "" for tag in item.iter(NS + "t")) for item in shared]
        root = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        sheet = next(item for item in root.iter(NS + "sheet") if item.attrib["name"] == "FULL")
        rid = next(v for k, v in sheet.attrib.items() if k.endswith("}id"))
        relationships = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        target = next(item.attrib["Target"] for item in relationships if item.attrib["Id"] == rid)
        target = target[1:] if target.startswith("/") else "xl/" + target
        keys = None
        for _, node in ElementTree.iterparse(archive.open(target), events=("end",)):
            if node.tag != NS + "row":
                continue
            fields = {}
            for cell in node:
                value = cell.findtext(NS + "v")
                if value is not None:
                    if cell.get("t") == "s":
                        value = strings[int(value)]
                elif cell.get("t") == "inlineStr":
                    value = "".join(tag.text or "" for tag in cell.iter(NS + "t"))
                if value is not None:
                    column = cell.attrib["r"].rstrip("0123456789")
                    fields[column] = value.strip()
            if keys is None:
                keys = fields
            else:
                yield {key: fields.get(col, "") for col, key in keys.items()}
            node.clear()


def archive_days(rows, xlsx):
    days = defaultdict(dict)
    counts = Counter()
    for row in rows:
        counts["rows"] += 1
        try:
            if xlsx:
                y, m, d = [int(row[key]) for key in ("Year", "Month", "Day")]
            else:
                d, m, y = map(int, row["Date"].replace("-", "/").split("/"))
            day = date(y, m, d)
        except (ValueError, TypeError):
            counts["invalid_date"] += 1
            continue
        if y not in range(2005, 2011):
            counts["outside_years"] += 1
            continue
        if row["NumClicks" if xlsx else "nClicks"].strip() != "5":
            counts["other_count"] += 1
            continue
        try:
            gaps = tuple(Decimal(row[f"ICI{k}"]) for k in (1, 2, 3, 4))
        except InvalidOperation:
            counts["invalid_gaps"] += 1
            continue
        if any(not gap.is_finite() or gap <= 0 for gap in gaps):
            counts["invalid_gaps"] += 1
            continue
        if gaps in days[day]:
            counts["repeated_vectors"] += 1 + (days[day][gaps] is not None)
            days[day][gaps] = None
        else:
            fields = ("SGUnit", "REC") if xlsx else ("Unit", "CodaType", "IDN")
            days[day][gaps] = tuple(row[field].strip() for field in fields)
    unique = {day: {g: labels for g, labels in rows.items() if labels is not None}
              for day, rows in days.items()}
    counts["eligible_vectors"] = sum(map(len, unique.values()))
    return unique, counts


def matched_panels(s01, s28v):
    labeled = []
    units_of_code = defaultdict(set)
    counts = Counter(cross_unit_code=0)
    for day, marks in s01.items():
        target = s28v.get(day, {})
        # Index by a millisecond-like interval bin, then check every true neighbor.
        buckets = defaultdict(list)
        for vector in target:
            buckets[int(vector[0] // TOLERANCE)].append(vector)
        links = []
        for g in marks:
            k = int(g[0] // TOLERANCE)
            for neighboring in (k - 1, k, k + 1):
                for h in buckets.get(neighboring, ()):
                    if max(map(abs, (a - b for a, b in zip(g, h)))) <= TOLERANCE:
                        links.append((g, h))
        left_counts = Counter(g for g, _ in links)
        right_counts = Counter(h for _, h in links)
        counts["unmatched"] += len(marks) - len(left_counts)
        accepted = [(g, h) for g, h in links if left_counts[g] == right_counts[h] == 1]
        counts["ambiguous"] += len(left_counts) - len(accepted)
        counts["reciprocal"] += len(accepted)
        for g, h in accepted:
            unit, form, code = marks[g]
            xunit, rec = target[h]
            if not rec or unit not in UNITS or unit != xunit:
                counts["rec_or_unit"] += 1
                continue
            if len(code) != 4 or set(code) - set("0123456789") or code == "0000":
                counts["code"] += 1
                continue
            if not form or "NOISE" in form.upper():
                counts["form"] += 1
                continue
            labeled.append((unit, form, day, rec, code, g))
            units_of_code[code].add(unit)

    calls = defaultdict(lambda: defaultdict(list))
    for unit, form, day, rec, code, g in labeled:
        if len(units_of_code[code]) == 1:
            calls[unit, form, day, rec][code].append(g)
            counts["eligible_labels"] += 1
        else:
            counts["cross_unit_code"] += 1

    # Sorting the full set of candidate excerpts gives the winner without in-place updates.
    groups = defaultdict(list)
    for (unit, form, day, rec), marks in calls.items():
        for a, b in combinations(sorted(marks), 2):
            sizes = len(marks[a]), len(marks[b])
            if min(sizes) >= 2:
                groups[unit, form, a, b, day].append(
                    (-min(sizes), -sum(sizes), rec, marks[a], marks[b])
                )
    options = defaultdict(dict)
    for (unit, form, a, b, day), excerpts in groups.items():
        options[unit, form, a, b][day] = min(excerpts)
    ordered = sorted(options, key=lambda k: (k[0], -len(options[k]), *k[1:]))
    winners = {}
    for key in ordered:
        unit, form = key[:2]
        winners.setdefault(unit, (form, {day: panel[-2:] for day, panel in options[key].items()}))
    return winners, counts



IDCALL_PIN = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"


def read_table(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def vector(row):
    try:
        gaps = tuple(Fraction(row[f"ICI{i}"].strip()) for i in (1, 2, 3, 4))
    except (ValueError, ZeroDivisionError):
        return None
    return gaps if min(gaps) > 0 else None


def recount(idcall, s01, s28v, file_order=False):
    old = list(read_table(s01))
    legacy, _ = matched_panels(archive_days(old, False)[0],
                               archive_days(workbook(s28v), True)[0])
    counts = {u: (form, len(days), sum(len(a) + len(b) for a, b in days.values()))
              for u, (form, days) in legacy.items()}
    if counts != {"F": ("1+1+3", 3, 48), "J": ("1+1+3", 5, 97), "U": ("5R1", 3, 66)}:
        raise ValueError(f"Original panel reconstruction differs: {counts}")
    dates = {day for _, days in legacy.values() for day in days}
    first = defaultdict(list)
    for index, row in enumerate(old, 2):
        try:
            d, m, y = map(int, row["Date"].replace("-", "/").split("/"))
            day = date(y, m, d)
        except ValueError:
            continue
        if day in dates and row["nClicks"].strip() == "5" and (g := vector(row)):
            first[day].append((index, g))
    groups = defaultdict(list)
    second = defaultdict(list)
    for index, row in enumerate(read_table(idcall), 2):
        if row["recloc"].strip() != "CAR":
            continue
        try:
            m, d, y = map(int, row["date"].replace("-", "/").split("/"))
            day = date(y, m, d)
        except ValueError:
            continue
        if day not in dates:
            continue
        group = row["grpvar"].strip()
        groups[day, group].append((index, row["codanum"].strip()))
        if row["nclicks"].strip() == "5" and (g := vector(row)):
            second[day].append((index, g, group))

    def positive_integer(token):
        try:
            value = Fraction(token)
        except (ValueError, ZeroDivisionError):
            return None
        return value if value.denominator == 1 and value > 0 else None

    formats = Counter()
    invalid = set()
    by_group = defaultdict(set)
    positions = {}
    for (day, group), roster in groups.items():
        keys = [key for _, key in roster]
        numbers = [positive_integer(k) for k in keys]
        for key, n in zip(keys, numbers):
            first_digit = next((i for i, c in enumerate(key) if "0" <= c <= "9"), len(key))
            simple_prefix = (0 < first_digit < len(key) and key.isascii()
                             and key[:first_digit].isalpha() and key[first_digit:].isdigit())
            formats["positive_integer" if n is not None else
                    "letters_then_digits" if simple_prefix else "other_invalid"] += 1
        if group:
            by_group[group].add(day)
        tokens = keys if file_order else numbers
        if not group or None in tokens or "" in tokens or len(set(tokens)) != len(tokens):
            invalid.add((day, group))
        for ordinal, (line, _) in enumerate(roster, 1):
            positions[line] = Fraction(ordinal, len(roster))

    cutoff = Fraction(101, 100000)
    joined = {}
    overlap = Counter(s01=0, idcall=0, s01_with_edge=0, idcall_with_edge=0, reciprocal_unique=0)
    for day in dates:
        left, right = first[day], second[day]
        overlap.update(s01=len(left), idcall=len(right))
        left_vectors = Counter(g for _, g in left)
        right_vectors = Counter(g for _, g, _ in right)
        bins = defaultdict(list)
        for j, h, group in right:
            bins[h[0] // cutoff].append((j, h, group))
        edges = defaultdict(list)
        reverse = Counter()
        for i, g in left:
            index = g[0] // cutoff
            for b in range(index - 1, index + 2):
                for j, h, group in bins[b]:
                    if max(abs(a - c) for a, c in zip(g, h)) <= cutoff:
                        edges[i, g].append((j, h, group))
                        reverse[j] += 1
        overlap.update(s01_with_edge=len(edges), idcall_with_edge=len(reverse))
        for (i, g), candidates in edges.items():
            if len(candidates) == 1 and left_vectors[g] == 1:
                j, h, group = candidates[0]
                if reverse[j] == 1 and right_vectors[h] == 1:
                    joined[day, g] = (i, j, group, h)
                    overlap["reciprocal_unique"] += 1
    overlap.update(idcall_rank_groups=len(groups), invalid_rank_groups=len(invalid),
                   groups_on_multiple_dates=sum(len(ds) > 1 for ds in by_group.values()))

    panel_counts = []
    case_links = {}
    available = {}
    for unit, (_, panels) in sorted(legacy.items()):
        for day, (first_code, second_code) in sorted(panels.items()):
            linked = [[(g, joined[day, g]) for g in side if (day, g) in joined]
                      for side in (first_code, second_code)]
            seen = {group for side in linked for _, (_, _, group, _) in side}
            status = ("few_calls" if min(map(len, linked)) < 2 else
                      "mixed_group" if len(seen) != 1 else
                      "invalid_rank" if seen and (day, next(iter(seen))) in invalid else "eligible")
            if status == "eligible":
                available[unit, day] = [[(native, g, positions[j]) for g, (_, j, _, native) in side]
                                        for side in linked]
            panel_counts.append({"unit": unit, "day": day.isoformat(), "status": status,
                                 "before": [len(first_code), len(second_code)],
                                 "linked": list(map(len, linked))})
            case_links[unit, day.isoformat()] = {str(i): j for side in linked for _, (i, j, _, _) in side}
    if available and not file_order:
        raise ValueError("Coverage-only checker found a rank-eligible panel")
    result = {
        "verdict": "coverage_only", "all_comparisons": sum(len(list(combinations(p, 2)))
                                                          for _, p in legacy.values()),
        "eligible_comparisons": 0, "overlap": dict(overlap) | {"id_formats": dict(formats)},
        "panels": panel_counts,
    }
    if file_order:
        result.update(score_row_order(legacy, dates, by_group, available))
        result["eligible_comparisons"] = sum(r[3] is not None for r in result["comparisons"])
    return result, case_links



def votes_for_rows(days):
    a, b, c, d = [marks for day in days for marks in day]
    spans = [median(sum(g) for g, _, _ in marks) for marks in (a, b, c, d)]
    positions = [median(p for _, _, p in marks) for marks in (a, b, c, d)]
    # Comparing costs is equivalent to a sum of coordinate contrasts.
    def margin(a, b, c, d):
        return abs(a - d) + abs(b - c) - abs(a - c) - abs(b - d)

    def direction(x):
        return (x > 0) - (x < 0)

    def shape(field):
        coordinate_margins = []
        for i in range(4):
            averages = []
            for marks in (a, b, c, d):
                shares = [r[field][i] / sum(r[field]) for r in marks]
                averages.append(sum(shares) / len(shares))
            coordinate_margins.append(margin(*averages))
        return direction(sum(coordinate_margins))

    rank = direction(positions[1] - positions[0]) * direction(positions[3] - positions[2])
    return {"shape": shape(0), "rank": rank, "span": direction(margin(*spans)),
            "file_rank": rank, "s01_shape": shape(1)}


def accuracy(rows, field, swaps=()):
    by_unit = defaultdict(Counter)
    for u, a, b, votes in rows:
        if votes is not None:
            score = votes[field]
            if (a in swaps) != (b in swaps):
                score = -score
            by_unit[u][score] += 1
    if not by_unit:
        return None
    rates = [Fraction(2 * c[1] + c[0], 2 * c.total()) for c in by_unit.values()]
    return sum(rates) / len(rates)


def score_row_order(legacy, dates, by_group, available):
    decisions = []
    for u, (_, panels) in sorted(legacy.items()):
        for a, b in combinations(sorted(panels), 2):
            earliest, latest = available.get((u, a)), available.get((u, b))
            votes = votes_for_rows((earliest, latest)) if earliest and latest else None
            decisions.append((u, a.isoformat(), b.isoformat(), votes))
    discordant = [r for r in decisions if r[3] and r[3]["shape"] == -r[3]["rank"] != 0]
    dates = sorted(d.isoformat() for d in dates)
    date_count = len({day for _, a, b, _ in discordant for day in (a, b)})
    unit_count = len({r[0] for r in discordant})
    observed = accuracy(discordant, "shape")
    date_omit = {d: accuracy([r for r in discordant if d not in r[1:3]], "shape") for d in dates}
    unit_omit = {u: accuracy([r for r in discordant if r[0] != u], "shape") for u in sorted(legacy)}
    group_omit = []
    for _, ds in sorted(by_group.items()):
        if len(ds) > 1:
            omit = {day.isoformat() for day in ds}
            group_omit.append(accuracy([r for r in discordant if omit.isdisjoint(r[1:3])], "shape"))
    tail = None
    if discordant:
        hits = 0
        for size in range(len(dates) + 1):
            hits += sum(accuracy(discordant, "shape", subset) >= observed
                        for subset in combinations(dates, size))
        tail = [hits, 2 ** len(dates)]
    verdict = "coverage_only"
    if len(discordant) >= 6 and date_count >= 4 and unit_count >= 2:
        verdict = "directional_lead"
        if observed <= Fraction(1, 2):
            verdict = "no_advantage"
        elif any(x <= Fraction(1, 2) for x in date_omit.values() if x is not None):
            verdict = "fragile"
    return {
        "verdict": verdict,
        "comparisons": decisions,
        "all_scores": {name: accuracy(decisions, name) for name in
                       ("shape", "rank", "span", "file_rank", "s01_shape")},
        "discordance": {"n": len(discordant), "dates": date_count, "units": unit_count,
                        "shape_correct": sum(r[3]["shape"] == 1 for r in discordant),
                        "rank_correct": sum(r[3]["rank"] == 1 for r in discordant),
                        "shape_score": observed, "rank_score": accuracy(discordant, "rank"),
                        "tail": tail, "omit_date": date_omit, "omit_unit": unit_omit,
                        "omit_group": group_omit},
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("idcall", "s01", "s28v"):
        parser.add_argument(argument, type=Path)
    parser.add_argument("--score", type=Path, help="Optional score.py JSON output to compare")
    parser.add_argument("--cases", type=Path, help="Optional private score.py cases to verify")
    parser.add_argument("--file-order", action="store_true")
    args = parser.parse_args()
    for path, pin in zip((args.idcall, args.s01, args.s28v), (IDCALL_PIN, *PINS)):
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(f"Unexpected digest: {path.name}")
    result, case_links = recount(args.idcall, args.s01, args.s28v, args.file_order)
    result = json.loads(json.dumps(result, default=str))
    if args.score:
        primary = json.loads(args.score.read_text(encoding="utf-8-sig"))
        for key in ("overlap", "panels", "verdict"):
            if primary[key] != result[key]:
                raise ValueError(f"Independent {key} differs")
        if args.file_order:
            for key in ("all_scores", "comparisons", "discordance"):
                if primary[key] != result[key]:
                    raise ValueError(f"Independent file-order {key} differs")
        else:
            comparisons = primary["comparisons"]
            if len(comparisons) != result["all_comparisons"] or any(r[3] is not None for r in comparisons):
                raise ValueError("Comparison funnel differs")
            if primary["discordance"]["n"] != 0:
                raise ValueError("Unexpected discordance")
    if args.cases:
        primary_cases = json.loads(args.cases.read_text(encoding="utf-8-sig"))
        if {(p["unit"], p["day"]): p["links"] for p in primary_cases} != case_links:
            raise ValueError("Independent links differ")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
