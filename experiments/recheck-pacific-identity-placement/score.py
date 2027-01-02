"""Score the frozen same-count comparison in Pacific S02."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import re

DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MARKS = {
    "FP": "611 614", "PALI": "102 411 412 711 73 94 95", "PO": "515 613 68 712 89",
    "REG": "51 512 62 71 74 81 92", "RI": "45 715", "SH": "", "SI": "39 413 69",
}
ADDITIONS = {"PALI": "48 82", "PO": "79", "REG": "96 108", "SH": "313"}
MISSING = {"", "#N/A"}


def read_rows(path, audit):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("S02 version 2 SHA-256 mismatch")
    groups = defaultdict(list)
    years = defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for number, record in enumerate(csv.DictReader(source), 2):
            row = {key: value.strip() for key, value in record.items()}
            day, rep = row["date"], row["grpvar"]
            try:
                parsed = date.fromisoformat(day)
                consistent = parsed.isoformat() == day and parsed.year == int(row["year"])
            except ValueError:
                consistent = False
            if not consistent:
                audit("date_or_year", [number])
                continue
            if rep in MISSING:
                audit("missing_repertoire", [number])
                continue
            groups[day, rep].append((number, row))
            years[rep].add(parsed.year)
    return groups, years


def eligible_edges(rows, audit):
    clans = {row["clan_name"] for _, row in rows}
    places = {row["loc"] for _, row in rows}
    if len(clans) != 1 or not clans <= MARKS.keys() or len(places) != 1 or places & MISSING:
        audit("clan_or_area", [number for number, _ in rows])
        return None
    suffixes = [re.findall(r"[0-9]+", row["coda_number"]) for _, row in rows]
    keys = [int(digits[-1]) for digits in suffixes if digits]
    if len(keys) != len(rows) or len(set(keys)) != len(rows):
        audit("missing_or_tied_order", [number for number, _ in rows])
        return None
    quarter = len(rows) // 4
    if quarter < 4:
        audit("fewer_than_16", [number for number, _ in rows])
        return None
    ordered = [row for _, row in sorted(zip(keys, rows))]
    early, late = ordered[:quarter], ordered[-quarter:][::-1]
    same = ({number for number, _ in early} == {number for number, _ in rows[:quarter]}
            and {number for number, _ in late} == {number for number, _ in rows[-quarter:]})
    audit("middle", [number for number, _ in ordered[quarter:-quarter]])
    return clans.pop(), early, late, same


def counted(edge, audit):
    result = defaultdict(list)
    for number, row in edge:
        try:
            count = int(row["nclicks"])
        except ValueError:
            count = 0
        if not 3 <= count <= 10:
            audit("click_count", [number])
        elif row["coda_type"] in MISSING:
            audit("missing_type", [number])
        else:
            result[count].append((number, row["coda_type"]))
    return result


def match(groups, audit):
    matches = []
    for (day, rep), rows in sorted(groups.items()):
        edges = eligible_edges(rows, audit)
        if edges is None:
            continue
        clan, opening, closing, same = edges
        left, right = counted(opening, audit), counted(closing, audit)
        own = set(MARKS[clan].split())
        wide = own | set(ADDITIONS.get(clan, "").split())
        for count in sorted(left.keys() | right.keys()):
            first, last = left[count], right[count]
            matched = min(len(first), len(last))
            audit("unpaired_open", [n for n, _ in first[matched:]])
            audit("unpaired_close", [n for n, _ in last[matched:]])
            for (a, x), (b, y) in zip(first, last):
                matches.append((day, rep, clan, count, a, b, x in own, y in own,
                                x in wide, y in wide, same))
    return matches


def mean(values):
    return sum(values, Fraction()) / len(values)


def annual(matches, index):
    days = defaultdict(list)
    reps = defaultdict(list)
    for row in matches:
        reps[row[:2]].append(int(row[index]))
    for (day, _), marks in reps.items():
        days[day].append(mean(marks))
    years = defaultdict(list)
    for day, rates in days.items():
        years[int(day[:4])].append(mean(rates))
    return {year: mean(rates) for year, rates in years.items()}


def components(years_by_rep):
    connected = {}
    for years in years_by_rep.values():
        union = set(years)
        for year in years:
            union.update(connected.get(year, ()))
        for year in union:
            connected[year] = union
    return {year: min(block) for year, block in connected.items()}


def sensitivity(matches, index=6):
    early, late = annual(matches, index), annual(matches, index + 1)
    return float(mean(list(early.values())) - mean(list(late.values()))) if early else None


def comparison(matches, years_by_rep):
    early, late = annual(matches, 6), annual(matches, 7)
    if not early:
        return None
    blocks = defaultdict(Fraction)
    group = components(years_by_rep)
    for year in early:
        blocks[group[year]] += early[year] - late[year]
    weights = [float(value) for _, value in sorted(blocks.items()) if value]
    observed = float(sum(blocks.values()) / len(early))
    size = len(weights)
    if size <= 16:
        signs = product((-1, 1), repeat=size)
        null = [sum(w * s for w, s in zip(weights, draw)) / len(early) for draw in signs]
    else:
        rng = random.Random(260111)
        null = [observed]
        for _ in range(65535):
            null.append(sum(w * rng.choice((-1, 1)) for w in weights) / len(early))
    return {
        "opening": float(mean(list(early.values()))), "closing": float(mean(list(late.values()))),
        "contrast": observed, "blocks": len(blocks), "informative": size, "reference_size": len(null),
        "upper": sum(value >= observed - 1e-12 for value in null) / len(null),
        "lower": sum(value <= observed + 1e-12 for value in null) / len(null),
    }


def overview(matches):
    return {
        "pairs": len(matches), "dates": len({row[0] for row in matches}),
        "rep_days": len({row[:2] for row in matches}), "repertoires": len({row[1] for row in matches}),
        "years": len({row[0][:4] for row in matches}), "clans": len({row[2] for row in matches}),
        "opening_only": sum(row[6] and not row[7] for row in matches),
        "closing_only": sum(row[7] and not row[6] for row in matches),
        "both": sum(row[6] and row[7] for row in matches),
        "neither": sum(not row[6] and not row[7] for row in matches),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path, help="Optional private output for all pairs and omitted rows")
    args = parser.parse_args()
    excluded = defaultdict(list)

    def audit(reason, numbers):
        excluded[reason].extend(numbers)

    groups, years = read_rows(args.input, audit)
    pairs = match(groups, audit)
    report = overview(pairs)
    report["input_rows"] = sum(map(len, groups.values())) + len(excluded["date_or_year"]) + len(excluded["missing_repertoire"])
    report["exclusions"] = {reason: len(rows) for reason, rows in excluded.items() if rows}
    core = comparison(pairs, years)
    report["primary"] = core
    by_clan = {clan: [row for row in pairs if row[2] == clan] for clan in sorted({r[2] for r in pairs})}
    report["by_clan"] = {clan: dict(overview(rows), contrast=sensitivity(rows))
                         for clan, rows in by_clan.items()}
    corroborated = [row for row in pairs if row[-1]]
    report["corroborated"] = dict(overview(corroborated), contrast=sensitivity(corroborated))
    report["wide_contrast"] = sensitivity(pairs, 8)
    report["omit_clan"] = {clan: sensitivity([row for row in pairs if row[2] != clan])
                           for clan in by_clan}
    report["omit_year"] = {year: sensitivity([row for row in pairs if row[0][:4] != year])
                           for year in sorted({row[0][:4] for row in pairs})}
    dates = Counter(row[0] for row in pairs)
    largest = min(dates, key=lambda day: (-dates[day], day)) if dates else None
    report["omit_largest_date"] = {
        "pairs_removed": dates[largest],
        "contrast": sensitivity([row for row in pairs if row[0] != largest]),
    }
    report["pair_digest"] = sha256(json.dumps(pairs, separators=(",", ":")).encode()).hexdigest()
    guards = [report["corroborated"]["contrast"], report["omit_largest_date"]["contrast"],
              *report["omit_clan"].values(), *report["omit_year"].values()]
    report["verdict"] = "UNRESOLVED"
    if core and core["informative"] >= 10 and core["contrast"] != 0:
        direction = 1 if core["contrast"] > 0 else -1
        if core["upper" if direction > 0 else "lower"] <= 0.05 and all(
            value is not None and direction * value > 0 for value in guards
        ):
            report["verdict"] = "OPENING_EXCESS" if direction > 0 else "CLOSING_EXCESS"
    if args.cases:
        cases = {"columns": ["date", "repertoire", "clan", "clicks", "opening_csv_row",
                             "closing_csv_row", "opening_own", "closing_own",
                             "opening_wide", "closing_wide", "edge_order_corroborates"],
                 "pairs": pairs, "excluded_csv_rows": {key: sorted(val) for key, val in excluded.items()}}
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
