"""Independent source scan and standard-library ridge replay for the primary comparison."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import groupby
from math import isclose, log, log1p, sqrt
from pathlib import Path
from statistics import mean
import sys

CALENDAR = dict(zip(
    "106a 114b 119b 061b 078a 085a 090b 091a 097a 100a 103a 115b 133a 134a".split(),
    """2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26
    2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24
    2016-05-12 2016-05-13""".split(),
))
PINNED = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
)
MS2, MS20, STOP = Decimal("0.002"), Decimal("0.020"), Decimal("1.5")


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as input_file:
        yield from enumerate(csv.DictReader(input_file), 2)


def local_date(text):
    parts = text.split("-")
    if len(parts) != 3:
        return ""
    d, m, y = parts
    m = {"מרץ": "03", "אפר": "04", "מאי": "05"}.get(m, m)
    return "-".join((y, m, d)) if (d + m + y).isdigit() else ""


def load(retag, dialogues):
    for p, expected in zip((retag, dialogues), PINNED):
        if sha256(p.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Digest mismatch for {p.name}")
    sections = defaultdict(set)
    for _, row in records(dialogues):
        part = row["REC"].split("_")[0]
        if part in {"sw061b002", "sw061b003", "sw061b004"}:
            sections[Decimal(row["TsTo"])].add(part)
    grouped = defaultdict(list)
    crosswalk = Counter()
    for line, row in records(retag):
        tag = row["Tag"].removeprefix("sw")
        if tag not in CALENDAR:
            continue
        date = CALENDAR[tag]
        if local_date(row["Date"]) not in (date, ""):
            continue
        t = Decimal(row["TsTo"])
        rec = row["REC"]
        if tag == "061b" and rec == "sw061b00":
            choices = sections[t]
            crosswalk[len(choices)] += 1
            if len(choices) != 1:
                continue
            rec, = choices
        focal = Decimal(row["Focal"]) if row["Focal"] else None
        role = Decimal(row["Whale"]) if row["Whale"] else None
        if focal == role == 1:
            group = 1
        elif focal == 0 and role is not None and role > 1 and role == int(role):
            group = int(role)
        elif focal != 0 or role == 1:
            group = -1
        else:
            group = None
        arrivals = [t]
        for i in range(1, 41):
            step = Decimal(row[f"ICI{i}"] or "0")
            if not step.is_finite() or step <= 0 or step > STOP:
                break
            arrivals.append(arrivals[-1] + step)
        grouped[date, rec].append((line, group, arrivals, row["guy_coda_type"].strip()))
    assert crosswalk == {1: 838}, crosswalk
    return grouped


def log_pair(times, i):
    gaps = (times[i + 1] - times[i], times[i + 2] - times[i + 1])
    if min(gaps) >= MS20 and max(gaps) <= STOP:
        return tuple(log(float(gap)) for gap in gaps)
    return None


def uncontested(identity, times, marks):
    return all(other == identity or all(abs(click - arrival) > MS2 for click in times)
               for arrival, other in marks)


def measure(identity, arrivals, index, marks, extra=False):
    if len(arrivals) < index + 3:
        return None
    if uncontested(identity, arrivals[0 if extra else index:index + 3], marks):
        return log_pair(arrivals, index)
    return None


def scan(date, rec, rows):
    rows.sort(key=lambda r: (r[2][0], r[0]))
    flattened = sorted((t, line) for line, _, times, _ in rows for t in times)
    boundaries = [row for row in rows if row[1] in (-1, 1)]
    landmarks = sorted((times[2], line, row)
                       for row in rows for line, role, times, _ in [row]
                       if role is not None and role > 1 and len(times) >= 3)
    anchor_used = set()
    for cutoff, pairs in groupby(landmarks, key=lambda pair: pair[0]):
        possible = [b for b in boundaries if b[2][0] <= cutoff]
        if not possible:
            continue
        anchor_id, focal, anchor_times, _ = possible[-1]
        anchor_start = anchor_times[0]
        if (focal != 1 or anchor_start >= cutoff or anchor_id in anchor_used or
                sum(b[2][0] == anchor_start for b in possible) > 1):
            continue
        possible_cues = []
        for _, _, cue in pairs:
            ident, role, times, a_kind = cue
            begin = times[0]
            anchor_seen = [t for t in anchor_times if t < begin]
            if len(anchor_seen) < 2 or cutoff - anchor_start > 30:
                continue
            if begin - anchor_seen[-1] <= STOP or anchor_seen[1] - anchor_seen[0] < MS20:
                continue
            local_marks = [(t, i) for t, i in flattened if anchor_seen[0] - MS2 <= t < begin]
            if not uncontested(anchor_id, anchor_seen[:2], local_marks):
                continue
            cue_marks = [(t, i) for t, i in flattened if begin - MS2 <= t <= cutoff]
            a_prefix = measure(ident, times[:3], 0, cue_marks)
            if a_prefix is not None:
                possible_cues.append((ident, role, begin, a_kind, a_prefix))
        if len(possible_cues) != 1:
            continue
        anchor_used.add(anchor_id)
        ident, role, begin, a_kind, a_prefix = possible_cues[0]
        history = [row for row in rows if begin - 60 <= row[2][0] < begin and row[1] in (1, role)]
        marks = [(t, i) for t, i in flattened if begin - 60 - MS2 <= t < begin]
        x, y, prior_prefix = [], [], None
        for prev_id, prev_role, times, _ in reversed(history):
            seen = [t for t in times if t < begin]
            if begin - seen[-1] <= STOP:
                continue
            if prev_role == role:
                pair = measure(prev_id, seen, 0, marks)
                if pair is not None:
                    x.append(pair[1] - pair[0])
                continue
            if prior_prefix is None:
                prior_prefix = measure(prev_id, seen, 0, marks)
            pair = measure(prev_id, seen, 2, marks)
            if pair is not None:
                y.append(pair[1] - pair[0])
        activity = sum(cutoff - 10 <= row[2][0] < cutoff for row in rows)
        ax = a_prefix[1] - a_prefix[0]
        static = [mean(a_prefix), abs(ax), log1p(float(cutoff - anchor_start)), activity]
        for values in (x, y):
            static.extend([values[0], 0, values[0] - values[1], 0] if len(values) >= 2
                          else [values[0], 0, 0, 1] if values else [0, 1, 0, 1])
        later = [b for b in boundaries if cutoff < b[2][0] <= cutoff + 20]
        reason = "no onset, edge" if flattened[-1][0] < cutoff + 20 else "no onset, marked span"
        response = target_prefix = target_ident = None
        b_kind = ""
        if later:
            target_ident, target_role, b_times, b_kind = later[0]
            if target_role != 1 or (len(later) > 1 and later[1][2][0] == b_times[0]):
                reason = "ambiguous target onset"
            elif len(b_times) < 5:
                reason = "fifth click unavailable"
            else:
                marks = [(t, i) for t, i in flattened if b_times[0] - MS2 <= t <= b_times[4]]
                pair = measure(target_ident, b_times[:5], 2, marks, extra=True)
                if pair is None:
                    reason = "target gap or conflict"
                else:
                    reason = "scored"
                    response = pair[1] - pair[0]
                    target_prefix = measure(target_ident, b_times[:5], 0, marks)
        yield {"date": date, "rec": rec, "line": ident, "static": static, "a": a_prefix, "x": ax,
               "b": target_prefix, "history": prior_prefix, "ta": a_kind, "tb": b_kind,
               "response": response, "reason": reason, "target": target_ident, "cutoff": cutoff}


def calibration(pool, excluded):
    examples = sorted((case for case in pool if case["date"] not in excluded and case["ta"] and case["tb"]),
                      key=lambda case: (case["date"], case["rec"], case["line"]))
    grand = mean(case["response"] for case in examples) if examples else 0
    tables = []
    for prefix, label in (("a", "ta"), ("b", "tb")):
        grouped = defaultdict(list)
        sample = [case for case in examples if case[prefix] is not None]
        for case in sample:
            grouped[case[label]].append(case["response"])
        avg = {k: mean(v) for k, v in grouped.items()}
        tables.append([(c[prefix], avg[c[label]]) for c in sample])
    return grand, tables


def predictors(case, recipe, cue):
    grand, tables = recipe
    result = case["static"].copy()
    for query, lookup in zip((case["a"], case["history"]), tables):
        if query is None or not lookup:
            result.extend((grand, 1))
            continue
        nearest = sorted(lookup, key=lambda ref: sum((value - key) ** 2 for value, key in zip(query, ref[0])))
        result.extend((mean(target for _, target in nearest[:16]), 0))
    if cue:
        result.append(case["x"])
    return result


def linear_solve(matrix, rhs):
    entries = [row + [b] for row, b in zip(matrix, rhs)]
    for i in range(len(entries)):
        pivot = max(range(i, len(entries)), key=lambda j: abs(entries[j][i]))
        entries[i], entries[pivot] = entries[pivot], entries[i]
        p = entries[i][i]
        entries[i] = [cell / p for cell in entries[i]]
        for j, row in enumerate(entries):
            if j != i:
                factor = row[i]
                entries[j] = [a - factor * b for a, b in zip(row, entries[i])]
    return [row[-1] for row in entries]


def ridge_fit(train, response, test):
    columns = list(zip(*train))
    centers = [mean(col) for col in columns]
    scales = [sqrt(mean((v - c) ** 2 for v in col)) if min(col) < max(col) else 0
              for col, c in zip(columns, centers)]

    def normalize(row):
        return [(v - c) / s if s else 0 for v, c, s in zip(row, centers, scales)]

    xs = list(zip(*(normalize(row) for row in train)))
    y_bar = mean(response)
    centered_y = [value - y_bar for value in response]
    matrix = [[dot(a, b) + (i == j) for j, b in enumerate(xs)] for i, a in enumerate(xs)]
    beta = linear_solve(matrix, [dot(col, centered_y) for col in xs])
    return [y_bar + dot(beta, normalize(row)) for row in test]


def dot(a, b):
    return sum(v * w for v, w in zip(a, b))


def independent_fit(pool):
    scores = {}
    predictions = {}
    dates = sorted({case["date"] for case in pool})
    cache = {}
    for date in dates:
        train = [case for case in pool if case["date"] != date]
        test = [case for case in pool if case["date"] == date]
        for other in dates:
            key = frozenset((date, other))
            if key not in cache:
                cache[key] = calibration(pool, key)
        estimates = []
        for cue in (False, True):
            x = [predictors(case, cache[frozenset((date, case["date"]))], cue) for case in train]
            new = [predictors(case, cache[frozenset((date,))], cue) for case in test]
            estimates.append(ridge_fit(x, [case["response"] for case in train], new))
        scores[date] = tuple(mean((case["response"] - y) ** 2 for case, y in zip(test, pred))
                             for pred in estimates)
        for case, base, fresh in zip(test, *estimates):
            predictions[case["line"]] = (base, fresh)
    return scores, predictions


def main():
    if len(sys.argv) not in (3, 4):
        raise SystemExit("Usage: check.py RETAG_CSV DIALOGUES_CSV [PRIVATE_CASES_CSV]")
    cases = [case for (date, rec), rows in load(*map(Path, sys.argv[1:3])).items()
             for case in scan(date, rec, rows)]
    coverage = Counter(case["reason"] for case in cases)
    outcomes = [case for case in cases if case["response"] is not None]
    assert coverage == {"scored": 129, "no onset, edge": 17, "no onset, marked span": 19,
                        "fifth click unavailable": 7, "target gap or conflict": 19}, coverage
    scores, forecasts = independent_fit(outcomes)
    base, fresh = (mean(v) for v in zip(*scores.values()))
    assert isclose(base, 0.012094767, abs_tol=5.1e-10), base
    assert isclose(fresh, 0.012555865, abs_tol=5.1e-10), fresh
    dropped, _ = independent_fit([case for case in outcomes if case["date"] != "2015-03-02"])
    reduced = tuple(mean(v) for v in zip(*dropped.values()))
    assert all(isclose(a, b, abs_tol=5.1e-10) for a, b in zip(reduced, (0.012112248, 0.011973078))), reduced
    print(f"Independent source scan: {len(cases)} opportunities, {len(outcomes)} scored, {len(scores)} dates")
    print("Follow-up:", dict(sorted(coverage.items())))
    print(f"Independent date-weighted MSE: {base:.12f} -> {fresh:.12f}")
    print(f"Independent largest-date deletion and refit: {reduced[0]:.12f} -> {reduced[1]:.12f}")
    if len(sys.argv) == 4:
        expected = {int(row["cue_line"]): row for _, row in records(Path(sys.argv[3]))}
        assert len(expected) == len(cases)
        for case in cases:
            row = expected[case["line"]]
            assert row["reason"] == case["reason"], row["cue_line"]
            assert row["target_line"] == str(case["target"] or ""), row["cue_line"]
            assert Decimal(row["cutoff"]) == case["cutoff"], row["cue_line"]
            if case["line"] in forecasts:
                assert isclose(float(row["y"]), case["response"], abs_tol=1e-12)
                for name, value in zip(("baseline_pred", "fresh_pred"), forecasts[case["line"]]):
                    assert isclose(float(row[name]), value, abs_tol=1e-12), (row["cue_line"], name)
        print(f"Row-level comparison: all {len(cases)} opportunities and {len(forecasts)} forecast pairs agree.")


if __name__ == "__main__":
    main()
