"""Recount source masks, both library forecasts and exhaustive label tails."""
import csv
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations, product
from math import comb, fsum, isclose, log2
from pathlib import Path

ARMS = ("neither", "donors", "targets", "both")


def source(path):
    rows, coarse_count = [], 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        names = next(reader)
        ici = [i for i, label in enumerate(names) if label.removeprefix("ICI").isdigit()
               and label.startswith("ICI")]
        for raw in reader:
            record = dict(zip(names, raw))
            day = record["date"]
            if len(day) != 10:
                continue
            gaps = [Fraction(raw[i]) if raw[i] not in ("", "NA") else Fraction(0) for i in ici]
            positive = [1000 * gap for gap in gaps if gap > 0]
            coarse = ("1992-06-01" <= day <= "1993-04-30" and bool(positive)
                      and all((gap + Fraction(51, 1000)) % 5 < Fraction(102, 1000)
                              and gap % 5 != 5 - Fraction(51, 1000) for gap in positive))
            coarse_count += coarse
            area, clan = record["loc"], record["clan_name"]
            if area in ("", "#N/A") or clan in ("", "#N/A") or int(record["nclicks"]) < 5 or min(gaps[:4]) <= 0:
                continue
            ratios = [right / left for left, right in zip(gaps[:3], gaps[1:4])]
            code = sum(weight * (int(ratio >= Fraction(9, 10)) + int(ratio > Fraction(11, 10)))
                       for weight, ratio in zip((9, 3, 1), ratios))
            rows.append(((area, clan, int(day[:4])), day, code, coarse,
                         int(day[:4]) != int(record["year"])))
    return rows, coarse_count


def expected(total, successes, size):
    """Sum the hypergeometric probabilities by recurrence across attainable counts."""
    failures = total - successes
    lo, hi = max(0, size - failures), min(size, successes)
    weight = comb(successes, lo) * comb(failures, size - lo)
    normalizer = comb(total, size)
    terms = []
    for hits in range(lo, hi + 1):
        terms.append(weight / normalizer * log2((2 * size + 27) / (2 * hits + 1)))
        if hits < hi:
            weight = weight * (successes - hits) * (size - hits) // (
                (hits + 1) * (failures - size + hits + 1)
            )
    return fsum(terms)


def build(rows, clean, omit):
    cells = defaultdict(Counter)
    for cell, day, code, coarse, conflict in rows:
        if not ((clean and coarse) or (omit and conflict)):
            cells[cell][day, code] += 1
    return {cell: values for cell, values in cells.items() if values.total() >= 20}


def compare(donors, targets):
    costs = {}
    for cell in targets:
        area, clan, year = cell
        pools = []
        for label_mode in ("clan", "local"):
            hist = Counter()
            for (place, label, earlier), values in donors.items():
                match = (place != area and label == clan) if label_mode == "clan" else (place == area and label != clan)
                if earlier < year and match:
                    for (_, code), count in values.items():
                        hist[code] += count
            pools.append(hist)
        size = min(200, *(hist.total() for hist in pools))
        if size:
            costs[cell] = [[expected(hist.total(), hist[code], size) for code in range(27)] for hist in pools]
    return costs


def verify_panel(expected_panel, cells, targets, forecasts, omit=None):
    blocks = defaultdict(list)
    for cell in cells:
        key = cell[0], cell[2]
        if key != omit:
            blocks[key].append(cell)
    blocks = [sorted(block) for block in blocks.values() if len(block) > 1]
    roster = [cell for block in blocks for cell in block]
    day_sizes = Counter()
    for cell in roster:
        for (day, _), n in targets[cell].items():
            day_sizes[day] += n
    assert (len(roster), len(day_sizes), day_sizes.total()) == tuple(
        expected_panel[key] for key in ("cells", "dates", "calls"))
    if not blocks:
        return
    arrays = []
    for block in blocks:
        values = {}
        for source_cell in block:
            for assigned in block:
                clan, local = forecasts[assigned]
                values[source_cell, assigned] = fsum(
                    n * (local[code] - clan[code]) / day_sizes[day]
                    for (day, code), n in targets[source_cell].items()
                ) / len(day_sizes)
        arrays.append([sum(values[cell, assigned] for cell, assigned in zip(block, order))
                       for order in permutations(block)])
    values = [sum(pieces) for pieces in product(*arrays)]
    assert len(values) == expected_panel["denominator"]
    assert sum(value >= values[0] - 1e-12 for value in values) == expected_panel["numerator"]
    assert isclose(values[0], expected_panel["observed"], abs_tol=1e-12)
    assert isclose(fsum(values) / len(values), expected_panel["null"], abs_tol=1e-12)


def main():
    file = Path(sys.argv[1])
    runner = runpy.run_path(str(Path(__file__).with_name("score.py")))
    rows, mark_count = source(file)
    for omit in (False, True):
        primary = runner["analyze"](file, omit)
        assert primary["screen"]["coarse"] + (_coarse_conflicts(rows) if omit else 0) == mark_count == 2276
        uncut, cut = build(rows, False, omit), build(rows, True, omit)
        pairs = [(uncut, uncut), (cut, uncut), (uncut, cut), (cut, cut)]
        fits = {arm: (target, compare(donor, target)) for arm, (donor, target) in zip(ARMS, pairs)}
        common = set.intersection(*(set(forecast) for _, forecast in fits.values()))
        for arm, (targets, forecasts) in fits.items():
            days = {day for cell in forecasts for day, _ in targets[cell]}
            calls = sum(targets[cell].total() for cell in forecasts)
            assert (len(forecasts), len(days), calls) == tuple(
                primary["daily"][arm][key] for key in ("cells", "dates", "calls"))
            verify_panel(primary["natural"][arm], forecasts, targets, forecasts)
            verify_panel(primary["shared"][arm], common, targets, forecasts)
            for label, omission in primary["omissions"].items():
                area, year = label.split()
                verify_panel(omission["natural"][arm], forecasts, targets, forecasts, (area, int(year)))
                verify_panel(omission["shared"][arm], common, targets, forecasts, (area, int(year)))
        tail = primary["natural"]
        first, last = tail["neither"], tail["both"]
        label = "without conflicting year" if omit else "all dated rows"
        print(f"PASS {label}: {first['numerator']}/{first['denominator']} -> "
              f"{last['numerator']}/{last['denominator']}; supported={primary['supported']}; "
              f"dominant={primary['parts'].get('dominant', 'unavailable')}")


def _coarse_conflicts(rows):
    return sum(coarse and conflict for _, _, _, coarse, conflict in rows)


if __name__ == "__main__":
    main()
