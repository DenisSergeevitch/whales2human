"""Replay the registered S01 opening-shape test on local annotations."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from hashlib import file_digest
import json
from math import log, log1p
import os
from pathlib import Path
from random import Random
from statistics import median

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np

DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S = 10_000_000
MS = S // 1000
TAGS = dict(zip(
    "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091a sw097a sw100a sw115b sw133a sw134a".split(),
    "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31 "
    "2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13".split(),
))
ALT = dict(zip(
    "sw106a sw114b sw119a sw078a sw090a sw091a sw100a sw133a".split(),
    "sw106b sw114a sw119b sw078b sw090b sw091b sw100b sw133b".split(),
))
DEFAULT = log(.2)


@dataclass(frozen=True)
class Row:
    line: int
    role: int
    clicks: tuple[int, ...]

    @property
    def start(self):
        return self.clicks[0]


def tick(value):
    try:
        raw = Decimal(value or "")
        if raw.is_finite():
            return round(raw * S)
    except InvalidOperation:
        pass
    return None


def integer(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return 0


def read(path, tags):
    sections = defaultdict(list)
    rejected = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            rec = row["REC"]
            if rec[:6] not in tags:
                continue
            start = tick(row["TsTo"])
            if start is None:
                rejected.append({"b": line, "status": "invalid_onset"})
                continue
            clicks = [start]
            for position in range(1, integer(row["nClicks"])):
                gap = tick(row.get(f"ICI{position}"))
                if gap is None or gap <= 0:
                    break
                clicks.append(clicks[-1] + gap)
            sections[rec].append(Row(line, integer(row["Whale"]), tuple(clicks)))
    return sections, rejected


def bounded(gap):
    return 15 * MS <= gap <= 500 * MS


def first_gaps(row):
    return tuple(b - a for a, b in zip(row.clicks[:2], row.clicks[1:3]))


def opening(gaps):
    first, second = (log(gap / S) for gap in gaps)
    return (first + second) / 2, second - first


def history(rows, a, b):
    earlier = [row for row in rows if a.start - 15 * S <= row.start < a.start]
    gap_logs = []
    latest = {}
    for row in earlier:
        gaps = first_gaps(row)
        if gaps and row.clicks[1] < a.start and bounded(gaps[0]):
            gap_logs.append(log(gaps[0] / S))
        if len(gaps) == 2 and row.clicks[2] < a.start and all(map(bounded, gaps)):
            key = row.clicks[2], -row.line
            if row.role not in latest or key > latest[row.role][0]:
                latest[row.role] = key, opening(gaps)
    values = [
        log1p(len(earlier)),
        log1p(sum(row.role == b.role for row in earlier)),
        median(gap_logs) if gap_logs else DEFAULT,
        float(not gap_logs),
    ]
    for role in (a.role, b.role):
        values.extend(latest[role][1] if role in latest else (DEFAULT, 0.))
        values.append(float(role not in latest))
    return values


def mark_index(rows):
    points = sorted((time, row.line) for row in rows for time in row.clicks)
    return [time for time, _ in points], points


def conflict(index, time, line, width, until):
    times, points = index
    begin = bisect_left(times, time - width)
    stop = min(time + width, until)
    for position in range(begin, len(points)):
        v, other = points[position]
        if v > stop:
            break
        if other != line:
            return True
    return False


def issue(rows, position, onsets, index, width):
    b = rows[position]
    if position == 0:
        return "first", None
    a = rows[position - 1]
    if onsets[a.start] > 1 or onsets[b.start] > 1:
        return "tied_onset", None
    if min(a.role, b.role) <= 0 or a.role == b.role:
        return "unknown_or_same_role", None
    if b.start - a.start > 3 * S:
        return "lag", None
    ag, bg = first_gaps(a), first_gaps(b)
    if len(ag) != 2 or len(bg) != 2 or not all(map(bounded, ag + bg)):
        return "opening", None
    a3, b3 = a.clicks[2], b.clicks[2]
    if a3 > b3 - 50 * MS:
        return "lead", None
    if position + 1 < len(rows) and rows[position + 1].start <= b3:
        return "third_onset", None
    if any(conflict(index, time, row.line, width, b3)
           for row in (a, b) for time in row.clicks[:3]):
        return "prefix_conflict", None
    ap, shape = opening(ag)
    bp, bshape = opening(bg)
    lag = (b.start - a.start) / S
    prior = history(rows[:position - 1], a, b)
    preceding = [ap, abs(shape), lag, *prior]
    features = [bp, bshape, (b3 - a3) / S, *preceding]
    return "issued", dict(
        a=a.line, b=b.line, start=b.start, roles=[a.role, b.role], issues=b3,
        shape=shape, pace=ap, lag=lag, x=features, pre_x=preceding,
        fresh=a3 > b.start, pre=b.clicks[1] < a3, pre_y=log(bg[0] / S),
    )


def collect(path, tags, width, cutoffs=False):
    sections, invalid = read(path, tags)
    records = invalid[:]
    counts = Counter(invalid_onset=len(invalid))
    for rec, values in sorted(sections.items()):
        date = tags[rec[:6]]
        group = min(date, "2015-03-31") if date == "2015-04-01" else date
        rows = sorted(values, key=lambda row: (row.start, row.line))
        counts["unassigned_rows"] += sum(row.role <= 0 for row in rows)
        onsets = Counter(row.start for row in rows)
        index = mark_index(rows)
        for position, b in enumerate(rows):
            reason, case = issue(rows, position, onsets, index, width)
            counts[reason] += 1
            if case is None:
                records.append({"rec": rec, "b": b.line, "status": reason})
                continue
            if cutoffs:
                b3 = case["issues"]
                cut = [replace(row, clicks=tuple(t for t in row.clicks if t <= b3))
                       for row in rows if row.start <= b3]
                cut_onsets = Counter(row.start for row in cut)
                assert issue(cut, position, cut_onsets, mark_index(cut), width) == (reason, case)
            if len(b.clicks) < 4:
                status = "missing"
            else:
                gap = b.clicks[3] - b.clicks[2]
                if gap < 15 * MS:
                    status = "short"
                elif gap > 500 * MS:
                    status = "late"
                elif conflict(index, b.clicks[3], b.line, width, b.clicks[3] + width):
                    status = "ambiguous"
                else:
                    status = "scored"
                    case["y"] = log(gap / (b.clicks[2] - b.clicks[1]))
            counts[status] += 1
            records.append(dict(case, status=status, rec=rec, date=date, group=group))
    assert counts["issued"] == sum(counts[k] for k in ("scored", "missing", "short", "late", "ambiguous"))
    return records, counts


def prediction(x, y, signs, groups, later_train=None):
    base = np.empty(len(y))
    fresh = np.empty(len(y))
    for group in sorted(set(groups)):
        test = groups == group
        train = groups != group
        if later_train is not None:
            train &= later_train
        if not np.any(train):
            return None
        baseline = fit(x[train], y[train], x[test])
        forecast, coefficient = fit(
            np.column_stack((x[train], signs[train])), y[train],
            np.column_stack((x[test], signs[test])), coefficient=True,
        )
        base[test] = baseline
        fresh[test] = forecast if coefficient >= 0 else baseline
    return base, fresh


def fit(features, target, test, coefficient=False):
    center = features.mean(axis=0)
    scale = features.std(axis=0)
    constant = np.ptp(features, axis=0) == 0
    scale[constant] = 1.
    x = (features - center) / scale
    x[:, constant] = 0.
    query = (test - center) / scale
    query[:, constant] = 0.
    y = target - target.mean()
    penalty = np.eye(x.shape[1]) * .01 * len(y)
    beta = np.linalg.solve(x.T @ x + penalty, x.T @ y)
    forecast = target.mean() + query @ beta
    return (forecast, beta[-1]) if coefficient else forecast


def means(y, base, fresh, groups):
    categories = sorted(set(groups))
    if not categories:
        return None
    counts = np.array([np.sum(groups == group) for group in categories])
    weights = np.array([1 / counts[categories.index(group)] for group in groups])
    loss = [float(np.dot(weights, (y - guess)**2) / len(categories)) for guess in (base, fresh)]
    return dict(baseline=loss[0], fresh=loss[1], gain=1 - loss[1] / loss[0] if loss[0] else None)


def design(rows, preceding=False):
    field = "pre_" if preceding else ""
    return (
        np.array([row[field + "x"] for row in rows]),
        np.array([row[field + "y"] for row in rows]),
        np.array([row["shape"] for row in rows]),
        np.array([row["group"] for row in rows]),
    )


def estimate(rows, preceding=False, later=False):
    if not rows:
        return None, None
    x, y, cue, groups = design(rows, preceding)
    if later:
        eligible = np.array([row["date"] <= "2015-03-31" for row in rows])
    else:
        eligible = None
    forecasts = prediction(x, y, cue, groups, eligible)
    if forecasts is None:
        return None, None
    base, fresh = forecasts
    test = ~eligible if later else np.ones(len(y), dtype=bool)
    return means(y[test], base[test], fresh[test], groups[test]), forecasts


def strata(rows):
    result = defaultdict(list)
    for i, row in enumerate(rows):
        key = (
            row["group"], row["rec"], tuple(row["roles"]), row["lag"] >= .25,
            row["pace"] >= DEFAULT, abs(row["shape"]) >= log(1.25),
        )
        result[key].append(i)
    return [sorted(result[key], key=lambda i: (rows[i]["start"], rows[i]["b"]))
            for key in sorted(result)]


def sign_test(rows, observed):
    if observed is None:
        return None
    x, y, cue, groups = design(rows)
    bins = strata(rows)
    signs = np.sign(cue)
    bins = [[i for i in members if signs[i] != 0] for members in bins]
    bins = [members for members in bins if members]
    movable = [i for members in bins if {-1, 1} <= set(signs[members]) for i in members]
    rng = Random(261226)
    tail = 0
    for _ in range(999):
        shifted = np.zeros(len(rows))
        for members in bins:
            offset = rng.randrange(len(members))
            shifted[members] = signs[members[offset:] + members[:offset]]
        permuted = abs(cue) * shifted
        base, fresh = prediction(x, y, permuted, groups)
        gain = means(y, base, fresh, groups)["gain"]
        tail += int(gain >= observed - 1e-12)
    return dict(tail=tail, p=(tail + 1) / 1000, movable=len(movable),
                groups=len(set(groups[movable])))


def panel(records, fresh_only=False):
    issued = [row for row in records if "fresh" in row and (row["fresh"] or not fresh_only)]
    return issued, [row for row in issued if row["status"] == "scored"]


def summarize(issued, scored, metrics, forecasts):
    summary = dict(
        issued=len(issued), scored=len(scored), groups=len({r["group"] for r in scored}),
        recs=len({r["rec"] for r in scored}), a_rows=len({r["a"] for r in scored}),
        b_rows=len({r["b"] for r in scored}), outcomes=dict(Counter(r["status"] for r in issued)),
        loss=metrics,
    )
    if forecasts is not None:
        base, fresh = forecasts
        different = [row for row, x, y in zip(scored, base, fresh) if abs(x - y) >= .01]
        wins = sum(abs(row["y"] - y) < abs(row["y"] - x) for row, x, y in zip(scored, base, fresh))
        ties = sum(abs(row["y"] - y) == abs(row["y"] - x) for row, x, y in zip(scored, base, fresh))
        summary.update(different=len(different), different_groups=len({r["group"] for r in different}),
                       wins=int(wins), ties=int(ties), losses=len(scored)-int(wins)-int(ties))
    return summary


def by_category(rows, forecasts, field):
    if forecasts is None:
        return {}
    base, fresh = forecasts
    groups = np.array([row["group"] for row in rows])
    outcomes = np.array([row["y"] for row in rows])
    labels = np.array([row[field] for row in rows])
    return {str(key): {"n": int((mask := labels == key).sum()),
                       **means(outcomes[mask], base[mask], fresh[mask], groups[mask])}
            for key in sorted(set(labels))}


def run(path, cases):
    if file_digest_from(path) != DIGEST:
        raise ValueError("S01 digest mismatch")
    records, counts = collect(path, TAGS, 2 * MS, cutoffs=True)
    issued, scored = panel(records, fresh_only=True)
    broad_issued, broad = panel(records)
    primary, forecasts = estimate(scored)
    wider, wide_forecasts = estimate(broad)
    grouped = defaultdict(list)
    for row in scored:
        grouped[row["group"]].append(row)
    deletion = {key: estimate([r for r in scored if r["group"] != key])[0] for key in sorted(grouped)}
    preceding = [row for row in scored if row["pre"]]
    pre_loss, pre_guesses = estimate(preceding, preceding=True)
    post_loss, post_guesses = estimate(preceding)
    pre_groups = Counter(row["group"] for row in preceding)
    largest = min(pre_groups, key=lambda k: (-pre_groups[k], k), default=None)
    reduced = [r for r in preceding if r["group"] != largest]
    five, counts_five = collect(path, TAGS, 5 * MS)
    alternate, counts_alt = collect(path, {ALT.get(k, k): v for k, v in TAGS.items()}, 2 * MS)
    five_issued, five_scored = panel(five, fresh_only=True)
    alt_issued, alt_scored = panel(alternate, fresh_only=True)
    later = [r for r in scored if r["date"] >= "2015-04-01"]
    summary = dict(
        primary=summarize(issued, scored, primary, forecasts),
        pooled_counts=dict(counts),
        wider=summarize(broad_issued, broad, wider, wide_forecasts),
        wider_by_freshness=by_category(broad, wide_forecasts, "fresh"),
        later=dict(n=len(later), loss=estimate(scored, later=True)[0]),
        primary_by_group=by_category(scored, forecasts, "group"),
        primary_by_excerpt=by_category(scored, forecasts, "rec"),
        deletion=deletion,
        permutation=sign_test(scored, primary["gain"] if primary else None),
        time_control=dict(n=len(preceding), groups=dict(pre_groups), pre=pre_loss, post=post_loss,
                          omitted=largest, reduced_pre=estimate(reduced, preceding=True)[0],
                          reduced_post=estimate(reduced)[0]),
        conflict_5ms=summarize(five_issued, five_scored, *estimate(five_scored)),
        alternate=summarize(alt_issued, alt_scored, *estimate(alt_scored)),
    )
    if cases is not None:
        saved = {}
        for name, rows, guesses in (("primary", scored, forecasts), ("wider", broad, wide_forecasts),
                                     ("preceding", preceding, pre_guesses), ("post", preceding, post_guesses)):
            saved[name] = {str(row["b"]): [float(x), float(y)]
                           for row, x, y in zip(rows, *guesses)} if guesses is not None else {}
        cases.write_text(json.dumps(
            dict(records=records, conflict_5ms_records=five, alternate_records=alternate,
                 conflict_5ms_counts=counts_five, alternate_counts=counts_alt,
                 forecasts=saved, summary=summary), allow_nan=False, indent=2,
        ) + "\n", encoding="utf-8")
    summary.pop("primary_by_excerpt")
    print(json.dumps(summary, allow_nan=False, indent=2))


def file_digest_from(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--cases", type=Path, help="write private exclusions and forecasts")
    args = cli.parse_args()
    run(args.source, args.cases)
