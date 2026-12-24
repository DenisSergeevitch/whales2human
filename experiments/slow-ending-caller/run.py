"""Conditional caller comparison for slowly ending historical S01 codas."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from math import isfinite, log
from pathlib import Path
from statistics import fmean, median

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
LIMIT = log(1.30)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the pinned S01 DominicaCodas.csv")
    cases, counts, vectors = [], Counter(), Counter()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            date = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
            if not 2005 <= date.year <= 2012:
                counts["outside historical years"] += 1
                continue
            count = int(row["nClicks"])
            if not 4 <= count <= 10:
                counts["outside click counts"] += 1
                continue
            try:
                gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, count))
            except ValueError:
                counts["invalid gaps"] += 1
                continue
            if not all(isfinite(gap) and gap > 0 for gap in gaps):
                counts["invalid gaps"] += 1
                continue
            day = date.isoformat()
            vectors[day, count, gaps] += 1
            cases.append((day, count, gaps, row["IDN"], row["Unit"], row["CodaType"]))
    strata = defaultdict(lambda: defaultdict(list))
    for day, count, gaps, caller, unit, kind in cases:
        if vectors[day, count, gaps] > 1:
            counts["repeated vectors"] += 1
        elif len(caller) != 4 or not caller.isdecimal() or caller in {"0000", "9999"}:
            counts["missing caller"] += 1
        elif len(unit) != 1 or not unit.isalpha() or not kind or "NOISE" in kind:
            counts["missing unit or type"] += 1
        else:
            strata[unit, kind, count][day].append((caller, gaps))
            counts["screened"] += 1
    return strata, counts


def geometry(calls):
    if len(calls) < 8:
        return None
    centers = tuple(map(median, zip(*(gaps for _, gaps in calls))))
    clean = [gaps for _, gaps in calls
             if all(abs(gap / center - 1) <= .5 for gap, center in zip(gaps, centers))]
    if len(clean) < 8:
        return None
    *opening, last = map(fmean, zip(*clean))
    return max(opening) < 1.30 * min(opening) and last > 1.30 * median(opening)


def features(calls):
    by_id = defaultdict(list)
    for caller, gaps in calls:
        pace = median(gaps[:-1])
        by_id[caller].append((log(pace), log(gaps[-1] / pace)))
    return by_id


def centers(by_id):
    return {caller: tuple(map(fmean, zip(*xy))) for caller, xy in by_id.items()
            if len(xy) >= 2}


def slope(training):
    products, squares = [], []
    for by_id in training.values():
        for xy in by_id.values():
            x_mean, y_mean = map(fmean, zip(*xy))
            products.append(fmean((x - x_mean) * (y - y_mean) for x, y in xy))
            squares.append(fmean((x - x_mean) ** 2 for x, _ in xy))
    denominator = sum(squares)
    return sum(products) / denominator if denominator else 0.0


def pair_predictions(calls, training, beta):
    for first, second in combinations(sorted(calls), 2):
        residuals = []
        for by_id in training.values():
            if first in by_id and second in by_id:
                x_a, y_a = by_id[first]
                x_b, y_b = by_id[second]
                residuals.append(y_a - y_b - beta * (x_a - x_b))
        if len(residuals) >= 2:
            x_a, _ = calls[first]
            x_b, _ = calls[second]
            baseline = beta * (x_a - x_b)
            yield first, second, baseline, baseline + median(residuals)


def score(strata, earlier=False):
    counts = Counter()
    losses, gains, identities, scored_calls = defaultdict(list), defaultdict(list), set(), defaultdict(set)
    dates = defaultdict(set)
    misses = []
    for stratum, daily in sorted(strata.items()):
        shapes = {day: geometry(calls) for day, calls in daily.items()}
        counts["screened strata"] += 1
        for day, shape in shapes.items():
            counts["stratum-dates with calls"] += 1
            dates["screened"].add(day)
            if shape is not None:
                counts["geometry evaluable"] += 1
                dates["geometry evaluable"].add(day)
            if shape:
                counts["geometry slow"] += 1
                dates["geometry slow"].add(day)
        tables = {day: features(calls) for day, calls in daily.items()}
        summaries = {day: centers(by_id) for day, by_id in tables.items()}
        for day, calls in sorted(summaries.items()):
            train_days = [d for d in sorted(daily) if d != day and (not earlier or d < day)]
            marks = [shapes[d] for d in train_days if shapes[d] is not None]
            if len(marks) < 2:
                continue
            counts["two evaluable training dates"] += 1
            dates["two evaluable training dates"].add(day)
            if sum(marks) * 2 <= len(marks):
                continue
            counts["slow-qualified test stratum-dates"] += 1
            dates["slow-qualified"].add(day)
            counts["slow-qualified test calls"] += len(daily[day])
            counts["slow-qualified test days with slow observed geometry"] += bool(shapes[day])
            counts["slow-qualified test days with two callers"] += len(calls) >= 2
            if len(calls) >= 2:
                dates["two callers"].add(day)
            counts["pairs with enough test calls"] += len(calls) * (len(calls) - 1) // 2
            beta = slope({d: tables[d] for d in train_days})
            training = {d: summaries[d] for d in train_days}
            predictions = list(pair_predictions(calls, training, beta))
            changed = [(name, (*gaps[:-1], gaps[-1] * 10)) for name, gaps in daily[day]]
            if list(pair_predictions(centers(features(changed)), training, beta)) != predictions:
                raise ArithmeticError("Test last gap changed a forecast")
            for first, second, baseline, forecast in predictions:
                actual = calls[first][1] - calls[second][1]
                base_loss = abs(actual - baseline)
                caller_loss = abs(actual - forecast)
                gains[day].append(base_loss - caller_loss)
                losses[day].append((base_loss, caller_loss))
                counts["scored pair-days"] += 1
                identities.add((first, second))
                dates["scored"].add(day)
                scored_calls[day].update((stratum, name, i) for name in (first, second)
                                         for i in range(len(tables[day][name])))
                if base_loss <= caller_loss:
                    misses.append((day, *stratum, first, second, base_loss, caller_loss))
    return counts, dates, identities, losses, gains, scored_calls, misses


def summarize(result):
    counts, dates, identities, losses, gains, scored_calls, misses = result
    print("gate counts", dict(sorted(counts.items())))
    print("distinct dates", {key: len(days) for key, days in sorted(dates.items())})
    print("distinct scored caller pairs", len(identities))
    if not gains:
        print("Insufficient coverage: no scored caller pairs")
        return
    dated = {day: fmean(gains[day]) for day in sorted(gains)}
    means = list(dated.values())
    base, caller = map(fmean, zip(*(tuple(map(fmean, zip(*losses[day]))) for day in sorted(losses))))
    print(f"equal-date MAE baseline={base:.9f}, caller={caller:.9f}, gain={base-caller:.9f}")
    print("date gains", {d: round(gain, 9) for d, gain in dated.items()})
    print("date signs (gain, loss, tie)", sum(g > 0 for g in means), sum(g < 0 for g in means),
          sum(g == 0 for g in means), "non-improving pair-days", len(misses))
    print("scored calls on the largest date", max(map(len, scored_calls.values())))
    generator = random.Random(1388)
    draws = sorted(fmean(generator.choices(means, k=len(means))) for _ in range(10000))
    print(f"95% date bootstrap [{draws[250]:.9f}, {draws[9749]:.9f}]")
    if len(means) > 1:
        omission = [fmean(means[:i] + means[i+1:]) for i in range(len(means))]
        print(f"date omissions [{min(omission):.9f}, {max(omission):.9f}]")
    if len(means) < 6 or len(identities) < 2:
        print("Insufficient coverage for a decision")
    elif base and base - caller >= .05 * base and draws[250] > 0:
        print("Candidate gain")
    elif caller >= base:
        print("Directional prediction failed")
    else:
        print("Inconclusive gain")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--misses", type=Path)
    args = parser.parse_args()
    strata, counts = read(args.source)
    print("row inventory", dict(sorted(counts.items())))
    full = score(strata)
    print("Main comparison")
    summarize(full)
    if full[3]:
        largest = min(full[5], key=lambda day: (-len(full[5][day]), day))
        print("Remove largest scored date from all inputs")
        summarize(score({key: {day: calls for day, calls in daily.items() if day != largest}
                         for key, daily in strata.items()}))
        print("Earlier-only training")
        summarize(score(strata, earlier=True))
    if args.misses:
        with args.misses.open("w", encoding="utf-8", newline="") as handle:
            out = csv.writer(handle, lineterminator="\n")
            out.writerow(("date", "unit", "type", "clicks", "first_id", "second_id",
                          "baseline_error", "caller_error"))
            out.writerows(full[-1])


if __name__ == "__main__":
    main()
