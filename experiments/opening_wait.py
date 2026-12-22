"""T02. Predict the next marked start at click one. See opening-wait-plan.md."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import fmean, median
from typing import NamedTuple

DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RETAGGED = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
TRANSFER = ("sw103a",)
HORIZON = 16_000  # ms
PULSE = Decimal("0.10")


def read(path, checksum):
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"Unexpected {path.name} revision. See SOURCES.md.")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    start: Decimal
    end: Decimal
    clicks: int
    gap: Decimal


def calls(path, transfer=False):
    for i, r in enumerate(read(path, RETAGGED if transfer else DIALOGUES), 2):
        if transfer and r["Tag"] not in TRANSFER:
            continue
        start = Decimal(r["TsTo"]) * 1000
        yield Call(
            i,
            r["REC"],
            int(r["Whale"]),
            start,
            start + Decimal(r["Duration"]) * 1000,
            int(r["nClicks"]),
            Decimal(r["ICI1"]) * 1000,
        )


def compare_fields(rows, path):
    index = defaultdict(list)
    for r in read(path, RETAGGED):
        if r["Tag"] in TAGS:
            index[r["REC"], int(r["nClicks"]), round(float(r["TsTo"]), 3)].append(r)
    hits = Counter()
    for c in rows:
        group = index[c.rec, c.clicks, round(float(c.start / 1000), 3)]
        if c.rec[:6] in TAGS and len(group) == 1:
            r = group[0]
            hits["matched"] += 1
            hits["same role"] += int(r["Whale"]) == c.role
            hits["duration within 1 ms"] += abs(Decimal(r["Duration"]) * 1000 - (c.end - c.start)) <= 1
            hits["gap within 1 ms"] += abs(Decimal(r["ICI1"]) * 1000 - c.gap) <= 1
    print("Development field check", dict(hits))


def pulse_intervals(rows, path):
    index = defaultdict(list)
    for r in read(path, RETAGGED):
        values = {i: Decimal(r[f"IPI{i}"] or "0") for i in range(1, 41)}
        valid = {i: v for i, v in values.items() if v > 0 and v != 65535}
        index[r["REC"], int(r["nClicks"])].append((Decimal(r["TsTo"]) * 1000, valid))
    pulses, outliers = {}, {}
    for c in rows:
        hits = [v for t, v in index[c.rec, c.clicks] if abs(t - c.start) <= 1]
        if len(hits) == 1 and len(hits[0]) >= 3:
            center = median(hits[0].values())
            pulses[c.row] = center
            outliers[c.row] = [i for i, v in hits[0].items() if abs(v - center) > PULSE]
    return pulses, outliers


def check_pairs(rows, pulses, outliers, trace):
    by_id = {c.row: c for c in rows}
    counts, copies = Counter(), Counter()
    with Path(__file__).with_name("two-tag-starts.csv").open(newline="") as stream:
        for pair in csv.DictReader(stream):
            ids = [int(pair[k]) for k in ("x_row_a", "x_row_b", "y_row_a", "y_row_b")]
            a, b, c, d = [pulses.get(i) for i in ids]
            for i, j in ((a, b), (c, d)):
                if None not in (i, j):
                    copies["compared"] += 1
                    copies["different"] += abs(i - j) > PULSE
            if None in (a, b, c, d):
                result = "missing"
            elif max(abs(a - b), abs(c - d)) > PULSE:
                result = "copies differ"
            elif min(a - c, b - d) > PULSE or min(c - a, d - b) > PULSE:
                result = "distinct"
            else:
                result = "unresolved"
            counts[pair["date"], result, pair["class"]] += 1
            if trace or not pair["abstained"]:
                print(
                    "pair",
                    *ids,
                    result,
                    "pulse differences (ms)",
                    a - c if a and c else "-",
                    b - d if b and d else "-",
                )
            if not pair["abstained"]:
                print("Pulse outlier indices", {i: outliers.get(i) for i in ids})
                for x, y in zip(ids[:2], ids[2:]):
                    margin = by_id[y].start - by_id[x].start - by_id[x].gap
                    print(
                        f"Rows {x}/{y}, margin if Y starts at its second mark: {margin + by_id[y].gap:.3f} ms"
                    )
    print("Pulse check on close pairs (date, result, inside, after, later)")
    for day, result in sorted({(d, r) for d, r, _ in counts}):
        print(day, result, *(counts[day, result, k] for k in ("inside", "after", "later")))
    print("Same-call controls", dict(copies))


@dataclass(frozen=True)
class Forecast:
    cue: Call
    previous_x: Call
    first_y: Call
    last_y: Call
    own: Decimal
    shared: Decimal
    waiting: Decimal


class Score(NamedTuple):
    tag: str
    voice: str
    changed: bool
    own: float
    shared: float
    waiting: float
    rotation: float | None


def issue(records, excluded):
    """Read through the cue onset. The target and the cue's gaps are hidden."""
    history = defaultdict(list)
    ties = Counter(c.start for c in records)
    for i, cue in enumerate(records):
        if cue.role == 2:
            xs, ys = history[2], history[1]
            if not xs or len(ys) < 2:
                excluded["insufficient history"] += 1
            elif xs[-1] > ys[-1]:
                excluded["repeat X"] += 1
            else:
                x, a, b = (records[j] for j in (xs[-1], ys[-2], ys[-1]))
                window = records[min(xs[-1], ys[-2]) : i + 1]
                age, period, pace = cue.start - b.start, b.start - a.start, cue.start - x.start
                if any(ties[c.start] > 1 for c in window):
                    excluded["tied starts"] += 1
                elif any(c.role > 2 for c in window):
                    excluded["third role"] += 1
                elif max(age, period, pace) > HORIZON or x.clicks < 2:
                    excluded["history too old or no gap"] += 1
                elif max(a.end, b.end, x.end) >= cue.start:
                    excluded["overlap with history"] += 1
                else:
                    own = max(0, period - age)
                    shared = max(0, (period + pace) / 2 - age)
                    yield Forecast(cue, x, a, b, own, shared, max(shared, x.gap))
        history[cue.role].append(i)


