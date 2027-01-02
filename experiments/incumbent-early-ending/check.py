"""Check issued case locators and Brier losses with independent calculations."""

from collections import defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
import json
from math import fsum, isclose, log, log1p, sqrt
from pathlib import Path
import runpy
from statistics import median
import sys
from typing import NamedTuple

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATE = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
SKIP = {"sw061b00", "sw061b002_14375", "sw085a001_1109", "sw085a002_9376"}


class Marked(NamedTuple):
    locator: int
    role: int
    start: F
    clicks: tuple[F, ...]


def recordings(path):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == PIN
    table = defaultdict(list)
    blocked_recordings = set()
    for line, row in enumerate(DictReader(data.decode("utf-8-sig").splitlines()), 1):
        rec = row["REC"]
        if rec in SKIP or rec[:6] not in DATE:
            continue
        try:
            start = F(row["TsTo"])
        except (ValueError, ZeroDivisionError):
            blocked_recordings.add(rec)
            continue
        flags = ({51, 52, 128, 129} if rec.startswith("sw061b")
                 else {3513, 3514} if rec.startswith("sw119") else set())
        try:
            n, role = int(row["nClicks"]), int(row["Whale"])
            if line in flags or not 1 <= n <= 29 or role < 1:
                raise ValueError
            intervals = [F(row[f"ICI{i}"]) for i in range(1, n)]
            if any(x < F("0.015") for x in intervals):
                raise ValueError
            clicks = tuple(start + sum(intervals[:i]) for i in range(n))
        except (ValueError, ZeroDivisionError):
            role, clicks = 0, ()
        table[rec].append(Marked(line, role, start, clicks))
    return {rec: sorted(rows, key=lambda row: (row.start, row.locator))
            for rec, rows in table.items() if rec not in blocked_recordings}


def contest(first, second):
    return min((abs(a - b) for a in first for b in second), default=F(1)) <= F(".002")


def pace(clicks):
    return (clicks[2] - clicks[0]) / 2


def reconstruct_features(a, b, prefix, t, margin):
    ac, bc = prefix[a], prefix[b]
    # A unique onset in a short gap must have two genuinely observed opening intervals.
    if (not a.role or not b.role or a.role == b.role
            or not 0 < b.start - a.start <= F("1.20")
            or len(ac) < 3 or len(bc) < 3 or ac[2] >= b.start - margin
            or max(ac[-1], bc[-1]) > t - F(".30")):
        return None
    d = ac[-1] - b.start
    if not (d >= margin or F("-.40") <= d <= -margin):
        return None
    arm = int(d >= margin)
    if contest(ac, bc) or (
        len(ac) == len(bc) and all(abs((ar - al) - (br - bl)) <= F(".002")
                                  for (al, ar), (bl, br) in zip(pairwise(ac), pairwise(bc)))
    ):
        return None
    for row, clicks in prefix.items():
        if row not in {a, b} and (row.start >= a.start or any(x >= a.start for x in clicks)):
            return None
    history = [row for row in prefix if a.start - 30 <= row.start < a.start]
    if len({row.start for row in history}) < len(history) or any(not row.role for row in history):
        return None
    behind_a = [row for row in history if row.role == a.role]
    behind_b = [row for row in history if row.role == b.role]
    if not behind_a or not behind_b:
        return None
    for reference in reversed(behind_a):
        rc = tuple(click for click in prefix[reference] if click <= a.start)
        if (len(rc) >= 3 and rc[-1] <= a.start - F(".30")
                and F(".8") <= pace(rc) / pace(ac) <= F("1.25")):
            break
    else:
        return None
    if any(contest(rc, [click for click in clicks if click <= a.start])
           for row, clicks in prefix.items() if row != reference):
        return None

    def clock(prior, current):
        last = [row.start for row in prior[-3:]] + [current.start]
        return log(median([right - left for left, right in pairwise(last)]))

    x = [
        arm, len(rc) - len(ac), log(pace(rc)), len(rc), float(b.start - a.start),
        float(t - ac[-1]), float(t - bc[-1]), clock(behind_a, a), clock(behind_b, b),
        log1p(len(behind_a)), log1p(len(behind_b)),
        log1p(len(history) - len(behind_a) - len(behind_b)),
        log(pace(bc)), len(bc), int(a.role == 1),
    ]
    return reference.locator, x


