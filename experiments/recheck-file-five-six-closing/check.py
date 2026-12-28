"""Independent recount of the registered S782M coverage gate."""

import argparse
import csv
import io
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path


def recount(table):
    raw = table.read_bytes()
    if sha256(raw).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
        raise SystemExit("Wrong S782M release")

    entries = []
    for i, row in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 2):
        try:
            length = int(row["nclicks"])
            if length not in range(3, 11):
                continue
            day = date(int(row["year"]), int(row["month"]), int(row["day"]))
            gaps = tuple(Fraction(row[f"ICI{j}"]) for j in range(1, length))
        except ValueError:
            continue
        if not all(gap > 0 for gap in gaps):
            continue
        area, repertoire, file, label = (row["loc"], row["grpvar"], row["file"], row["codatype"])
        if area and repertoire and file and label:
            entries.append((i, (day, area, repertoire), file, (length, label), row["codacontam"], gaps))
    multiplicity = Counter((visit[:2], gaps) for _, visit, _, _, _, gaps in entries)
    source = [
        entry for entry in entries if multiplicity[entry[1][:2], entry[-1]] == 1
    ]

    # Invert the forms into file sets, then count file pairs with two lengths.
    parent_labels = defaultdict(set)
    files_in_visit = defaultdict(set)
    for _, visit, file, form, _, _ in source:
        parent_labels[visit, form].add(file)
        files_in_visit[visit].add(file)
    lengths_by_pair = defaultdict(set)
    for (visit, (length, _)), files in parent_labels.items():
        for pair in combinations(sorted(files), 2):
            lengths_by_pair[visit, pair].add(length)
    parent = {key for key, lengths in lengths_by_pair.items() if len(lengths) >= 2}
    visits = {visit for visit, _ in parent}
    parent_counts = (len({v[0] for v in visits}), len(parent), len(visits))
    if parent_counts != (47, 174, 49):
        raise SystemExit(f"Parent coverage changed: {parent_counts}")

    clean = [
        (i, visit, file, form, gaps)
        for i, visit, file, form, flag, gaps in source
        if visit in visits and form[0] in (5, 6) and flag == "clean"
    ]
    five_index = defaultdict(set)
    for _, visit, _, (length, _), gaps in clean:
        if length == 5:
            five_index[visit].add(gaps)
    suspects = set()
    for i, visit, _, (length, _), gaps in clean:
        if length == 6:
            clicks = [Fraction(0)]
            for gap in gaps:
                clicks.append(clicks[-1] + gap)
            for retained in combinations(clicks, 5):
                reduced = tuple(b - a for a, b in zip(retained, retained[1:]))
                if any(max(abs(a - b) for a, b in zip(reduced, five)) <= Fraction(3, 1000)
                       for five in five_index[visit]):
                    suspects.add(i)
                    break

    def pair_support(drop):
        by_label = defaultdict(lambda: defaultdict(set))
        for i, visit, file, form, _ in clean:
            if i not in drop:
                by_label[visit, form][file].add(i)
        shared = defaultdict(lambda: defaultdict(set))
        for (visit, (length, label)), files in by_label.items():
            qualifying = sorted(file for file, rows in files.items() if len(rows) >= 2)
            for first, second in combinations(qualifying, 2):
                shared[visit, first, second][length, label].update(files[first] | files[second])
        coverage = defaultdict(Counter)
        used_rows = defaultdict(set)
        accepted = {}
        for visit in sorted(visits):
            region = visit[1]
            for first, second in combinations(sorted(files_in_visit[visit]), 2):
                coverage[region]["candidate_pairs"] += 1
                key = visit, first, second
                cells = shared.get(key, {})
                observed = {length for length, _ in cells}
                for missing in {5, 6} - observed:
                    coverage[region][{5: "missing_fives", 6: "missing_sixes"}[missing]] += 1
                if not observed:
                    coverage[region]["missing_both"] += 1
                if observed == {5, 6}:
                    accepted[key] = set().union(*cells.values())
                    coverage[region]["pairs"] += 1
                    for (length, _), rows in cells.items():
                        coverage[region][f"type_uses_{length}"] += 1
                        coverage[region][f"call_uses_{length}"] += len(rows)
                        used_rows[region, length].update(rows)
        for region, counts in coverage.items():
            matching = {visit for visit, _, _ in accepted if visit[1] == region}
            counts["visits"] = len(matching)
            counts["dates"] = len({visit[0] for visit in matching})
            for length in (5, 6):
                counts[f"distinct_calls_{length}"] = len(used_rows[region, length])
        return accepted, coverage

    pairs, coverage = pair_support(set())
    screened, screened_coverage = pair_support(suspects)
    print("Parent guard:", *parent_counts, "(dates, pairs, visits)")
    print("Clean rows:", dict(sorted(Counter(form[0] for _, _, _, form, _ in clean).items())))
    print("Possible extra-click sixes:", len(suspects))
    dates = {visit[0] for visit, _, _ in pairs}
    support = len(dates), len(pairs), len(screened)
    for region, counts in sorted(coverage.items()):
        print("Primary", region, dict(sorted(counts.items())))
    for region, counts in sorted(screened_coverage.items()):
        print("Screened", region, dict(sorted(counts.items())))
    if support != (5, 9, 9) or suspects or pairs != screened or coverage != screened_coverage:
        raise SystemExit(f"Unexpected coverage: {support}")
    print("CHECK PASSED: 5 dates, 9 eligible pairs, both panels; coverage_only")
    return pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--cases", action="store_true", help="print private file and source row locators")
    args = parser.parse_args()
    pairs = recount(args.table)
    if args.cases:
        for (visit, first, second), rows in sorted(pairs.items()):
            print("case", *visit, first, second, *sorted(rows))
