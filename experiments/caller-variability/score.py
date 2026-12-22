"""Compare fixed caller templates with shared and caller-specific spread."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from itertools import combinations, product
import json
from math import isfinite, log
from pathlib import Path
from random import Random
from statistics import fmean


DIGEST = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
KINDS = {"5R1", "1+1+3"}


def read_table(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S01 digest")
    cells = defaultdict(lambda: defaultdict(list))
    seen = set()
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), start=2):
            if not 1 <= int(row["codaNUM2018"]) <= 4930:
                counts["later_key"] += 1
                continue
            date = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
            if not 2005 <= date.year <= 2012 or int(row["nClicks"]) != 5:
                counts["date_or_length"] += 1
                continue
            gaps = tuple(float(row[f"ICI{idx}"]) for idx in range(1, 5))
            if not all(isfinite(gap) and gap > 0 for gap in gaps):
                counts["invalid_gap"] += 1
                continue
            day = date.isoformat()
            if (day, gaps) in seen:
                counts["exact_copy"] += 1
                continue
            seen.add((day, gaps))
            unit, kind, name = (row[field].strip() for field in ("Unit", "CodaType", "IDN"))
            if (len(unit) != 1 or not unit.isalpha() or kind not in KINDS
                    or len(name) != 4 or not name.isascii() or not name.isdigit()
                    or name in {"0000", "9999"}):
                counts["unit_type_or_name"] += 1
                continue
            cells[day, unit, kind][name].append((row_number, tuple(map(log, gaps))))
            counts["accepted"] += 1
    return cells, counts


def profiles(cells):
    daily = defaultdict(dict)
    for (day, unit, kind), names in cells.items():
        for name, rows in names.items():
            if len(rows) < 2:
                continue
            vectors = [vector for _, vector in rows]
            center = tuple(map(fmean, zip(*vectors)))
            squares = sum((x - m)**2 for vector in vectors for x, m in zip(vector, center))
            daily[unit, kind, name][day] = center, squares / (4 * (len(rows) - 1))
    return daily


def predict(vector, pair, centers, variances):
    losses = [
        4 * log(variance) + sum((x - m)**2 for x, m in zip(vector, center)) / variance
        for center, variance in zip(centers, variances)
    ]
    return tuple(name for name, loss in zip(pair, losses) if loss - min(losses) <= 1e-10)


def evaluate(cells, daily, omit=None, details=False):
    by_date_type = defaultdict(list)
    pairs = []
    decisions = []
    excluded = Counter()
    for (day, unit, kind), calls in sorted(cells.items()):
        if day == omit:
            continue
        if len(calls) < 2:
            excluded["one_name_cells"] += 1
            excluded["one_name_calls"] += sum(map(len, calls.values()))
            continue
        for pair in combinations(sorted(calls), 2):
            histories = [
                [values for date, values in daily[unit, kind, name].items()
                 if date not in (day, omit)]
                for name in pair
            ]
            if not all(histories):
                excluded["missing_history_pairs"] += 1
                excluded["missing_history_trials"] += sum(len(calls[name]) for name in pair)
                continue
            centers = [tuple(map(fmean, zip(*(m for m, _ in history)))) for history in histories]
            totals = [sum(s2 for _, s2 in history) for history in histories]
            common = fmean(total / len(history) for total, history in zip(totals, histories))
            individual = [max(1e-8, (total + 3 * common) / (len(history) + 3))
                          for total, history in zip(totals, histories)]
            baseline = [max(1e-8, common)] * 2
            credits = []
            for name in pair:
                hits = []
                for locator, vector in calls[name]:
                    picked = [predict(vector, pair, centers, scale)
                              for scale in (baseline, individual)]
                    hits.append([(name in picks) / len(picks) for picks in picked])
                    if details:
                        decisions.append([day, unit, kind, list(pair), locator, name,
                                          list(picked[0]), list(picked[1]), hits[-1]])
                credits.append(tuple(map(fmean, zip(*hits))))
            by_date_type[day, kind].append(tuple(map(fmean, zip(*credits))))
            pairs.append((day, unit, kind, *pair))
    type_scores = {key: tuple(map(fmean, zip(*rows))) for key, rows in by_date_type.items()}
    by_date = defaultdict(list)
    for (day, _), values in type_scores.items():
        by_date[day].append(values)
    date_scores = {day: tuple(map(fmean, zip(*rows))) for day, rows in by_date.items()}
    return date_scores, type_scores, pairs, decisions, excluded


def average(scores):
    return tuple(map(fmean, zip(*scores))) if scores else None


def swaps(date_scores):
    gains = [full - base for base, full in date_scores.values()]
    observed = sum(gains)
    if len(gains) <= 16:
        signs = product((-1, 1), repeat=len(gains))
        draws, offset = 2**len(gains), 0
    else:
        rng = Random(1501)
        draws, offset = 20000, 1
        signs = ([rng.choice((-1, 1)) for _ in gains] for _ in range(draws))
    upper = sum(sum(s * g for s, g in zip(row, gains)) >= observed - 1e-12 for row in signs)
    return ((upper + offset) / (draws + offset), draws)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, help="Private audit with call locators and decisions")
    args = parser.parse_args()
    cells, counts = read_table(args.source)
    daily = profiles(cells)
    dates, types, pairs, decisions, excluded = evaluate(cells, daily, details=True)
    date_counts = Counter(row[0] for row in decisions)
    largest = min(date_counts, key=lambda date: (-date_counts[date], date)) if dates else None
    deletions = {day: average(evaluate(cells, daily, omit=day)[0].values()) for day in dates}
    scores = average(dates.values())
    result = {
        "screening": counts, "exclusions": excluded,
        "dates": dates, "types": {kind: average([scores for (_, t), scores in types.items() if t == kind])
                                 for kind in sorted(KINDS)},
        "pair_days": len(pairs), "units": sorted({row[1] for row in pairs}),
        "names": len({name for pair in pairs for name in pair[3:]}),
        "trials": len(decisions), "unique_calls": len({row[4] for row in decisions}),
        "trial_counts_by_date": date_counts, "scores": scores, "deletions": deletions,
        "largest_date": largest, "swaps": swaps(dates) if dates else None,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.out:
        args.out.write_text(json.dumps(result | {"decisions": decisions}, sort_keys=True) + "\n",
                            encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
