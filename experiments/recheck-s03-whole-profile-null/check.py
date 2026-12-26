"""Independent T-3064 check, sampling hard-to-place profiles before others."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
from itertools import permutations
import json
import math
from pathlib import Path
import random
import sys

HASH = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
FLOOR = Fraction(1, 200)
TRIALS = 9999


def load(path):
    groups = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as file:
        rows = csv.reader(file)
        header = next(rows)
        date_index = header.index("date")
        positions = sorted((int(col[3:]), i) for i, col in enumerate(header)
                           if col.startswith("ICI") and col[3:].isdigit())
        for row in rows:
            date = row[date_index].strip().removesuffix(".0")
            if date.lower() in ("", "na", "n/a", "#n/a", "nan", "null", "noise", "none"):
                continue
            intervals = []
            for _, index in positions:
                try:
                    value = Decimal(row[index])
                except InvalidOperation:
                    value = Decimal("NaN")
                intervals.append(Fraction(value) if value.is_finite() else None)
            length = sum(entry is not None for entry in intervals)
            if 3 <= length <= 39 and all(gap is not None and gap > FLOOR for gap in intervals[:length]):
                groups[date, length + 1].append(intervals[:length])
    return groups


def summary(log_gaps):
    center = math.fsum(log_gaps) / len(log_gaps)
    variance = math.fsum((entry - center) ** 2 for entry in log_gaps) / (len(log_gaps) - 1)
    return round(center, 12), round(math.sqrt(variance), 12)


def rho(points):
    rank_columns = []
    for column in zip(*points):
        ordered = sorted(column)
        rank_columns.append([bisect_left(ordered, item) + bisect_right(ordered, item) - len(ordered)
                             for item in column])
    x, y = rank_columns
    norm = math.sqrt(math.fsum(a * a for a in x) * math.fsum(b * b for b in y))
    return math.fsum(a * b for a, b in zip(x, y)) / norm if norm else 0.0


def assignments(rows, proportional):
    m = len(rows[0])
    raw_means = [sum(row) / m for row in rows]
    products = list(map(math.prod, rows))
    output = []
    for donor, profile in enumerate(rows):
        feasible = {}
        for recipient in range(len(rows)):
            if proportional:
                ratio = products[recipient] / products[donor]
                if ratio <= (FLOOR / min(profile)) ** m:
                    continue
                # Scaling preserves log-spread and moves the mean to the recipient.
                log_shift = math.log(ratio) / m
                feasible[recipient] = summary([math.log(gap) + log_shift for gap in profile])
            else:
                shift = raw_means[recipient] - raw_means[donor]
                shifted = [item + shift for item in profile]
                if min(shifted) > FLOOR:
                    feasible[recipient] = summary(list(map(math.log, shifted)))
        output.append(feasible)
    return sorted(output, key=len)


def verify_fixture():
    rows = [[Fraction(value, 1000) for value in row]
            for row in [[6, 22, 41], [6, 8, 25], [7, 11, 167], [9, 23, 57]]]
    for proportional in (False, True):
        edges = assignments(rows, proportional)
        exact = sum(all(recipient in edges[i] for i, recipient in enumerate(order))
                    for order in permutations(range(len(edges))))
        counts = [len(options) - index for index, options in enumerate(edges)]
        if any(count <= 0 for count in counts) or math.prod(counts) != exact:
            raise AssertionError("Feasible assignment count disagrees with brute force")
        if not 0 < exact < math.factorial(len(rows)):
            raise AssertionError("Fixture failed to exercise constrained matching")


def sample(panel, observed, proportional):
    rng = random.Random(93065 + proportional)
    cells = [[assignments(rows, proportional) for rows in date] for date in panel]
    values = []
    for _ in range(TRIALS):
        dates = []
        for day in cells:
            coefficients = []
            for cell in day:
                remaining = set(range(len(cell)))
                points = []
                for choices in cell:
                    recipient = rng.choice([row for row in choices if row in remaining])
                    points.append(choices[recipient])
                    remaining.remove(recipient)
                coefficients.append(rho(points))
            dates.append(math.fsum(coefficients) / len(coefficients))
        values.append(math.fsum(dates) / len(dates))
    return {
        "mean": math.fsum(values) / TRIALS,
        "inclusive_tails": [(1 + sum(value <= observed for value in values)) / (TRIALS + 1),
                            (1 + sum(value >= observed for value in values)) / (TRIALS + 1)],
    }


def main():
    verify_fixture()
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Unexpected S03 SHA-256")
    groups = load(path)
    daily = defaultdict(list)
    observed = defaultdict(list)
    for (date, _), rows in sorted(groups.items()):
        if len(rows) < 8:
            continue
        points = [summary(list(map(math.log, gaps))) for gaps in rows]
        if any(len(set(column)) < 2 for column in zip(*points)):
            continue
        daily[date].append(rows)
        observed[date].append(rho(points))
    counts = (sum(map(len, groups.values())), sum(len(rows) for day in daily.values() for rows in day),
              sum(map(len, daily.values())), len(daily))
    observed_rho = math.fsum(math.fsum(rhos) / len(rhos) for rhos in observed.values()) / len(observed)
    if counts != (563, 291, 25, 17) or round(observed_rho, 4) != -0.4088:
        raise AssertionError((counts, observed_rho))
    print(json.dumps({
        "counts_eligible_codas_cells_dates": counts, "observed": observed_rho,
        "additive": sample(list(daily.values()), observed_rho, False),
        "proportional": sample(list(daily.values()), observed_rho, True),
        "brute_force_support": "PASS",
    }, indent=2))


if __name__ == "__main__":
    main()
