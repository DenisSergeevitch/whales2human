"""Independently reconstruct the labels, eligible pairs and their scores."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
from itertools import combinations, product
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from openpyxl import load_workbook


def read_catalogue(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    )
    catalog = {}
    observations = defaultdict(list)
    gap_counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            number = int(row["codaNUM2018"])
            if not 1 <= number <= 4930:
                continue
            assert number not in catalog
            d, m, y = map(int, row["Date"].split("/"))
            day = date(y, m, d)
            clicks = int(row["nClicks"])
            gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, clicks))
            valid = 2 <= clicks <= 10 and all(g.is_finite() and g > 0 for g in gaps)
            if valid:
                gap_counts[day, gaps] += 1
            ident = row["IDN"]
            unit = row["Unit"]
            kind = row["CodaType"]
            catalog[number] = (unit, ident, day, kind.strip(), clicks, gaps if valid else None)
            if (row["Clan"] == "EC1" and "NOISE" not in kind.upper()
                and len(ident) == 4 and all(c in "0123456789" for c in ident)
                and ident not in ("0000", "9999")):
                observations[unit, ident, day].append(number)
    return catalog, observations, gap_counts


def spent_cells(observations):
    annual = defaultdict(set)
    membership = defaultdict(set)
    for (unit, ident, day), numbers in observations.items():
        if len(numbers) >= 3:
            annual[unit, ident, day.year].add(day)
            membership[unit, day.year].add(ident)
    used = set()
    for unit, target, later in annual:
        for prior in range(2005, later - 1):
            if (unit, target, prior) in annual and len(membership[unit, prior]) > 1:
                used.update((unit, target, d) for d in annual[unit, target, later])
                for member in membership[unit, prior]:
                    used.update((unit, member, d) for d in annual[unit, member, prior])
    # Published T-2736 main panel, computed from S01 before the stricter join.
    assert len({d for _, _, d in used}) == 35
    assert sum(len(observations[cell]) for cell in used) == 1260
    return {cell for cell in used if cell[0] in ("F", "J", "U")}


def filled_profiles(catalog, observations, gap_counts, panel, workbook, s01_types, crosswalk):
    assert hashlib.sha256(workbook.read_bytes()).hexdigest() == (
        "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
    )
    candidate_keys = {key for cell in panel for key in observations[cell]}
    book = load_workbook(workbook, data_only=True, read_only=True)
    matches = Counter()
    admissible = {}
    accepted_aliases = Counter()
    remaining = Counter()
    equivalents = set(zip(
        ("1+3D", "7D", "61", "7I", "8I", "9I", "10I", "62", "1+31"),
        ("4D", "7D1", "6i", "7i", "8i", "9i", "10i", "6R", "1+32"),
    ))
    try:
        sheet = book["allcodas"].iter_rows(values_only=True)
        names = next(sheet)
        for row in sheet:
            key = row[0]
            if key not in candidate_keys:
                continue
            matches[key] += 1
            unit, ident, day, kind, clicks, gaps = catalog[key]
            if not gaps or not kind or gap_counts[day, gaps] != 1:
                continue
            values = dict(zip(names, row))
            rec = str(values["REC"] or "").strip()
            caller = str(values["IDN"]).removesuffix(".0")
            tag = str(values["ELKI2name"] or "").split()
            if (values["Date"] is None or values["Date"].date() != day
                or str(values["Unit"]).strip() != unit.strip()
                or caller != ident or values["nClicks"] != clicks
                or (not s01_types and not crosswalk and (not tag or tag[-1] != kind))
                or rec.upper() in ("", "0", "NA", "N/A", "NAN", "NULL", "NONE", "UNKNOWN")):
                continue
            try:
                observed = [Decimal(str(values[f"ICI{i}"])) for i in range(1, clicks)]
                agreed = all(
                    o.is_finite() and o > 0 and round(o, -g.as_tuple().exponent) == g
                    for o, g in zip(observed, gaps, strict=True)
                )
            except InvalidOperation:
                continue
            if agreed:
                other = tag[-1] if tag else "<missing>"
                if crosswalk and other != kind:
                    name = f"{kind} / {other}"
                    if (other, kind) not in equivalents:
                        remaining[name] += 1
                        continue
                    accepted_aliases[name] += 1
                admissible[key] = rec
    finally:
        book.close()
    result = defaultdict(list)
    for key, rec in admissible.items():
        if matches[key] == 1:
            unit, ident, day, kind, clicks, _ = catalog[key]
            result[unit, ident, day].append((rec, kind, clicks))
    return result, dict(accepted_aliases), dict(remaining)


def bundles(profiles, unit, a, b, early, late, five):
    result = []
    for day, caller in product((early, late), (a, b)):
        data = profiles.get((unit, caller, day), ())
        result.append([(rec, kind) for rec, kind, n in data if not five or n == 5])
    return result


def support(samples):
    return [len(rows) for rows in samples], [len({rec for rec, _ in rows}) for rows in samples]


def probabilities(samples, pooled):
    tally = Counter(kind for _, kind in samples)
    if pooled:
        return {kind: Fraction(n, len(samples)) for kind, n in tally.items()}
    files = Counter(rec for rec, _ in samples)
    return {
        kind: sum(Fraction(1, len(files) * files[rec]) for rec, label in samples if label == kind)
        for kind in tally
    }


def costs(samples, pooled=False):
    if min(map(len, samples)) < 3:
        return None
    shapes = [probabilities(s, pooled) for s in samples]

    def h(i, j):
        a, b = shapes[i], shapes[j]
        coefficient = math.fsum(math.sqrt(x * b[k]) for k, x in a.items() if k in b)
        if a == b:
            return 0.0
        return math.sqrt(max(0, 1 - coefficient))

    own, swapped = (h(0, 2) + h(1, 3)) / 2, (h(0, 3) + h(1, 2)) / 2
    return own, swapped, swapped - own


def collect_cases(panel, profiles, five):
    histories = defaultdict(lambda: defaultdict(set))
    for unit, ident, day in panel:
        histories[unit][ident].add(day)
    cases = {}
    for unit, callers in histories.items():
        for a, b in combinations(sorted(callers), 2):
            for early, late in combinations(sorted(callers[a] & callers[b]), 2):
                if late.year < early.year + 2:
                    continue
                all_rows = bundles(profiles, unit, a, b, early, late, five)
                ea, eb, la, lb = ({rec for rec, _ in rows} for rows in all_rows)
                common = [ea & eb, ea & eb, la & lb, la & lb]
                shared = [[p for p in rows if p[0] in c] for c, rows in zip(common, all_rows)]
                full_calls, full_recs = support(all_rows)
                shared_calls, shared_recs = support(shared)
                cases[unit, a, b, str(early), str(late)] = {
                    "full": costs(all_rows), "pooled": costs(all_rows, True), "shared": costs(shared),
                    "full_calls": full_calls, "shared_calls": shared_calls,
                    "full_recordings": full_recs, "shared_recordings": shared_recs,
                    "changed_profiles": [
                        probabilities(f, False) != probabilities(s, False)
                        for f, s in zip(all_rows, shared)
                    ] if min(shared_calls) >= 3 else None,
                }
    return cases


def weighted_cost(cases, arm):
    usable = {key: value[arm] for key, value in cases.items() if value[arm] is not None}
    if not usable:
        return None
    dyads = {k[:3] for k in usable}
    year_groups = {k[:3] + (k[3][:4], k[4][:4]) for k in usable}
    date_replicates = Counter(k[:3] + (k[3][:4], k[4][:4]) for k in usable)
    dyad_replicates = Counter(k[:3] for k in year_groups)
    unit_replicates = Counter(k[0] for k in dyads)
    weights = {
        key: Fraction(1, len(unit_replicates) * unit_replicates[key[0]]
                      * dyad_replicates[key[:3]] * date_replicates[key[:3] + (key[3][:4], key[4][:4])])
        for key in usable
    }
    assert sum(weights.values()) == 1
    return [math.fsum(weights[key] * usable[key][i] for key in usable) for i in range(3)]


def check_recount(expected, stored):
    score = {(r["unit"], *r["callers"], *r["days"]): r for r in stored}
    assert expected.keys() == score.keys()
    largest = 0.0
    for key, check in expected.items():
        for name, value in check.items():
            actual = score[key][name]
            if name.endswith(("calls", "recordings", "profiles")) or value is None or actual is None:
                assert actual == value, (key, name, actual, value)
            else:
                errors = [abs(x - y) for x, y in zip(value, actual, strict=True)]
                assert max(errors) <= 1e-10, (key, name, actual, value)
                assert (value[2] > 1e-12, value[2] < -1e-12) == (actual[2] > 1e-12, actual[2] < -1e-12)
                largest = max(largest, max(errors))
    return largest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--private-dir", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--s01-types", action="store_true")
    modes.add_argument("--crosswalk", action="store_true")
    args = parser.parse_args()
    catalog, observations, gap_counts = read_catalogue(args.catalogue)
    panel = spent_cells(observations)
    profiles, aliases, remaining = filled_profiles(
        catalog, observations, gap_counts, panel, args.workbook, args.s01_types, args.crosswalk
    )
    all_cases = collect_cases(panel, profiles, False)
    five_cases = collect_cases(panel, profiles, True)
    with TemporaryDirectory(dir=args.private_dir) as temp:
        private_cases = Path(temp) / "pairs.json"
        command = [
            sys.executable, "-I", str(Path(__file__).with_name("score.py")),
            str(args.catalogue), str(args.workbook), "--cases", str(private_cases),
        ]
        if args.s01_types:
            command.append("--s01-types")
        if args.crosswalk:
            command.append("--crosswalk")
        report = json.loads(subprocess.check_output(command, text=True))
        original = json.loads(private_cases.read_text(encoding="utf-8"))
    largest = max(check_recount(all_cases, original["all"]), check_recount(five_cases, original["five"]))
    assert sum(map(len, profiles.values())) == report["coverage"]["linked_calls"]
    assert aliases == report["coverage"]["crosswalk_aliases"]
    assert remaining == report["coverage"]["remaining_label_disagreements"]
    if args.crosswalk:
        print(f"Crosswalk verified: {sum(aliases.values())} aliases, "
              f"{sum(remaining.values())} remaining disagreements.")
    all_on_five = {k: all_cases[k] for k, case in five_cases.items() if case["shared"] is not None}
    for name, cases in (("all_lengths", all_cases), ("five_click", five_cases),
                        ("all_lengths_on_five", all_on_five)):
        matched = {k: v for k, v in cases.items() if v["shared"] is not None}
        summary = report[name]
        assert summary["matched_cases_with_calls_removed"] == sum(
            r["full_calls"] != r["shared_calls"] for r in matched.values()
        )
        assert summary["matched_cases_with_profiles_changed"] == sum(
            any(r["changed_profiles"]) for r in matched.values()
        )
        assert summary["matched_cases_with_margin_changed"] == sum(
            abs(r["shared"][2] - r["full"][2]) > 1e-12 for r in matched.values()
        )
        for subset, arm, field in (
            (matched, "shared", "shared"), (matched, "full", "matched_full"),
            (matched, "pooled", "matched_pooled"), (cases, "full", "all_full"),
        ):
            values = weighted_cost(subset, arm)
            scored = report[name][field]["weighted"]
            if values is None:
                assert scored is None
            else:
                errors = [abs(x - y) for x, y in zip(values, scored, strict=True)]
                assert max(errors) <= 1e-10
                largest = max(largest, max(errors))
            for unit, unit_scores in summary[field]["by_unit"].items():
                unit_cases = {k: v for k, v in subset.items() if k[0] == unit}
                independent_scores = weighted_cost(unit_cases, arm)
                assert max(abs(x - y) for x, y in zip(unit_scores, independent_scores, strict=True)) <= 1e-10
    print(f"Independent check passed: {len(all_cases)} all-length and {len(five_cases)} five-click "
          f"opportunities, maximum absolute discrepancy {largest:.3g}.")


if __name__ == "__main__":
    main()
