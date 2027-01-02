"""Independently reconstruct case eligibility and refit the registered ridge models."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import json
from math import copysign, isclose, log, log1p
import os
from pathlib import Path
from random import Random
from statistics import mean, median

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SECOND = 10**7
VIEWS = (
    ("2014-04-16", "sw106a", "sw106b"), ("2014-04-24", "sw114b", "sw114a"),
    ("2014-04-29", "sw119a", "sw119b"), ("2015-03-02", "sw061b", "sw061b"),
    ("2015-03-19", "sw078a", "sw078b"), ("2015-03-26", "sw085a", "sw085a"),
    ("2015-03-31", "sw090a", "sw090b"), ("2015-04-01", "sw091a", "sw091b"),
    ("2015-04-07", "sw097a", "sw097a"), ("2015-04-10", "sw100a", "sw100b"),
    ("2016-04-24", "sw115b", "sw115b"), ("2016-05-12", "sw133a", "sw133b"),
    ("2016-05-13", "sw134a", "sw134a"),
)


def valid(gap):
    return 150000 <= gap <= 5000000


def timing_shape(gaps):
    x, y = gaps
    return (log(x / SECOND) + log(y / SECOND)) / 2, log(y / x)


def incoming(fields, size):
    result = []
    for i in range(1, size):
        try:
            value = round(Fraction(fields.get(f"ICI{i}", "")) * SECOND)
        except (ValueError, ZeroDivisionError):
            break
        if value <= 0:
            break
        result.append(value)
    return tuple(result)


def integer(value):
    try:
        return int(value)
    except ValueError:
        return 0


def records(path, alternate, width):
    dates = {triple[1 + alternate]: triple[0] for triple in VIEWS}
    excerpts = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for line, fields in enumerate(csv.DictReader(handle), 2):
            rec = fields["REC"]
            if rec[:6] not in dates:
                continue
            try:
                start = round(Fraction(fields["TsTo"]) * SECOND)
            except (ValueError, ZeroDivisionError):
                yield {"b": line, "status": "invalid_onset"}
                continue
            gaps = incoming(fields, integer(fields["nClicks"]))
            arrivals = [start]
            for duration in gaps:
                arrivals.append(arrivals[-1] + duration)
            excerpts[rec].append((start, line, integer(fields["Whale"]), gaps, arrivals))
    for rec, events in sorted(excerpts.items()):
        date = dates[rec[:6]]
        group = "2015-03-31" if date == "2015-04-01" else date
        events.sort()
        totals = Counter(e[0] for e in events)
        marks = [(point, e[1]) for e in events for point in e[4]]
        for j, b in enumerate(events):
            locator = dict(rec=rec, b=b[1])
            if not j:
                yield dict(locator, status="first")
                continue
            a = events[j-1]
            if totals[a[0]] > 1 or totals[b[0]] > 1:
                reject = "tied_onset"
            elif min(a[2], b[2]) <= 0 or a[2] == b[2]:
                reject = "unknown_or_same_role"
            elif b[0] - a[0] > 3 * SECOND:
                reject = "lag"
            elif len(a[3]) < 2 or len(b[3]) < 2 or not all(valid(x) for x in a[3][:2] + b[3][:2]):
                reject = "opening"
            elif b[4][2] - a[4][2] < 500000:
                reject = "lead"
            elif any(b[0] < e[0] <= b[4][2] for e in events[j+1:]):
                reject = "third_onset"
            elif any(i != e[1] and p <= b[4][2] and abs(p - time) <= width
                     for e in (a, b) for time in e[4][:3] for p, i in marks):
                reject = "prefix_conflict"
            else:
                yield describe(locator, a, b, date, group, events, marks, width)
                continue
            yield dict(locator, status=reject)


def describe(locator, a, b, date, group, events, marks, width):
    ap, cue = timing_shape(a[3][:2])
    bp, bshape = timing_shape(b[3][:2])
    earlier = [e for e in events if a[0] - 15 * SECOND <= e[0] < a[0]]
    first = [log(e[3][0] / SECOND) for e in earlier
             if e[3] and valid(e[3][0]) and e[4][1] < a[0]]
    pre_x = [ap, abs(cue), (b[0]-a[0]) / SECOND,
             log1p(len(earlier)), log1p(sum(e[2] == b[2] for e in earlier)),
             median(first) if first else log(.2), float(not first)]
    for role in (a[2], b[2]):
        starts = [e for e in earlier if e[2] == role and len(e[3]) >= 2
                  and e[4][2] < a[0] and all(map(valid, e[3][:2]))]
        if starts:
            best = max(starts, key=lambda e: (e[4][2], -e[1]))
            pre_x.extend((*timing_shape(best[3][:2]), 0.))
        else:
            pre_x.extend((log(.2), 0., 1.))
    case = dict(locator, a=a[1], date=date, group=group, shape=cue, pace=ap,
                start=b[0], lag=(b[0]-a[0])/SECOND, roles=[a[2], b[2]], issues=b[4][2],
                fresh=a[4][2] > b[0], pre=b[4][1] < a[4][2], pre_x=pre_x,
                pre_y=log(b[3][0] / SECOND),
                x=[bp, bshape, (b[4][2]-a[4][2])/SECOND, *pre_x])
    if len(b[3]) < 3:
        case["status"] = "missing"
    elif b[3][2] < 150000:
        case["status"] = "short"
    elif b[3][2] > 5000000:
        case["status"] = "late"
    elif any(i != b[1] and abs(p-b[4][3]) <= width for p, i in marks):
        case["status"] = "ambiguous"
    else:
        case.update(status="scored", y=log(b[3][2]/b[3][1]))
    return case


def ridge(train, query, key, target, positive):
    matrix = np.array([r[key] + ([r["shape"]] if positive else []) for r in train])
    expected = np.array([r[target] for r in train])
    mean_x = matrix.mean(axis=0)
    scale = np.array([np.std(column) if np.ptp(column) else 1. for column in matrix.T])
    standardized = (matrix - mean_x) / scale
    standardized[:, np.ptp(matrix, axis=0) == 0] = 0.
    dimensions = matrix.shape[1]
    penalty = np.identity(dimensions) * np.sqrt(.01 * len(train))
    design = np.vstack((standardized, penalty))
    labels = np.r_[expected - expected.mean(), np.zeros(dimensions)]
    beta = np.linalg.lstsq(design, labels, rcond=None)[0]
    if positive and beta[-1] < 0:
        return None
    values = np.array([r[key] + ([r["shape"]] if positive else []) for r in query])
    values = (values - mean_x) / scale
    values[:, np.ptp(matrix, axis=0) == 0] = 0.
    return expected.mean() + values @ beta


def evaluate(rows, previous=False, later=False):
    key, endpoint = ("pre_x", "pre_y") if previous else ("x", "y")
    groups = sorted({row["group"] for row in rows})
    losses = defaultdict(list)
    predictions = {}
    for group in groups:
        train = [r for r in rows if r["group"] != group
                 and (not later or r["date"] <= "2015-03-31")]
        trial = [r for r in rows if r["group"] == group and (not later or r["date"] >= "2015-04-01")]
        if not trial:
            continue
        if not train:
            return {}, None
        baseline = ridge(train, trial, key, endpoint, False)
        fresh = ridge(train, trial, key, endpoint, True)
        if fresh is None:
            fresh = baseline
        for row, p, q in zip(trial, baseline, fresh):
            predictions[str(row["b"])] = [float(p), float(q)]
            losses[group].append(((float(p)-row[endpoint])**2, (float(q)-row[endpoint])**2))
    if not losses:
        return predictions, None
    base, cue = (mean(mean(pair[column] for pair in group) for group in losses.values())
                 for column in (0, 1))
    return predictions, dict(baseline=base, fresh=cue, gain=1-cue/base if base else None)


def near(left, right):
    if isinstance(left, float) and isinstance(right, (int, float)):
        return isclose(left, right, abs_tol=1e-10, rel_tol=1e-10)
    if isinstance(left, list):
        return len(left) == len(right) and all(near(x, y) for x, y in zip(left, right))
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(near(x, right[k]) for k, x in left.items())
    return left == right


def validate_records(actual, expected):
    locators = lambda rows: {row["b"]: row for row in rows}
    got, want = map(locators, (actual, expected))
    assert got.keys() == want.keys()
    for line, row in got.items():
        assert near(row, want[line]), ("record discrepancy", line)


def mixed_sign(rows):
    cells = defaultdict(list)
    for r in rows:
        if r["shape"] != 0:
            cells[r["group"], r["rec"], tuple(r["roles"]), r["lag"] >= .25,
                  r["pace"] >= log(.2), abs(r["shape"]) >= log(1.25)].append(r)
    active = [r for cases in cells.values() if min(x["shape"] for x in cases) < 0
              < max(x["shape"] for x in cases) for r in cases]
    return len(active), len({r["group"] for r in active})


def shuffled_tail(rows, observed):
    cells = defaultdict(list)
    for i, r in enumerate(rows):
        if r["shape"] == 0:
            continue
        key = (r["group"], r["rec"], tuple(r["roles"]), r["lag"] >= .25,
               r["pace"] >= log(.2), abs(r["shape"]) >= log(1.25))
        cells[key].append(i)
    ordered = [sorted(cells[key], key=lambda i: (rows[i]["start"], rows[i]["b"]))
               for key in sorted(cells)]
    rng = Random(261226)
    tail = 0
    for _ in range(999):
        rotated = [dict(r) for r in rows]
        for cell in ordered:
            offset = rng.randrange(len(cell))
            for left, right in zip(cell, cell[offset:] + cell[:offset]):
                rotated[left]["shape"] = copysign(abs(rows[left]["shape"]), rows[right]["shape"])
        tail += evaluate(rotated)[1]["gain"] >= observed - 1e-12
    return tail


def check(path, cases):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S01 digest mismatch")
    all_rows = list(records(path, False, 20_000))
    wider = [row for row in all_rows if row["status"] == "scored"]
    primary = [row for row in wider if row["fresh"]]
    preceding = [row for row in primary if row["pre"]]
    panel = {}
    guesses = {}
    for label, rows, previous in (("primary", primary, False), ("wider", wider, False),
                                   ("preceding", preceding, True), ("post", preceding, False)):
        guesses[label], panel[label] = evaluate(rows, previous=previous)
    mixed = mixed_sign(primary)
    tail = shuffled_tail(primary, panel['primary']['gain'])
    distinguishable = [r for r in primary if abs(np.diff(guesses["primary"][str(r["b"])])[0]) >= .01]
    issued = sum(row.get("fresh", False) for row in all_rows)
    groups = sorted({r["group"] for r in primary})
    alt = list(records(path, True, 20_000))
    five = list(records(path, False, 50_000))
    sensitivities = {label: evaluate([r for r in values if r.get("fresh") and r["status"] == "scored"])[1]
                     for label, values in (("alternate", alt), ("conflict_5ms", five))}
    largest = min(Counter(r["group"] for r in preceding).items(), key=lambda x: (-x[1], x[0]))[0]
    reduced = [r for r in preceding if r["group"] != largest]
    deletion = {group: evaluate([r for r in primary if r["group"] != group])[1] for group in groups}
    if cases:
        expected = json.loads(cases.read_text(encoding="utf-8"))
        for got, name in ((all_rows, "records"), (alt, "alternate_records"), (five, "conflict_5ms_records")):
            validate_records(got, expected[name])
        assert near(guesses, expected["forecasts"])
        s = expected["summary"]
        assert near(deletion, s["deletion"])
        assert near(evaluate(primary, later=True)[1], s["later"]["loss"])
        assert near(evaluate(reduced, previous=True)[1], s["time_control"]["reduced_pre"])
        assert near(evaluate(reduced)[1], s["time_control"]["reduced_post"])
        assert all(near(metric, s[label]["loss"]) for label, metric in sensitivities.items())
        assert (mixed[0], mixed[1]) == (s["permutation"]["movable"], s["permutation"]["groups"])
        assert tail == s['permutation']['tail']
        assert issued == s["primary"]["issued"]
        assert len(distinguishable) == s["primary"]["different"]
    print(json.dumps(dict(
        primary_issued=issued, scored=[len(primary), len(wider), len(preceding)],
        primary_distinguishable=len(distinguishable), mixed_sign=mixed,
        rotation_tail=tail, preceding_groups=len({r["group"] for r in preceding}),
        models=panel, sensitivities=sensitivities, private_replay_compared=bool(cases),
    ), indent=2, allow_nan=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--cases", type=Path, help="compare with the private output from score.py")
    args = cli.parse_args()
    check(args.source, args.cases)
