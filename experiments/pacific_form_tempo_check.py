"""Independent S02 eligibility, contrast and forecast recount."""

import argparse
from collections import defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
import json
from math import fsum, isclose, log
from pathlib import Path


def average(values):
    values = list(values)
    return fsum(values) / len(values)


def observations(path, retain_repeats):
    if hashlib.sha256(path.read_bytes()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise ValueError("Input must be Pacific v2")
    groups, encountered, repertoires = defaultdict(list), set(), defaultdict(set)
    missing = {"", "NA", "#N/A", "NaN"}
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        columns = {name: i for i, name in enumerate(next(reader))}
        gap_columns = [columns[f"ICI{i}"] for i in range(1, 31)]
        for line, row in enumerate(reader, 2):
            day, year, clan, area, label, size, repertoire = (
                row[columns[name]].strip()
                for name in ("date", "year", "clan_name", "loc", "coda_type", "nclicks", "grpvar")
            )
            if len(day) != 10 or date.fromisoformat(day).year != int(year):
                continue
            if not clan in ("FP", "REG", "SH", "PO", "PALI", "RI", "SI") or {area, label} & missing:
                continue
            count = int(size)
            if not 3 <= count <= 10:
                continue
            try:
                gaps = tuple(Decimal(row[i]) for i in gap_columns[:count - 1])
            except InvalidOperation:
                continue
            extras = tuple(Decimal(row[i]) for i in gap_columns[count - 1:] if row[i].strip() not in missing)
            if any(not gap.is_finite() or gap <= 0 for gap in gaps) or any(extra != 0 for extra in extras):
                continue
            if (day, gaps) in encountered and not retain_repeats:
                continue
            encountered.add((day, gaps))
            if repertoire not in missing:
                repertoires[repertoire].add(year)
            groups[day, clan, area, (count, label)].append((line, log(float(sum(gaps) / len(gaps)))))
    print("recount repertoires and cross-year repertoires", len(repertoires),
          sum(len(years) > 1 for years in repertoires.values()))
    cells = defaultdict(dict)
    for (*context, form), calls in groups.items():
        if len(calls) >= 2:
            periods = sorted(period for _, period in calls)
            lo, hi = (len(periods) - 1) // 2, len(periods) // 2
            cells[tuple(context)][form] = (periods[lo] + periods[hi]) / 2, [line for line, _ in calls]
    out = {}
    for context, forms in cells.items():
        for short, (a, a_lines) in forms.items():
            for long, (b, b_lines) in forms.items():
                if short[0] < long[0]:
                    out[(*context, short, long)] = (
                        log((long[0] - 1) / (short[0] - 1)), b - a, (a_lines, b_lines)
                    )
    return out


def pair_average(contrasts):
    per_date, per_clan = defaultdict(list), defaultdict(list)
    dates = {key[0] for key in contrasts}
    if len(dates) < 3 or len({day[:4] for day in dates}) < 2:
        return None
    for (day, clan, *_), delta in contrasts.items():
        per_date[clan, day].append(delta)
    for (clan, _), values in per_date.items():
        per_clan[clan].append(average(values))
    return average(average(values) for values in per_clan.values())


def rebuild(outcomes):
    by_pair = defaultdict(dict)
    for key, (_, delta, _) in outcomes.items():
        by_pair[key[3:]][key[:3]] = delta
    folds, result = {}, {}
    for key, (x, y, lines) in outcomes.items():
        day, clan, _, short, long = key
        year, contrasts = day[:4], by_pair[short, long]
        transfer = pair_average({
            donor: delta for donor, delta in contrasts.items() if donor[0][:4] != year and donor[1] != clan
        })
        if transfer is None:
            continue
        local = pair_average({
            donor: delta for donor, delta in contrasts.items() if donor[0][:4] != year and donor[1] == clan
        })
        if (year, clan) not in folds:
            numerator, denominator = defaultdict(list), defaultdict(list)
            for donor, (dx, dy, _) in outcomes.items():
                if donor[0][:4] != year and donor[1] != clan:
                    numerator[donor[0]].append(dx * dy)
                    denominator[donor[0]].append(dx * dx)
            folds[year, clan] = fsum(map(average, numerator.values())) / fsum(map(average, denominator.values()))
        result[key] = y, transfer, x * folds[year, clan], local, lines
    return result


def verify(result, audit):
    source = {
        (*key[:3], tuple(key[3]), tuple(key[4])): (y, transfer, length, local, tuple(lines))
        for key, y, transfer, length, local, lines in json.loads(audit.read_text(encoding="utf-8"))
    }
    if result.keys() != source.keys():
        raise ValueError("Target keys differ")
    error = 0.0
    for key, (y, pair, length, local, lines) in result.items():
        ref = source[key]
        if lines != ref[-1]:
            raise ValueError("Target source rows differ")
        for a, b in zip((y, pair, length, local), ref):
            if a is None and b is None:
                continue
            if a is None or b is None or not isclose(a, b, abs_tol=1e-12, rel_tol=0):
                raise ValueError("Contrast or predictor differs")
            error = max(error, abs(a - b))
    print("target keys, source rows and forecasts agree", len(source), "maximum difference", error)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--compare-audit", type=Path)
    parser.add_argument("--retain-repeats", action="store_true")
    args = parser.parse_args()
    outcomes = observations(args.input, args.retain_repeats)
    result = rebuild(outcomes)
    scores = defaultdict(list)
    for (day, *_), (actual, pair, length, _, _) in result.items():
        scores[day].append((abs(actual - pair), abs(actual - length), abs(actual)))
    per_date = [tuple(map(average, zip(*daily))) for daily in scores.values()]
    print("recount eligible, supported, dates", len(outcomes), len(result), len(scores))
    print("recount transfer, length, zero losses", tuple(map(average, zip(*per_date))))
    if args.compare_audit:
        verify(result, args.compare_audit)


if __name__ == "__main__":
    main()
