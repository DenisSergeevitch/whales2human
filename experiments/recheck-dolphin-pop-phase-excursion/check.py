"""Recount the real-train test from worksheet 5 using offset-cell sorting."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, permutations, product
import json
from math import comb, factorial, isclose, sqrt
from pathlib import Path
from random import Random
from statistics import mean, median
from xml.etree import ElementTree
from zipfile import ZipFile


FILES = (
    ("Multi_male_pop_analysis.csv", "91c07b8798378ca399f3f566ab4828ffa23b46fc8322e89b5a660ebcec73369e"),
    ("full_dataset_for_linear_regression.csv", "1e23b874afab5f000a32af7793597803187d875afb645924574f9014f95331aa"),
    ("Moore_et_al_localised_pop_data_for_Proc_B.xlsx", "43ef72e826876e0ba4a49ff9b94926316bf70fab9ed8dbbe02288d2c79e64ffc"),
)


def worksheet(path):
    with ZipFile(path) as book:
        words = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
        shared = ["".join(cell.itertext()) for cell in words]
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet5.xml"))
    trains = defaultdict(list)
    for row in list(sheet.findall(".//{*}sheetData/{*}row"))[1:]:
        data = {}
        for cell in row.findall("{*}c"):
            value = cell.findtext("{*}v")
            if value is not None:
                column = cell.attrib["r"].rstrip("0123456789")
                data[column] = shared[int(value)] if cell.get("t") == "s" else value
        if set("ABCDE") <= data.keys():
            key = data["A"], int(data["D"])
            trains[key].append((Fraction(data["B"]), Fraction(data["C"])))
    return trains


def csv_series(path):
    trains = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            key = row["Alliance"], int(row["trains"])
            trains[key].append((Fraction(Decimal(row["male 1"])), Fraction(Decimal(row["male 2"]))))
    return trains


def offset_cell(a, b):
    breakpoints = sorted({x - y for x in a for y in b})
    for left, right in zip(breakpoints, breakpoints[1:]):
        middle = (left + right) / 2
        merged = sorted([(t, 0) for t in a] + [(t + middle, 1) for t in b])
        if all(first[1] != second[1] for first, second in zip(merged, merged[1:])):
            return True
    return False


def trend_score(a, b):
    time = [(x + y) / 2 for x, y in zip(a, b)]
    phase = [y - x for x, y in zip(a, b)]
    slope = phase[-1] / time[-1]
    residuals = [relative - elapsed * slope for elapsed, relative in zip(time[1:-1], phase[1:-1])]
    normalizer = time[-1] / (len(a) - 1)
    return round(sqrt(mean((residual / normalizer) ** 2 for residual in residuals)), 12)


def evaluate(pairs):
    a, b = [tuple(accumulate((0, *values))) for values in zip(*pairs)]
    return offset_cell(a, b), trend_score(a, b)


def permutations_by_half(pairs, rng):
    midpoint = len(pairs) // 2
    a, b = pairs[:midpoint], pairs[midpoint:]
    if factorial(len(pairs)) // comb(len(pairs), midpoint) <= 512:
        return (first + last for first, last in product(permutations(a), permutations(b)))
    return (tuple(rng.sample(a, len(a)) + rng.sample(b, len(b))) for _ in range(512))


def recount(trains):
    rng = Random(252601)
    rows = []
    for ordinal, ((alliance, key), pairs) in enumerate(trains.items(), 1):
        row = dict(n=len(pairs), ordinal=ordinal, train=key, alliance=alliance,
                   actual=None, comparator=None, status="short", feasible=0, total=0,
                   moving=0.0, ties=0, retained=None)
        if not all(value > 0 for pair in pairs for value in pair):
            row["status"] = "invalid"
        elif len(pairs) >= 4:
            allowed, actual = evaluate(pairs)
            row.update(actual=actual, status="no_alternation")
            if allowed:
                total, distribution = 0, []
                for order in permutations_by_half(pairs, rng):
                    total += 1
                    feasible, score = evaluate(order)
                    if feasible:
                        distribution.append(score)
                mode = max(Counter(distribution).values(), default=0)
                moving = Fraction(len(distribution) - mode, len(distribution)) if distribution else Fraction(0)
                row.update(status="mobile" if moving >= Fraction(1, 5) and len(distribution) >= 2 else "immobile",
                           total=total, feasible=len(distribution), moving=float(moving), retained=distribution,
                           comparator=median(distribution) if distribution else None,
                           ties=distribution.count(actual))
        rows.append(row)
    return rows


def aggregate(rows):
    counts = Counter(row["alliance"] for row in rows)
    if not counts:
        return dict(trains=0, alliances=0, actual=None, comparator=None, improvement=None, p=None)
    weights = [1 / (len(counts) * counts[row["alliance"]]) for row in rows]
    actual = sum(weight * row["actual"] for weight, row in zip(weights, rows))
    comparator = sum(weight * row["comparator"] for weight, row in zip(weights, rows))
    rng = Random(252602)
    null_wins = 0
    ordered = [row for alliance in counts for row in rows if row["alliance"] == alliance]
    for _ in range(999):
        draw = sum(rng.choice(row["retained"]) / (len(counts) * counts[row["alliance"]]) for row in ordered)
        null_wins += round(draw, 12) <= round(actual, 12)
    return dict(trains=len(rows), alliances=len(counts), intervals=sum(row["n"] for row in rows),
                actual=actual, comparator=comparator, improvement=comparator - actual, p=(null_wins + 1) / 1000)


def verify_cases(path, rows):
    expected = json.loads(path.read_text(encoding="utf-8"))["trains"]
    if len(expected) != len(rows):
        raise ValueError("Private cases differ in length")
    for want, found in zip(expected, rows):
        for field, value in found.items():
            if field == "retained" and value is not None:
                match = len(want[field]) == len(value) and all(
                    isclose(a, b, rel_tol=0, abs_tol=1e-12) for a, b in zip(want[field], value))
            elif isinstance(value, float):
                match = isclose(want[field], value, rel_tol=0, abs_tol=1e-12)
            else:
                match = want[field] == value
            if not match:
                raise ValueError(f"Private case differs at ordinal {found['ordinal']} field {field}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    for name, digest in FILES:
        if sha256((args.data / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {name}")
    xlsx = worksheet(args.data / FILES[2][0])
    paired = csv_series(args.data / FILES[0][0])
    # The workbook's within-alliance rank and the CSV's global train numbers differ.
    for (xlsx_key, xlsx_values), (csv_key, csv_values) in zip(xlsx.items(), paired.items(), strict=True):
        if xlsx_key[0] != csv_key[0] or len(xlsx_values) != len(csv_values):
            raise ValueError("Workbook and CSV differ by alliance or length at the same train rank")
    differences = [abs(a - b) for workbook, export in zip(xlsx.values(), paired.values())
                   for workbook_pair, export_pair in zip(workbook, export)
                   for a, b in zip(workbook_pair, export_pair)]
    if max(differences) > Fraction(1, 10**12):
        raise ValueError("Workbook and CSV paired IPIs differ by more than 1e-12 s")
    rows = recount(dict(zip(paired, xlsx.values(), strict=True)))
    if args.cases:
        verify_cases(args.cases, rows)
    eligible = [row for row in rows if row["status"] == "mobile"]
    exclusions = Counter(row["status"] for row in rows)
    print(json.dumps(dict(frame=[len(rows), sum(row["n"] for row in rows)], coverage=exclusions,
                          cases_agree=bool(args.cases), workbook_values_nonidentical=sum(d != 0 for d in differences),
                          max_workbook_difference_s=float(max(differences)), overall=aggregate(eligible),
                          dropping_RR=aggregate([row for row in eligible if row["alliance"] != "RR"]),
                          dropping_train_14=aggregate([row for row in eligible if row["ordinal"] != 14])),
                     indent=2))


if __name__ == "__main__":
    main()
