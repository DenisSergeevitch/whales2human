"""Rebuild the S782M score and bound it under the frozen error models."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Context, Decimal as D, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN
import hashlib
from itertools import product
import json
from math import isfinite
from pathlib import Path

LOW = Context(prec=44, rounding=ROUND_FLOOR)
HIGH = Context(prec=44, rounding=ROUND_CEILING)
NEAR = Context(prec=44, rounding=ROUND_HALF_EVEN)
DIGEST = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
WIDTHS = tuple(map(D, ("0", "0.1", "0.25", "0.5", "1", "2", "5")))
THRESHOLD = D("1e-12")
BAD = {"", "NA", "#N/A", "N/A", "UNK", "UNKNOWN"}


@dataclass(frozen=True)
class Interval:
    low: D
    high: D

    @classmethod
    def point(cls, number):
        return cls(D(number), D(number))

    def __add__(self, other):
        return Interval(LOW.add(self.low, other.low), HIGH.add(self.high, other.high))

    def __sub__(self, other):
        return Interval(LOW.subtract(self.low, other.high), HIGH.subtract(self.high, other.low))

    def times_positive(self, other):
        assert self.low >= 0 and other.low >= 0
        return Interval(LOW.multiply(self.low, other.low), HIGH.multiply(self.high, other.high))

    def divide_positive(self, other):
        assert other.low > 0
        return Interval(
            LOW.divide(self.low, other.high if self.low >= 0 else other.low),
            HIGH.divide(self.high, other.low if self.high >= 0 else other.high),
        )

    def square(self):
        low = D(0) if self.low <= 0 <= self.high else min(
            LOW.multiply(self.low, self.low), LOW.multiply(self.high, self.high)
        )
        return Interval(low, max(HIGH.multiply(self.low, self.low), HIGH.multiply(self.high, self.high)))

    def log(self):
        return Interval(
            NEAR.next_minus(NEAR.ln(self.low)), NEAR.next_plus(NEAR.ln(self.high))
        )

    def floor(self, minimum):
        return Interval(max(self.low, minimum), max(self.high, minimum))

    def display(self):
        places = D("0.000000001")
        return [str(LOW.quantize(self.low, places)), str(HIGH.quantize(self.high, places))]


ZERO = Interval.point(0)
TWO = Interval.point(2)
SCALE = Interval.point("1.5")


def cohort(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S782M digest mismatch")
    seen = defaultdict(list)
    groups = defaultdict(list)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            counts["rows"] += 1
            if row["codacontam"].strip().lower() != "clean":
                counts["contamination"] += 1
                continue
            try:
                day = date(*(int(float(row[key].strip())) for key in ("year", "month", "day"))).isoformat()
            except (ValueError, OverflowError):
                counts["date"] += 1
                continue
            basin, kind = row["loc"].strip().upper(), row["codatype"].strip()
            if basin in BAD or kind.upper() in BAD:
                counts["label"] += 1
                continue
            try:
                clicks = float(row["nclicks"])
            except ValueError:
                counts["invalid_count"] += 1
                continue
            if not isfinite(clicks) or not clicks.is_integer():
                counts["invalid_count"] += 1
                continue
            if clicks != 4:
                counts["other_count"] += 1
                continue
            raw = [row[f"ICI{position}"].strip() for position in (1, 2, 3)]
            try:
                gaps = tuple(map(float, raw))
            except ValueError:
                counts["bad_gap"] += 1
                continue
            if any(not isfinite(value) or value < 0.015 for value in gaps):
                counts["bad_gap"] += 1
                continue
            prior = seen[day, basin]
            if any(max(abs(left - right) for left, right in zip(gaps, other)) <= 0.002 for other in prior):
                counts["duplicate"] += 1
                continue
            prior.append(gaps)
            groups[day, basin, kind].append(tuple(NEAR.multiply(D(value), D(1000)) for value in raw))
    counts["small_group"] = sum(len(calls) for calls in groups.values() if len(calls) < 5)
    groups = {key: calls for key, calls in groups.items() if len(calls) >= 5}
    if {key[1] for key in groups} != {"HEL", "BAL"}:
        raise ValueError("Unexpected basin labels")
    return groups, dict(counts)


def corners(mode, width):
    half = NEAR.divide(width, D(2))
    for signs in product((-1, 1), repeat=4 if mode == "timestamp" else 3):
        moves = tuple(NEAR.multiply(D(sign), half) for sign in signs)
        if mode == "timestamp":
            moves = tuple(NEAR.subtract(right, left) for left, right in zip(moves, moves[1:]))
        yield moves


def enclosed_moments(groups, mode, width):
    offsets = tuple(dict.fromkeys(corners(mode, width)))
    measures = {}
    for (day, basin, _kind), calls in groups.items():
        size = Interval.point(len(calls) - 1)
        totals = [sum((Interval.point(gap) for gap in column), ZERO) for column in zip(*calls)]
        summed = [ZERO, ZERO, ZERO]
        for call in calls:
            gaps = [Interval.point(value) for value in call]
            means = [(total - gap).divide_positive(size) for total, gap in zip(totals, gaps)]
            donor_total = sum(means, ZERO)
            target_total = sum(gaps, ZERO)
            corrected_totals = [sum((Interval.point(delta) for delta in move), ZERO) for move in offsets]
            durations = [target_total + change for change in corrected_totals]
            duration = Interval(min(value.low for value in durations), max(value.high for value in durations))
            for position, (gap, mean) in enumerate(zip(gaps, means)):
                ratios = [
                    (mean + Interval.point(move[position])).divide_positive(donor_total + change)
                    for move, change in zip(offsets, corrected_totals)
                ]
                ratio = Interval(min(value.low for value in ratios), max(value.high for value in ratios))
                predicted = duration.times_positive(ratio)
                errors = [
                    gap + Interval.point(move[position]) - time.times_positive(Interval.point(endpoint))
                    for move, time in zip(offsets, durations)
                    for endpoint in (ratio.low, ratio.high)
                ]
                residual = Interval(min(value.low for value in errors), max(value.high for value in errors))
                square = residual.square().times_positive(SCALE)
                terms = square, square.divide_positive(predicted.square()), predicted.log()
                summed = [prior + value for prior, value in zip(summed, terms)]
        collect(measures, (day, basin), (3 * len(calls), *summed))
    return measures


def point_moments(groups, move):
    measures = {}
    shifts = tuple(Interval.point(value) for value in move)
    for (day, basin, _kind), calls in groups.items():
        size = Interval.point(len(calls) - 1)
        corrected = [tuple(Interval.point(gap) + shift for gap, shift in zip(call, shifts)) for call in calls]
        totals = [sum(column, ZERO) for column in zip(*corrected)]
        summed = [ZERO, ZERO, ZERO]
        for gaps in corrected:
            means = [(total - gap).divide_positive(size) for total, gap in zip(totals, gaps)]
            donor_total = sum(means, ZERO)
            target_total = sum(gaps, ZERO)
            for gap, mean in zip(gaps, means):
                predicted = target_total.times_positive(mean.divide_positive(donor_total))
                square = (gap - predicted).square().times_positive(SCALE)
                terms = square, square.divide_positive(predicted.square()), predicted.log()
                summed = [prior + value for prior, value in zip(summed, terms)]
        collect(measures, (day, basin), (3 * len(calls), *summed))
    return measures


def collect(mapping, key, row):
    if key in mapping:
        row = tuple(left + right for left, right in zip(mapping[key], row))
    mapping[key] = row


def likelihood(variance, mean):
    def function(value, numerator):
        return Interval.point(value).log() + Interval.point(numerator).divide_positive(Interval.point(value))

    minimum = min(max(mean.low, variance.low), variance.high)
    lower = function(minimum, mean.low).low
    upper = max(function(variance.low, mean.high).high, function(variance.high, mean.high).high)
    return Interval(lower, upper)


def panels(measures):
    for label in ("all", "BAL", "HEL", "omit_2006-08-09"):
        days = {}
        for (day, basin), row in measures.items():
            if label in ("BAL", "HEL") and label != basin:
                continue
            if label == "omit_2006-08-09" and day == "2006-08-09":
                continue
            collect(days, day, row)
        if len(days) < 2:
            raise ValueError("No fitting fold")
        scores = []
        for withheld, (n, a, b, logs) in sorted(days.items()):
            training = [row for day, row in days.items() if day != withheld]
            count = Interval.point(sum(row[0] for row in training))
            ms = sum((row[1] for row in training), ZERO).divide_positive(count).floor(THRESHOLD)
            pct = sum((row[2] for row in training), ZERO).divide_positive(count).floor(THRESHOLD)
            denominator = Interval.point(n)
            difference = (
                likelihood(pct, b.divide_positive(denominator))
                - likelihood(ms, a.divide_positive(denominator))
                + logs.divide_positive(denominator).times_positive(TWO)
            ).divide_positive(TWO)
            scores.append((n, difference))
        weighted = ZERO
        for n, value in scores:
            # Allow the difference to be negative.
            weighted += Interval(LOW.multiply(value.low, D(n)), HIGH.multiply(value.high, D(n)))
        total_gaps = sum(n for n, _ in scores)
        yield label, (
            weighted.divide_positive(Interval.point(total_gaps)),
            sum((value for _, value in scores), ZERO).divide_positive(Interval.point(len(scores))),
            sum(value.low > 0 for _, value in scores),
            len(scores),
            total_gaps,
        )


def self_check():
    assert Interval(D("-2"), D("3")).square() == Interval(D(0), D(9))
    shifts = list(corners("timestamp", D(1)))
    assert (D(1), D(-1), D(0)) in shifts
    assert max(abs(sum(move)) for move in shifts) == 1
    assert max(abs(sum(move)) for move in corners("direct_gap", D(1))) == D("1.5")


def run(path):
    self_check()
    groups, counts = cohort(path)
    original = dict(panels(point_moments(groups, (D(0),) * 3)))
    expected = original["all"]
    if (len(groups), expected[3], expected[4]) != (169, 77, 8460):
        raise ValueError("Baseline group/date/gap counts differ from #2124")
    for key, published in (("all", D("0.34815")), ("omit_2006-08-09", D("0.27097"))):
        point = original[key][0]
        if any(NEAR.quantize(end, D("0.00001")) != published for end in (point.low, point.high)):
            raise ValueError(f"Baseline score differs from #2124: {key}: {point}")
    counts["kept_groups"] = len(groups)
    counts["kept_calls"] = expected[4] // 3
    output = {"exclusions": counts, "panels": []}
    for mode in ("timestamp", "direct_gap"):
        for width in WIDTHS:
            bounds = dict(panels(enclosed_moments(groups, mode, width)))
            candidates = defaultdict(list)
            for move in dict.fromkeys(corners(mode, width)):
                for name, row in panels(point_moments(groups, move)):
                    candidates[name].append(row[0])
            for name, (bound, equal, positive, dates, gaps) in bounds.items():
                point = original[name][0]
                if width == 0:
                    # Both enclosures represent the same exact numerical value.
                    assert bound.low <= point.high and point.low <= bound.high
                else:
                    assert bound.low <= point.low <= point.high <= bound.high
                checked = candidates[name]
                assert all(bound.low <= value.low <= value.high <= bound.high for value in checked)
                best = min(checked, key=lambda value: value.high)
                output["panels"].append({
                    "model": mode, "width_ms": str(width), "sample": name, "dates": dates, "gaps": gaps,
                    "groups": sum(
                        (name == "all" or name == basin or (name == "omit_2006-08-09" and day != "2006-08-09"))
                        for day, basin, _ in groups
                    ),
                    "gap_weighted": bound.display(), "equal_date": equal.display(),
                    "positive_dates": positive, "candidate_count": len(checked),
                    "nonpositive_candidates": sum(value.high <= 0 for value in checked),
                    "lowest_candidate": best.display(),
                    "verdict": "positive_for_all" if bound.low > 0 else (
                        "nonpositive_witness" if best.high <= 0 else "unresolved"
                    ),
                })
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.source), indent=2))
