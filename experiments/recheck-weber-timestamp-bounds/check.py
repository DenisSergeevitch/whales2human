"""Verify T-2124 bounds using rational corner arithmetic and integer moment sums."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Context, Decimal, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from math import isfinite
from pathlib import Path

HASH = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
UNITS = 10**30
D = Decimal
FLOOR = Context(prec=55, rounding=ROUND_FLOOR)
CEIL = Context(prec=55, rounding=ROUND_CEILING)
SCOPE = ("all", "omit_2006-08-09", "BAL", "HEL")
EXPECTED = Path(__file__).with_name("results.json")


def read(path):
    assert sha256(path.read_bytes()).hexdigest() == HASH
    buckets = defaultdict(list)
    accepted = defaultdict(list)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as file:
        for record in csv.DictReader(file, skipinitialspace=False):
            counts["rows"] += 1
            if record["codacontam"].strip().casefold() != "clean":
                counts["contamination"] += 1
                continue
            try:
                year, month, day = (int(float(record[field])) for field in ("year", "month", "day"))
                when = datetime(year, month, day).date().isoformat()
            except (ValueError, OverflowError):
                counts["date"] += 1
                continue
            loc = record["loc"].strip().upper()
            form = record["codatype"].strip()
            if {loc, form.upper()} & {"", "NA", "N/A", "#N/A", "UNK", "UNKNOWN"}:
                counts["label"] += 1
                continue
            try:
                n = float(record["nclicks"])
            except ValueError:
                n = float("nan")
            if not n.is_integer():
                counts["invalid_count"] += 1
                continue
            if n != 4:
                counts["other_count"] += 1
                continue
            written = [record[name] for name in ("ICI1", "ICI2", "ICI3")]
            try:
                g = tuple(float(item) for item in written)
            except ValueError:
                g = ()
            if not g or any(not isfinite(x) or x < 0.015 for x in g):
                counts["bad_gap"] += 1
                continue
            if any(all(abs(g[j] - previous[j]) <= 0.002 for j in range(3))
                   for previous in accepted[when, loc]):
                counts["duplicate"] += 1
                continue
            accepted[when, loc].append(g)
            buckets[when, loc, form].append(tuple(1000 * Q(s.strip()) for s in written))
    kept = {key: calls for key, calls in buckets.items() if len(calls) >= 5}
    counts["small_group"] = sum(len(rows) for rows in buckets.values() if len(rows) < 5)
    counts["kept_groups"] = len(kept)
    counts["kept_calls"] = sum(map(len, kept.values()))
    return kept, dict(counts)


def grid(width, model):
    if not width:
        return [((Q(0),) * 3, Q(0))]
    moves = set()
    for marks in product((-width / 2, width / 2), repeat=4 if model == "timestamp" else 3):
        gaps = tuple(marks[k + 1] - marks[k] for k in range(3)) if len(marks) == 4 else marks
        moves.add((gaps, sum(gaps)))
    return sorted(moves)


def rational_unit(value, ceiling=False):
    numerator = value.numerator * UNITS
    if ceiling:
        return -(-numerator // value.denominator)
    return numerator // value.denominator


def log_unit(value, ceiling=False):
    context = CEIL if ceiling else FLOOR
    decimal = context.divide(D(value.numerator), D(value.denominator))
    log = context.ln(decimal)
    log = context.next_plus(log) if ceiling else context.next_minus(log)
    return rational_unit(Q(log), ceiling)


def moments(data, width, model, fixed=None):
    moves = grid(width, model) if fixed is None else [fixed]
    first = min(dt for _, dt in moves)
    last = max(dt for _, dt in moves)
    totals = defaultdict(lambda: [0] * 7)
    for (when, loc, _), calls in data.items():
        day = totals[when, loc]
        day[0] += 3 * len(calls)
        sums = tuple(map(sum, zip(*calls)))
        other = len(calls) - 1
        for row in calls:
            duration = sum(row)
            donor = tuple(sums[k] - row[k] for k in range(3))
            base = sum(donor)
            for k, gap in enumerate(row):
                ratios = [(donor[k] + other * step[k]) / (base + other * delta)
                          for step, delta in moves]
                a, b = min(ratios), max(ratios)
                p0, p1 = a * (duration + first), b * (duration + last)
                if fixed is not None:
                    errors = (gap + fixed[0][k] - a * (duration + fixed[1]),) * 2
                elif model == "timestamp":
                    # Each endpoint error enters the residual linearly. Combining its
                    # coefficients before summing their magnitudes handles shared marks.
                    def radius(rho):
                        weights = [rho, Q(0), Q(0), -rho]
                        weights[k] -= 1
                        weights[k + 1] += 1
                        return width / 2 * sum(map(abs, weights))
                    errors = gap - duration * b - radius(b), gap - duration * a + radius(a)
                else:
                    errors = (
                        gap - duration * b - width / 2 * (1 + b),
                        gap - duration * a + width / 2 * (1 + a),
                    )
                low, high = sorted(map(abs, errors))
                if errors[0] <= 0 <= errors[1]:
                    low = Q(0)
                m0, m1 = Q(3, 2) * low**2, Q(3, 2) * high**2
                terms = (rational_unit(m0), rational_unit(m1, True),
                         rational_unit(m0 / p1**2), rational_unit(m1 / p0**2, True),
                         log_unit(p0), log_unit(p1, True))
                for i, value in enumerate(terms, 1):
                    day[i] += value
    return totals


def likelihood(var_lo, var_hi, lower, upper):
    candidates = [var_lo, var_hi]
    if var_lo <= lower <= var_hi:
        candidates.append(lower)
    lower_terms = [
        log_unit(v) + rational_unit(lower / v)
        for v in candidates
    ]
    upper_terms = [
        log_unit(v, True) + rational_unit(upper / v, True)
        for v in (var_lo, var_hi)
    ]
    return min(lower_terms), max(upper_terms)


def compare(rows, name):
    dates = defaultdict(lambda: [0] * 7)
    for (when, loc), counts in rows.items():
        if name == "omit_2006-08-09" and when == "2006-08-09":
            continue
        if name in {"BAL", "HEL"} and loc != name:
            continue
        dates[when] = [x + y for x, y in zip(dates[when], counts)]
    complete = list(map(sum, zip(*dates.values())))
    output = []
    for cohort in dates.values():
        train = [m - h for m, h in zip(complete, cohort)]
        fit = [max(Q(value, train[0] * UNITS), Q(1, 10**12)) for value in train[1:5]]
        held = [Q(value, cohort[0] * UNITS) for value in cohort[1:]]
        ms = likelihood(*fit[:2], *held[:2])
        pct = likelihood(*fit[2:], *held[2:4])
        output.append((
            Q(pct[0] - ms[1], 2 * UNITS) + held[4],
            Q(pct[1] - ms[0], 2 * UNITS) + held[5],
            cohort[0],
        ))
    return (
        tuple(sum(row[i] * row[2] for row in output) / complete[0] for i in range(2)),
        tuple(sum(row[i] for row in output) / len(output) for i in range(2)),
        sum(row[0] > 0 for row in output),
        len(output),
        complete[0],
    )


def verify(path):
    data, exclusion = read(path)
    given = json.loads(EXPECTED.read_text(encoding="utf-8-sig"))
    assert exclusion == given["exclusions"]
    assert (exclusion["kept_groups"], exclusion["kept_calls"]) == (169, 2820)
    lookup = {(row["model"], Q(row["width_ms"]), row["sample"]): row for row in given["panels"]}
    models = ("timestamp", "direct_gap")
    widths = tuple(map(Q, ("0", "0.1", "0.25", "0.5", "1", "2", "5")))
    failures = []
    checked = 0
    tolerance = Q(1, 10**9)
    for mode in models:
        for width in widths:
            enclosed = moments(data, width, mode)
            for name in SCOPE:
                bounds, equal, positive, dates, gaps = compare(enclosed, name)
                actual = lookup[mode, width, name]
                for computed, field in ((bounds, "gap_weighted"), (equal, "equal_date")):
                    printed = tuple(map(Q, actual[field]))
                    assert all(abs(x - y) <= tolerance for x, y in zip(computed, printed)), (
                        mode, width, name, field
                    )
                group_count = sum(
                    name == "all" or name == loc or (name == "omit_2006-08-09" and when != "2006-08-09")
                    for when, loc, _ in data
                )
                assert (positive, dates, gaps, group_count) == tuple(
                    actual[field] for field in ("positive_dates", "dates", "gaps", "groups")
                )
                if bounds[0] > 0:
                    assert actual["verdict"] == "positive_for_all"
                else:
                    assert actual["verdict"] != "positive_for_all"
                    failures.append((mode, width, name))
                if not width:
                    baseline = bounds[0]
                    if name in ("all", "omit_2006-08-09"):
                        target = Q("0.34815" if name == "all" else "0.27097")
                        assert abs(baseline - target) < Q(1, 200000)
                checked += 1
    # Recompute feasible endpoint candidates where they can change the verdict.
    witnessed = 0
    for mode, width in sorted({(mode, width) for mode, width, _ in failures}):
        names = [name for m, q, name in failures if m == mode and q == width]
        envelopes = defaultdict(list)
        for perturbation in grid(width, mode):
            perturbed = moments(data, width, mode, fixed=perturbation)
            for name in names:
                envelopes[name].append(compare(perturbed, name)[0])
        for name, values in envelopes.items():
            actual = lookup[mode, width, name]
            n = sum(value[1] <= 0 for value in values)
            assert len(values) == actual["candidate_count"]
            assert n == actual["nonpositive_candidates"]
            assert actual["verdict"] == ("nonpositive_witness" if n else "unresolved")
            assert abs(min(value[1] for value in values) - Q(actual["lowest_candidate"][1])) <= tolerance
            witnessed += n
    print(f"INDEPENDENT CHECK PASS: {checked} panels, {len(failures)} uncertified panels, {witnessed} nonpositive endpoint candidates")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    arguments = parser.parse_args()
    verify(arguments.source)
