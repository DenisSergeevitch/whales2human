"""Type-fixed comparison on spent S782M visits."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import combinations
from pathlib import Path


DIGEST = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("Unexpected S782M release")
    copies = defaultdict(list)
    exclusions = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), 2):
            exclusions["source_rows"] += 1
            try:
                length = int(row["nclicks"])
            except ValueError:
                exclusions["length"] += 1
                continue
            if not 3 <= length <= 10:
                exclusions["length"] += 1
                continue
            try:
                day = date(*(int(row[key]) for key in ("year", "month", "day")))
            except ValueError:
                exclusions["date"] += 1
                continue
            area, repertoire, file, label = (row[key] for key in ("loc", "grpvar", "file", "codatype"))
            if not all((area, repertoire, file, label)):
                exclusions["metadata"] += 1
                continue
            try:
                gaps = tuple(Decimal(row[f"ICI{j}"]) for j in range(1, length))
            except InvalidOperation:
                exclusions["intervals"] += 1
                continue
            if not all(gap.is_finite() and gap > 0 for gap in gaps):
                exclusions["intervals"] += 1
                continue
            copies[day, area, gaps].append((repertoire, file, (length, label), row["codacontam"], row_number))

    visits = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for (day, area, gaps), rows in copies.items():
        if len(rows) > 1:
            exclusions["duplicate_rows"] += len(rows)
            continue
        repertoire, file, form, flag, row_number = rows[0]
        visits[day, area, repertoire][file][form].append((gaps, flag, row_number))
        exclusions["parent_rows"] += 1

    used = set()
    guard_pairs = 0
    for visit, files in visits.items():
        for first, second in combinations(sorted(files), 2):
            if len({length for length, _ in files[first].keys() & files[second].keys()}) >= 2:
                guard_pairs += 1
                used.add(visit)
    guard_dates = len({visit[0] for visit in used})
    print(f"Parent guard: {guard_dates} dates, {guard_pairs} file pairs, {len(used)} visits")
    if (guard_dates, guard_pairs) != (47, 174):
        raise SystemExit("Parent guard reconstruction disagrees with T-1882")

    retained = {}
    for visit, files in visits.items():
        if visit not in used:
            exclusions["outside_parent_visits"] += sum(len(rows) for forms in files.values() for rows in forms.values())
            continue
        retained[visit] = {}
        for file, forms in files.items():
            retained[visit][file] = {}
            for (length, label), rows in forms.items():
                if length not in (5, 6):
                    exclusions["other_lengths_in_visits"] += len(rows)
                    continue
                clean = [(gaps, row_number) for gaps, flag, row_number in rows if flag == "clean"]
                exclusions[f"nonclean_{length}"] += len(rows) - len(clean)
                exclusions[f"clean_{length}"] += len(clean)
                if clean:
                    retained[visit][file][length, label] = clean
    print("Rows:", dict(sorted(exclusions.items())))
    return retained


def opportunities(visits, flagged=frozenset()):
    coverage = defaultdict(Counter)
    selected = defaultdict(set)
    accepted = {}
    for visit, files in sorted(visits.items()):
        eligible = {
            file: {
                form: [row for row in rows if row[1] not in flagged]
                for form, rows in forms.items()
            }
            for file, forms in files.items()
        }
        for first, second in combinations(sorted(eligible), 2):
            a, b = eligible[first], eligible[second]
            shared = sorted(form for form in a.keys() & b.keys() if min(len(a[form]), len(b[form])) >= 2)
            first_length = any(length == 5 for length, _ in shared)
            second_length = any(length == 6 for length, _ in shared)
            region = visit[1]
            coverage[region]["candidate_pairs"] += 1
            if not first_length:
                coverage[region]["missing_fives"] += 1
            if not second_length:
                coverage[region]["missing_sixes"] += 1
            if not first_length and not second_length:
                coverage[region]["missing_both"] += 1
            if not (first_length and second_length):
                continue
            accepted[visit, first, second] = {form: (a[form], b[form]) for form in shared}
            coverage[region]["pairs"] += 1
            for form in shared:
                length, _ = form
                coverage[region][f"type_uses_{length}"] += 1
                for _, row_number in a[form] + b[form]:
                    selected[region, length].add(row_number)
                    coverage[region][f"call_uses_{length}"] += 1
    for region, counts in sorted(coverage.items()):
        used = {visit for visit, _, _ in accepted if visit[1] == region}
        counts["visits"] = len(used)
        counts["dates"] = len({visit[0] for visit in used})
        for length in (5, 6):
            counts[f"distinct_calls_{length}"] = len(selected[region, length])
    return accepted, coverage


def print_coverage(name, pairs, coverage):
    visits = {visit for visit, _, _ in pairs}
    print(f"{name}: {len({v[0] for v in visits})} dates, {len(visits)} visits, {len(pairs)} pairs")
    for region, counts in sorted(coverage.items()):
        print(name, region, dict(sorted(counts.items())))


def print_cases(pairs):
    for (visit, first, second), eligible in sorted(pairs.items()):
        rows = sorted(row_number for sides in eligible.values() for side in sides for _, row_number in side)
        print("case", *visit, first, second, *rows)


def possible_extra_clicks(visits):
    tolerance = Decimal("0.003")
    flagged = set()
    for files in visits.values():
        fives = {
            gaps for forms in files.values() for (length, _), rows in forms.items()
            if length == 5 for gaps, _ in rows
        }
        for forms in files.values():
            for (length, _), rows in forms.items():
                if length != 6:
                    continue
                for gaps, row_number in rows:
                    deleted = [gaps[1:], gaps[:-1]]
                    for j in range(len(gaps) - 1):
                        deleted.append(gaps[:j] + (gaps[j] + gaps[j + 1],) + gaps[j + 2:])
                    if any(
                        all(abs(a - b) <= tolerance for a, b in zip(five, option))
                        for option in deleted for five in fives
                    ):
                        flagged.add(row_number)
    return flagged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--cases", action="store_true", help="print private file and source row locators")
    args = parser.parse_args()
    visits = load(args.table)
    pairs, coverage = opportunities(visits)
    print_coverage("Primary", pairs, coverage)
    flagged = possible_extra_clicks(visits)
    screened, screen_coverage = opportunities(visits, flagged)
    print(f"Possible extra-click sixes: {len(flagged)}")
    print_coverage("Screened", screened, screen_coverage)
    dates = Counter(visit[0] for visit, _, _ in pairs)
    if dates:
        busiest = max(dates.values())
        print(f"Omit busiest date: {len(dates) - 1} dates, {len(pairs) - busiest} pairs")
    if args.cases:
        print_cases(pairs)
    if len(dates) >= 8:
        raise SystemExit("Unexpected support for the pinned input: recheck the coverage gate")
    print("Verdict: coverage_only")


if __name__ == "__main__":
    main()