def score(rows, pulses, trace, tags):
    groups = defaultdict(list)
    for c in rows:
        if c.rec[:6] in tags:
            groups[c.rec].append(c)
    print(
        "Input",
        sum(map(len, groups.values())),
        "calls in",
        len(groups),
        "segments,",
        sum(c.clicks for group in groups.values() for c in group),
        "click marks",
    )
    excluded, issued, missing = Counter(), Counter(), Counter()
    results = []
    seen = set()
    for rec, group in groups.items():
        records = sorted(group, key=lambda c: c.start)
        forecasts = list(issue(records, excluded))
        for f in forecasts:
            x = f.cue
            issued[rec[:6]] += 1
            y = next((c for c in records if c.role == 1 and c.start > x.start), None)
            if not y or y.start - x.start > HORIZON:
                reason = "late" if y else "no mark"
                missing[reason] += 1
                if trace:
                    print("unscored", x.row, reason)
                continue
            if y.row in seen:
                raise ValueError("Reused return")
            seen.add(y.row)
            actual = y.start - x.start
            # All nonzero cyclic shifts put each other opening here once.
            shifted = [abs(actual - max(f.shared, alt.previous_x.gap)) for alt in forecasts if alt is not f]
            voice = "missing"
            if x.row in pulses and y.row in pulses:
                voice = "distinct" if abs(pulses[x.row] - pulses[y.row]) > PULSE else "unresolved"
            error = [float(abs(actual - p)) for p in (f.own, f.shared, f.waiting)]
            rotation = fmean(shifted) if shifted else None
            results.append(Score(rec[:6], voice, f.shared != f.waiting, *error, rotation))
            if trace:
                ids = (x.row, y.row, f.previous_x.row, f.first_y.row, f.last_y.row)
                print("forecast", *ids, actual, f.own, f.shared, f.waiting, rotation, voice)
    print("Excluded X starts", excluded.total(), dict(excluded))
    print(
        "Issued",
        issued.total(),
        dict(issued),
        "unscored",
        dict(missing),
        "scored",
        len(results),
        "pulse check",
        dict(Counter(r.voice for r in results)),
    )
    return results


def report(label, results, tags, *, control=False):
    def summary(group):
        return (
            len(group),
            sum(r.changed for r in group),
            sum(r.waiting < r.shared for r in group),
            sum(r.waiting > r.shared for r in group),
        )

    def mean_errors(group):
        values = [
            fmean(r.own for r in group),
            fmean(r.shared for r in group),
            fmean(r.waiting for r in group),
        ]
        if rotated:
            values.append(fmean(r.rotation for r in group))
        return values

    if not results:
        print(label, "no eligible observations, inconclusive")
        return
    rotated = control
    daily, changed = {}, {}
    columns = "Y, shared, waiting" + (", rotation" if rotated else "")
    print(label, f"n, changed, better, worse, MAE in ms ({columns})")
    for tag in tags:
        group = [r for r in results if r.tag == tag]
        if not group:
            continue
        daily[tag] = mean_errors(group)
        changed[tag] = sum(r.changed for r in group)
        print(tag, *summary(group), *(f"{v:.3f}" for v in daily[tag]))
    means = [fmean(col) for col in zip(*daily.values())]
    print("Equal dates", *summary(results), *(f"{v:.3f}" for v in means))
    omissions = []
    if len(daily) > 1:
        for tag in daily:
            rest = [e for day, e in daily.items() if day != tag]
            errors = [fmean(col) for col in zip(*rest)]
            omissions.append(errors)
            print("Without", tag, *(f"{v:.3f}" for v in errors))
    if rotated:
        gains = [means[i] - means[2] for i in (1, 3)]
        if tags == TRANSFER:
            decision = "inconclusive"
            if sum(changed.values()) >= 10:
                if min(gains) <= 0:
                    decision = "no advantage"
                elif min(gains) >= 5:
                    decision = "encouraging on one date"
            print(f"Transfer gains vs shared and rotated (ms): {gains[0]:.3f}, {gains[1]:.3f}. {decision}.")
            return
        enough = sum(n >= 10 for n in changed.values()) >= 2
        robust = all(wait < min(base, shift) for _, base, wait, shift in omissions)
        decision = "inconclusive"
        if min(gains) <= 0:
            decision = "no advantage"
        elif enough and robust and min(gains) >= 5:
            decision = "candidate"
        print(
            f"Gains vs shared and rotated (ms): {gains[0]:.3f}, {gains[1]:.3f}. "
            f"Enough changes: {enough}. Survives every omission: {robust}. {decision}."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--transfer", action="store_true", help="score 12 April 2016 alone, S19A row numbers")
    args = parser.parse_args()
    data = list(calls(args.dialogues))
    tags = TRANSFER if args.transfer else TAGS
    if args.transfer:
        compare_fields(data, args.retagged)
        data = list(calls(args.retagged, transfer=True))
    intervals, outliers = pulse_intervals(data, args.retagged)
    if not args.transfer:
        check_pairs(data, intervals, outliers, args.trace)
    scored = score(data, intervals, args.trace, tags)
    report("All returns", scored, tags)
    report("Common sample", [r for r in scored if r.rotation is not None], tags, control=True)
    report("Pulse contrast", [r for r in scored if r.voice == "distinct"], tags)