def independent_cases(table, margin):
    rebuilt = {}
    for rec, rows in sorted(table.items()):
        boundary = 0
        previous_end = None
        for i, (a, b) in enumerate(pairwise(rows)):
            if i and a.start - rows[i - 1].start > 10:
                boundary = i
            if b.start - a.start > 10:
                continue
            t = b.start + F("1.25")
            prefix = {}
            for row in rows[boundary:]:
                if row.start > t:
                    break
                prefix[row] = tuple(click for click in row.clicks if click <= t)
            if (sum(row.start == a.start for row in prefix) != 1
                    or sum(row.start == b.start for row in prefix) != 1):
                continue
            fit = reconstruct_features(a, b, prefix, t, margin)
            if fit is None or (previous_end is not None and a.start <= previous_end):
                continue
            reference, x = fit
            previous_end = t + 4
            after = [row for row in rows if t < row.start <= previous_end]
            first = after[0] if after else None
            if not first:
                label, observed = "unlisted", None
            elif not first.role or sum(row.start == first.start for row in after) > 1:
                label, observed = "tied_or_blocked", None
            elif any(t < click <= first.start for row in rows if row.start <= t
                     for click in row.clicks):
                label, observed = "prior_row_click", None
            else:
                label = {a.role: "A", b.role: "B"}.get(first.role, "third")
                observed = int(label == "A")
            rebuilt[a.locator, b.locator] = (
                rec, reference, x, first.locator if first else None, label, observed)
    return rebuilt


def regress(trainer, tests, augmented):
    """Weighted centered least squares via Cholesky, with a separate intercept."""
    x = lambda item: (item["x"] + [item["x"][0] * item["x"][1]]
                      if augmented else item["x"])
    vectors = [x(case) for case in trainer]
    columns = list(zip(*vectors))
    daily_sizes = {date: sum(row["date"] == date for row in trainer)
                   for date in {row["date"] for row in trainer}}
    weight = [1 / (len(daily_sizes) * daily_sizes[row["date"]]) for row in trainer]
    mean_y = fsum(w * case["y"] for w, case in zip(weight, trainer))
    center = [fsum(w * v for w, v in zip(weight, col)) for col in columns]
    deviation = [
        sqrt(fsum(w * (v - mu)**2 for w, v in zip(weight, col)))
        if min(col) != max(col) else 0
        for col, mu in zip(columns, center)
    ]
    z = [[(v - mu) / sd if sd else 0 for v in col]
         for col, mu, sd in zip(columns, center, deviation)]
    gram = [[fsum(w * a * b for w, a, b in zip(weight, u, v)) + .05 * (i == j)
             for j, v in enumerate(z)] for i, u in enumerate(z)]
    rhs = [fsum(w * value * (case["y"] - mean_y)
                for w, value, case in zip(weight, col, trainer)) for col in z]
    dimension = len(rhs)
    lower = [[0.] * dimension for _ in rhs]
    for i in range(dimension):
        for j in range(i + 1):
            rest = gram[i][j] - fsum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = sqrt(rest) if i == j else rest / lower[j][j]
    forward, beta = [0.] * dimension, [0.] * dimension
    for i in range(dimension):
        forward[i] = (rhs[i] - fsum(lower[i][k] * forward[k] for k in range(i))) / lower[i][i]
    for i in reversed(range(dimension)):
        beta[i] = (forward[i] - fsum(lower[k][i] * beta[k]
                                    for k in range(i + 1, dimension))) / lower[i][i]
    return [
        min(1, max(0, mean_y + fsum(c * (v - mu) / sd
                                    for c, v, mu, sd in zip(beta, x(row), center, deviation)
                                    if sd))) for row in tests
    ]


