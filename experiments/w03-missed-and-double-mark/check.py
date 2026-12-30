"""Reconstruct timing and compare missing / double-marked click models."""

import argparse
import csv
import hashlib
import itertools
import json
from decimal import Decimal
from fractions import Fraction
from functools import cache
from math import gcd
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SUMMARY_SHA = "fab1cbd3a9eff86a0c2951fb6bdbe6c7520ff0644eaf580583f2bc02d2b5b52c"
PAIRS = (
    (1784, "sw085a002_9376", (1779, 1783), "13.456340", "24.974523"),
    (1917, "sw085a003_20590", (1915, 1916), "17.179221", "30.010321"),
)
MODES = ("published", "distinct", "double", "surplus")
GAPS = ((200, 320), (200, 320), (100, 200), (100, 200))
TOLERANCE = Fraction("0.0000005")
WIDTH = Fraction("0.001")


def extract(path):
    """Build the summary from exact times in the pinned public CSV."""
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != SOURCE_SHA:
        raise ValueError("S01 SHA-256 mismatch")
    with path.open(newline="", encoding="utf-8-sig") as stream:
        records = dict(enumerate(csv.DictReader(stream), 2))

    def arrivals(row):
        count = int(Decimal(row["nClicks"]))
        gaps = tuple(Decimal(row[f"ICI{i}"]) * 1000 for i in range(1, count))
        start = Decimal(row["TsTo"]) * 1000
        return tuple(itertools.accumulate(gaps, initial=start))

    result = {}
    for first, rec, expected, _, _ in PAIRS:
        selected = [records[first], records[first + 1]]
        a, b = map(arrivals, selected)
        ranked = sorted((time - a[0], row) for row, train in enumerate((a, b)) for time in train)
        if not (
            all(row["REC"] == rec for row in selected)
            and selected[0]["Whale"] != selected[1]["Whale"]
            and len(a) == len(b) == 5 and a[0] < b[0]
            and all(y - x > 4 for (x, _), (y, _) in itertools.pairwise(ranked))
            and all(y > x for train in (a, b) for x, y in itertools.pairwise(train))
        ):
            raise ValueError(f"Pair {first} fails the source eligibility screen")

        histories = []
        for row, next_train in zip(selected, (a, b)):
            candidates = [
                (key, times) for key, previous in records.items()
                if previous["REC"] == rec and previous["Whale"] == row["Whale"]
                and (times := arrivals(previous))[0] < next_train[0]
            ]
            newest = max(time[0] for _, time in candidates)
            latest, = [(key, time) for key, time in candidates if time[0] == newest]
            key, train = latest
            gaps = [y - x for x, y in itertools.pairwise(train[:5])]
            if not (
                len(gaps) == 4 and min(gaps) > 0 and 360 <= sum(gaps) <= 600
                and 2 * max(gaps) <= 3 * min(gaps) and train[-1] < a[0]
                and next_train[0] - train[0] <= 16000
            ):
                raise ValueError(f"Prior history {key} fails the screen")
            histories.append(key)
        if tuple(histories) != expected:
            raise ValueError(f"Source histories differ for pair {first}")
        result[str(first)] = {
            "times_ms": [format(time.normalize(), "f") for time, _ in ranked],
            "first_row_ranks": [i for i, (_, row) in enumerate(ranked, 1) if row == 0],
            "history_rows": histories,
        }
    return result


def vector(*coefficients):
    """A five-coordinate row in the exact train constraint system."""
    return tuple(dict(coefficients).get(i, 0) for i in range(5))


def constrain(rows, row, bound):
    factor = gcd(*row) or 1
    key = tuple(value // factor for value in row)
    bound = Fraction(bound) / factor
    if key not in rows or rows[key] > bound:
        rows[key] = bound


def interval(rows, index, known):
    low, high = None, None
    for row, bound in rows.items():
        rest = bound - sum(row[i] * value for i, value in known.items())
        coefficient = row[index]
        if coefficient > 0:
            edge = rest / coefficient
            high = edge if high is None else min(high, edge)
        elif coefficient < 0:
            edge = rest / coefficient
            low = edge if low is None else max(low, edge)
        elif rest < 0:
            return None
    if low is not None and high is not None and low > high:
        return None
    return low, high


def project(windows, coordinate):
    # Cheap necessary checks before elimination.
    for i, earlier in enumerate(windows):
        if earlier is None:
            continue
        for j in range(i + 1, 5):
            later = windows[j]
            if later is not None and (
                later[1] - earlier[0] < sum(lo for lo, _ in GAPS[i:j])
                or later[0] - earlier[1] > sum(hi for _, hi in GAPS[i:j])
            ):
                return None

    rows = {vector((0, 5), (2, -12), (4, 7)): Fraction(0)}
    for i, (minimum, maximum) in enumerate(GAPS):
        rows[vector((i, 1), (i + 1, -1))] = Fraction(-minimum)
        rows[vector((i, -1), (i + 1, 1))] = Fraction(maximum)
    for i, window in enumerate(windows):
        if window is not None:
            rows[vector((i, -1))] = -window[0]
            rows[vector((i, 1))] = window[1]

    eliminated = []
    for i in range(5):
        if i == coordinate:
            continue
        eliminated.append((i, rows))
        positive = [(v, b) for v, b in rows.items() if v[i] > 0]
        negative = [(v, b) for v, b in rows.items() if v[i] < 0]
        reduced = {v: b for v, b in rows.items() if v[i] == 0}
        for up, ub in positive:
            for down, db in negative:
                pos, neg = up[i], -down[i]
                new_row = tuple(neg * x + pos * y for x, y in zip(up, down))
                constrain(reduced, new_row, neg * ub + pos * db)
        rows = reduced

    edges = interval(rows, coordinate, {})
    if edges is None:
        return None
    if None in edges:
        raise ArithmeticError("Unbounded projected coordinate")
    return edges, eliminated


def witness_at(projected, coordinate, edge):
    edges, eliminated = projected
    known = {coordinate: edges[edge]}
    for index, rows in reversed(eliminated):
        bounds = interval(rows, index, known)
        if bounds is None or None in bounds:
            raise ArithmeticError("Cannot reconstruct projected witness")
        known[index] = bounds[0]
    return tuple(known[i] for i in range(5))


def candidates(mode, ranked, fixed, delay):
    all_marks = range(10)
    if mode == "published":
        yield tuple(fixed), tuple(i for i in all_marks if i not in fixed), None, None
        return
    if mode == "distinct":
        for a in itertools.combinations(all_marks, 5):
            yield a, tuple(i for i in all_marks if i not in a), None, None
        return

    for omitted in all_marks:
        parents = (
            [i for i in range(omitted) if ranked[omitted] - ranked[i] <= delay + 4]
            if mode == "double" else [None]
        )
        if not parents:
            continue
        retained = tuple(i for i in all_marks if i != omitted)
        for missed_in_a in (True, False):
            for kept_a in itertools.combinations(retained, 4 if missed_in_a else 5):
                kept_b = tuple(i for i in retained if i not in kept_a)
                for slot in range(5):
                    if missed_in_a:
                        a = kept_a[:slot] + (None,) + kept_a[slot:]
                        b = kept_b
                    else:
                        a = kept_a
                        b = kept_b[:slot] + (None,) + kept_b[slot:]
                    for parent in parents:
                        yield a, b, omitted, parent


def check_witness(marks, delay, mode, a, b, omit, parent, times):
    a_times, b_times = times
    for train in times:
        gaps = tuple(y - x for x, y in itertools.pairwise(train))
        assert all(lo <= gap <= hi for gap, (lo, hi) in zip(gaps, GAPS))
        assert 5 * sum(gaps[:2]) >= 7 * sum(gaps[2:])
    assert a_times[1] <= b_times[0]
    assignment = dict(zip(a + b, a_times + b_times))
    retained = [mark for mark in a + b if mark is not None]
    assert sorted(retained) == [i for i in range(10) if i != omit]
    assert (a + b).count(None) == int(omit is not None)
    assert (parent is not None) == (mode == "double")
    for rank in retained:
        actual = assignment[rank]
        assert marks[rank] - 2 - delay <= actual <= marks[rank] + 2
    if parent is not None:
        assert parent < omit
        actual = assignment[parent]
        assert marks[parent] - 2 <= actual <= marks[parent] + 2
        surface = max(actual, marks[omit] - 2)
        assert marks[omit] - 2 <= surface <= marks[omit] + 2
        assert 0 <= surface - actual <= delay


def exact(marks, fixed, mode, delay):
    ordinary = [(m - 2 - delay, m + 2) for m in marks]

    @cache
    def assess(ranks, coordinate, parent, omitted):
        windows = []
        for i in ranks:
            if i is None:
                windows.append(None)
            elif i == parent:
                windows.append((max(marks[i] - 2, marks[omitted] - 2 - delay), marks[i] + 2))
            else:
                windows.append(ordinary[i])
        return project(tuple(windows), coordinate)

    for a, b, omitted, parent in candidates(mode, marks, fixed, delay):
        a_bound = assess(a, 1, parent if parent in a and parent is not None else None,
                         omitted if parent in a and parent is not None else None)
        if a_bound is None:
            continue
        b_bound = assess(b, 0, parent if parent in b and parent is not None else None,
                         omitted if parent in b and parent is not None else None)
        if b_bound is None or a_bound[0][0] > b_bound[0][1]:
            continue
        times = witness_at(a_bound, 1, 0), witness_at(b_bound, 0, 1)
        check_witness(marks, delay, mode, a, b, omitted, parent, times)
        return a, b, omitted, parent, times
    return None


def independent(marks, fixed, mode, delay):
    """MIP on every slot / mark combination, including crossed assignments."""
    import warnings
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix

    marks = [float(m) for m in marks]
    delay = float(delay)
    coordinates = range(10)
    left, right, matrix = [], [], []
    direct_lo, direct_hi = -1100, marks[-1] + 1100

    def constraint(coefficients, lo=-np.inf, hi=np.inf):
        matrix.append(coefficients)
        left.append(lo)
        right.append(hi)

    def selected_bounds(slot, selector, lower, upper):
        # With selector zero, each inequality reduces to the global bound.
        constraint({slot: 1, selector: direct_lo - lower}, lo=direct_lo)
        constraint({slot: 1, selector: direct_hi - upper}, hi=direct_hi)

    for start in (0, 5):
        for i, (lo, hi) in enumerate(GAPS, start):
            constraint({i: -1, i + 1: 1}, lo=lo, hi=hi)
        constraint({start: -5, start + 2: 12, start + 4: -7}, lo=0)
    constraint({1: -1, 5: 1}, lo=0)

    matching = [
        (slot, mark) for slot in coordinates for mark in coordinates
        if mode != "published" or (slot < 5) == (mark in fixed)
    ]
    match_col = {item: i for i, item in enumerate(matching, 10)}
    for (slot, mark), selector in match_col.items():
        selected_bounds(slot, selector, marks[mark] - delay - 2, marks[mark] + 2)
    for rank in coordinates:
        constraint({selector: 1 for (slot, _), selector in match_col.items() if slot == rank}, hi=1)
        constraint({selector: 1 for (_, mark), selector in match_col.items() if mark == rank}, hi=1)
    count = 9 if mode in ("double", "surplus") else 10
    constraint(dict.fromkeys(match_col.values(), 1), lo=count, hi=count)

    n_columns = 10 + len(matching)
    if mode == "double":
        duplicate = {}
        for slot in coordinates:
            for parent, omitted in itertools.combinations(coordinates, 2):
                lower = max(marks[parent] - 2, marks[omitted] - 2 - delay)
                upper = marks[parent] + 2
                if lower > upper:
                    continue
                selector = n_columns
                n_columns += 1
                duplicate[selector] = 1
                constraint({selector: 1, match_col[(slot, parent)]: -1}, hi=0)
                omitted_cols = {col: 1 for (_, mark), col in match_col.items() if mark == omitted}
                constraint({selector: 1, **omitted_cols}, hi=1)
                selected_bounds(slot, selector, lower, upper)
        if not duplicate:
            return False
        constraint(duplicate, lo=1, hi=1)

    entries = [(row, col, v) for row, cols in enumerate(matrix) for col, v in cols.items()]
    rows, cols, values = zip(*entries)
    coefficients = coo_matrix((values, (rows, cols)), shape=(len(matrix), n_columns)).tocsc()
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected", category=RuntimeWarning)
        solution = milp(
            np.zeros(n_columns),
            integrality=np.r_[np.zeros(10), np.ones(n_columns - 10)],
            bounds=Bounds(
                np.r_[np.full(10, direct_lo), np.zeros(n_columns - 10)],
                np.r_[np.full(10, direct_hi), np.ones(n_columns - 10)],
            ),
            constraints=LinearConstraint(coefficients, left, right),
            options={"threads": 1, "mip_feasibility_tolerance": 1e-9},
        )
    if solution.status not in (0, 2):
        raise ArithmeticError(f"Independent solver abstains: {solution.message}")
    return solution.status == 0


def show_witness(witness):
    if witness is None:
        return "infeasible"
    a, b, omitted, parent, times = witness
    ranks = tuple(tuple(x + 1 if x is not None else "-" for x in train) for train in (a, b))
    fmt = lambda train: "[" + ", ".join(f"{float(time):.6f}" for time in train) + "]"
    margin = float(times[1][0] - times[0][1])
    return (
        f"feasible; A marks={ranks[0]} B marks={ranks[1]}; "
        f"omitted={omitted + 1 if omitted is not None else '-'} "
        f"parent={parent + 1 if parent is not None else '-'}; "
        f"A={fmt(times[0])} B={fmt(times[1])}; margin={margin:.6f} ms"
    )


def assess_pair(marks, fixed, mode, caps):
    @cache
    def solve(delay):
        return exact(marks, fixed, mode, delay)

    @cache
    def verify(delay):
        witness = solve(delay)
        if independent(marks, fixed, mode, delay) != (witness is not None):
            raise ArithmeticError(f"Independent assignment disagrees for {mode} at D={float(delay)} ms")
        return witness

    zero = verify(Fraction(0))
    print(f"  {mode} at zero: {show_witness(zero)}")
    for name, cap in zip(("primary", "wide"), caps):
        witness = verify(cap)
        uncertain = (solve(cap - TOLERANCE) is not None) != (solve(cap + TOLERANCE) is not None)
        print(f"  {mode} at {name} {float(cap):.6f} ms: {show_witness(witness)}"
              f"{'; uncertain at pressure rounding scale' if uncertain else ''}")
    if zero:
        print(f"  {mode} minimum delay: 0 ms")
    elif solve(caps[1]) is None:
        print(f"  {mode} minimum delay: >{float(caps[1]):.6f} ms")
    else:
        low, high = Fraction(0), caps[1]
        while high - low > WIDTH:
            midpoint = (low + high) / 2
            if solve(midpoint) is None:
                low = midpoint
            else:
                high = midpoint
        verify(low)
        witness = verify(high)
        print(f"  {mode} minimum delay: ({float(low):.9f}, {float(high):.9f}] ms")
        print(f"  {mode} upper bracket: {show_witness(witness)}")
    return tuple(
        "uncertain" if (solve(cap - TOLERANCE) is not None) != (solve(cap + TOLERANCE) is not None)
        else "feasible" if solve(cap) is not None else "infeasible"
        for cap in caps
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Re-extract and verify from the pinned S01 CSV")
    parser.add_argument("--extract", type=Path, help="Write replay summary from --source without scoring")
    args = parser.parse_args()
    if args.extract is not None:
        if args.source is None:
            parser.error("--extract requires --source")
        data = extract(args.source)
        args.extract.write_bytes((json.dumps(data, indent=2) + "\n").encode())
        return

    summary_bytes = (HERE / "marks.json").read_bytes()
    if hashlib.sha256(summary_bytes).hexdigest() != SUMMARY_SHA:
        raise ValueError("Derived mark summary SHA-256 mismatch")
    summary = json.loads(summary_bytes)
    if args.source is not None and extract(args.source) != summary:
        raise ValueError("Re-extracted source marks differ from the published replay summary")

    outcomes = {}
    for row, _, _, primary, wide in PAIRS:
        case = summary[str(row)]
        marks = tuple(map(Fraction, case["times_ms"]))
        fixed = tuple(rank - 1 for rank in case["first_row_ranks"])
        caps = tuple(map(Fraction, (primary, wide)))
        print(f"Rows {row}/{row + 1} (history {case['history_rows']}):")
        outcomes[row] = {mode: assess_pair(marks, fixed, mode, caps) for mode in MODES}
    for row, comparisons in outcomes.items():
        print(f"Rows {row}/{row + 1} primary/wide: " + "; ".join(
            mode + " " + "/".join(values) for mode, values in comparisons.items()
        ))
    print("Independent assignment agrees at all scored endpoints.")


if __name__ == "__main__":
    main()