def losses(cases, prediction_key):
    by_date = defaultdict(list)
    for case in cases:
        by_date[case["date"]].append(case)
    per_date = []
    for date, tests in sorted(by_date.items()):
        train = [case for other in by_date if other != date
                 for case in by_date[other] if case["y"] is not None]
        if not train:
            assert all(case[prediction_key] is None for case in tests)
            continue
        base = regress(train, tests, False)
        added = regress(train, tests, True)
        differences = []
        for case, p, q in zip(tests, base, added):
            shown = case[prediction_key]
            assert isclose(p, shown["base"], rel_tol=0, abs_tol=1e-10)
            assert isclose(q, shown["added"], rel_tol=0, abs_tol=1e-10)
            if case["y"] is not None:
                differences.append((p - case["y"])**2 - (q - case["y"])**2)
        if differences:
            per_date.append(fsum(differences) / len(differences))
    return fsum(per_date) / len(per_date) if per_date else None


def validate_prefix(input_csv, ledger):
    implementation = runpy.run_path(str(Path(__file__).with_name("score.py")))
    rows, _ = implementation["read"](input_csv)
    decimal = implementation["D"]
    for panel, margin in (("primary", ".04"), ("strict", ".08")):
        for case in ledger[panel]:
            t = decimal(case["t"])
            original = next(seg for seg in implementation["split_segments"](rows[case["rec"]])
                            if any(row.key == case["a"] for row in seg))
            stripped = [row.prefix(t) for row in original if row.start <= t]
            keys = {row.key: row for row in stripped}
            a, b = keys[case["a"]], keys[case["b"]]
            status, _, found = implementation["issue"](a, b, stripped, decimal(margin))
            assert status == "supported"
            assert found["x"] == case["x"] and found["ref"] == case["ref"]
            at_cutoff = implementation["Row"](-1, t, a.role, (t,))
            status, _, _ = implementation["issue"](a, b, stripped + [at_cutoff], decimal(margin))
            assert status == "intervening_mark"


def main(input_path, case_path):
    ledger = json.loads(case_path.read_text(encoding="utf-8"))
    table = recordings(input_path)
    for panel, margin in (("primary", ".04"), ("strict", ".08")):
        independent = independent_cases(table, F(margin))
        actual = {(row["a"], row["b"]): row for row in ledger[panel]}
        assert independent.keys() == actual.keys(), (panel, independent.keys() ^ actual.keys())
        for key, (rec, ref, x, target, result, outcome) in independent.items():
            case = actual[key]
            assert (rec, ref, target, result, outcome) == (
                case["rec"], case["ref"], case["target"], case["result"], case["y"])
            assert all(isclose(a, b, rel_tol=0, abs_tol=1e-12) for a, b in zip(x, case["x"]))
        scored = sum(row["y"] is not None for row in actual.values())
        gain = losses(ledger[panel], "predictions")
        print(f"{panel}: {len(actual)} issued, {scored} scored, gain {gain}")
    primary = ledger["primary"]
    dates = sorted({row["date"] for row in primary})
    if dates:
        largest = max(dates, key=lambda date: sum(row["date"] == date and row["y"] is not None
                                                 for row in primary))
        print("Omit most numerous date:", losses(
            [row for row in primary if row["date"] != largest], "omit_largest_predictions"))
        print("Omit 2 March:", losses(
            [row for row in primary if row["date"] != "2015-03-02"], "omit_march_predictions"))
    validate_prefix(input_path, ledger)
    print("Independent case, ridge and cutoff checks passed")


if __name__ == "__main__":
    main(*(Path(value) for value in sys.argv[1:]))
