"""Evaluate the frozen T02 count-repeat forecast on a local S01 file."""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import isfinite, log
from pathlib import Path
from statistics import mean, pstdev

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = dict(zip(
    ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
     "2015-03-19", "2015-03-26", "2015-03-31"),
))
VIEWS = {**TAGS, **{alt: TAGS[tag] for alt, tag in (
    ("sw106b", "sw106a"), ("sw114a", "sw114b"), ("sw119b", "sw119a"),
    ("sw078b", "sw078a"), ("sw078c", "sw078a"), ("sw090b", "sw090a"),
)}}
RELEASE = dict(sw106a=30655, sw114b=23390, sw119a=33470, sw061b=26830,
               sw078a=35600, sw085a=34260)
EPS = 1e-8


@dataclass(frozen=True)
class Call:
    row: int
    role: int
    start: float
    count: int
    gaps: tuple | None

    @property
    def end(self):
        return None if self.gaps is None else self.start + sum(self.gaps)


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong source digest")
    recordings = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, fields in enumerate(csv.DictReader(stream), 2):
            rec = fields["REC"]
            if rec[:6] not in VIEWS:
                continue
            count = int(fields["nClicks"])
            start = float(fields["TsTo"])
            if not isfinite(start):
                raise ValueError(f"Invalid start on source row {row}")
            try:
                gaps = tuple(float(fields[f"ICI{i}"]) for i in range(1, count))
            except (KeyError, ValueError):
                gaps = None
            if count < 1 or (gaps is not None and any(
                not isfinite(gap) or gap <= 0 for gap in gaps
            )):
                gaps = None
            recordings[rec].append(Call(row, int(fields["Whale"]), start, count, gaps))
    return {rec: sorted(calls, key=lambda c: (c.start, c.row))
            for rec, calls in recordings.items()}


def disputes(recordings):
    groups = defaultdict(list)
    for rec, calls in recordings.items():
        for call in calls:
            if call.role == 1 and call.gaps:
                groups[VIEWS[rec[:6]], call.count].append((rec[:6], call))
    flagged = set()
    for calls in groups.values():
        for (tag, x), (other_tag, y) in combinations(calls, 2):
            if tag != other_tag and all(abs(a - b) < .002 for a, b in zip(x.gaps, y.gaps)):
                flagged.update((x.row, y.row))
    return flagged


def overlaps(a, calls):
    return any(c.row != a.row and c.start <= a.end + EPS and
               (c.end is None or c.end >= a.start - EPS) for c in calls)


def issue(a, observed, flagged, cut):
    # Only the retrospective cross-view ambiguity mask comes from outside
    # this REC prefix. It never enters the feature vector.
    if a.count < 4 or a.end is None:
        return "short or incomplete A", None
    if a.end >= cut:
        return "A release", None
    if overlaps(a, observed):
        return "A overlap", None
    recent = [c for c in observed if a.start - 60 <= c.start < a.start]
    hist = [c for c in recent if c.role == 1]
    if len(hist) < 2:
        return "short B history", None
    if any(c.end is None or c.end >= a.start or c.row in flagged for c in hist):
        return "B history incomplete, active or disputed", None
    prev, last = hist[-2:]
    if last.end >= cut or prev.end >= cut:
        return "B history release", None
    log_gaps = tuple(log(gap) for gap in a.gaps[:3])
    features = [
        log(last.count), log(prev.count), int(last.count == prev.count),
        mean(c.count == last.count for c in hist),
        mean(c.count == d.count for c, d in zip(hist, hist[1:])),
        log(mean(last.gaps)) if last.gaps else 0, int(last.count == 1),
        log(mean(prev.gaps)) if prev.gaps else 0, int(prev.count == 1),
        last.start - prev.start, a.start - last.end, log(a.count),
        mean(log_gaps), len(recent), len(hist),
    ]
    return None, dict(a=a.row, last=last.row, prev=prev.row, time=a.end,
                      features=features, cue=pstdev(log_gaps),
                      baseline_repeat=int(last.count == prev.count),
                      prior_count=last.count)


def follow(a, calls, item, flagged, cut):
    b = next((c for c in calls if c.role == 1 and c.start > a.end), None)
    if b is None:
        return "no B follow-up"
    item.update(b=b.row, lag=b.start - a.end,
                intervening=any(a.end < c.start < b.start for c in calls))
    if item["lag"] < .25 - EPS:
        return "early B"
    if item["lag"] > 10 + EPS:
        return "late B"
    if sum(abs(c.start - b.start) <= EPS for c in calls) > 1:
        return "tied B"
    if b.end is None:
        return "incomplete B"
    if overlaps(b, calls):
        return "overlapping B"
    if b.row in flagged:
        return "disputed B"
    if b.end >= cut:
        return "B release"
    item["y"] = int(b.count == item["prior_count"])
    return "scored"


def select(recordings):
    flagged = disputes(recordings)
    issued, audit = [], []
    for rec, calls in sorted(recordings.items()):
        tag = rec[:6]
        if tag not in TAGS:
            continue
        cut = RELEASE.get(tag, float("inf")) - 30
        used = set()
        for a in (c for c in calls if c.role == 2):
            # The case frame is computed before looking up the target.
            prefix = [c for c in calls if a.end is not None and c.start <= a.end + EPS]
            reason, item = issue(a, prefix, flagged, cut)
            if item is not None:
                if item["last"] in used:
                    reason = "already issued"
                else:
                    used.add(item["last"])
                    item.update(rec=rec, date=TAGS[tag])
                    issued.append(item)
                    reason = follow(a, calls, item, flagged, cut)
            audit.append(dict(rec=rec, date=TAGS[tag], a=a.row, reason=reason))
    return issued, audit


def probability(x):
    return 1 / (1 + np.exp(-np.clip(x, -40, 40)))


def fit(x, y, w):
    center = w @ x
    scale = np.sqrt(w @ (x - center) ** 2)
    scale[scale < 1e-12] = 1
    matrix = np.column_stack((np.ones(len(y)), (x - center) / scale))
    penalty = np.diag([0] + [.2] * x.shape[1])
    coef = np.zeros(matrix.shape[1])
    for _ in range(100):
        p = probability(matrix @ coef)
        grad = matrix.T @ (w * (p - y)) + penalty @ coef
        curvature = matrix.T @ ((w * p * (1 - p))[:, None] * matrix) + penalty
        step = np.linalg.solve(curvature, grad)
        coef -= step
        if np.max(np.abs(step)) < 1e-10:
            return center, scale, coef
    raise RuntimeError("Logistic fit did not converge")


def predict(x, y, w, test):
    if np.all(y == y[0]):
        return np.full(len(test), (y.sum() + 1) / (len(y) + 2)), 0.
    center, scale, coef = fit(x, y, w)
    return probability(coef[0] + ((test - center) / scale) @ coef[1:]), float(coef[-1])


def evaluate(rows, cue_key="cue"):
    days = sorted({r["date"] for r in rows})
    if len(days) < 2:
        return []
    result = []
    for date in days:
        train = [r for r in rows if r["date"] != date]
        test = [r for r in rows if r["date"] == date]
        counts = Counter(r["date"] for r in train)
        weights = np.array([1 / (len(counts) * counts[r["date"]]) for r in train])
        y = np.array([r["y"] for r in train])
        x = np.array([r["features"] for r in train])
        xt = np.array([r["features"] for r in test])
        p0, _ = predict(x, y, weights, xt)
        p1, slope = predict(np.column_stack((x, [r[cue_key] for r in train])), y, weights,
                            np.column_stack((xt, [r[cue_key] for r in test])))
        result.extend({**r, "context": float(a), "added": float(b), "slope": slope,
                       "prevalence": float(weights @ y)}
                      for r, a, b in zip(test, p0, p1))
    return result


def summarize(rows):
    means = {}
    for date in sorted({r["date"] for r in rows}):
        group = [r for r in rows if r["date"] == date]
        means[date] = dict(n=len(group), repeats=sum(r["y"] for r in group),
                           slope=group[0]["slope"], **{
                               col: mean((r["y"] - r[col]) ** 2 for r in group)
                               for col in ("context", "added", "prevalence")
                           })
        means[date]["repeat"] = 1 - means[date]["repeats"] / means[date]["n"]
    aggregate = {col: mean(m[col] for m in means.values())
                 for col in ("context", "added", "prevalence", "repeat")} if means else {}
    return dict(dates=means, equal_date=aggregate)


def cue_contrast(rows, outcome):
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)
    contrasts = {}
    for date, group in sorted(by_date.items()):
        a = [row["cue"] for row in group if row[outcome]]
        b = [row["cue"] for row in group if not row[outcome]]
        if a and b:
            contrasts[date] = mean(a) - mean(b)
    return contrasts


def execute(path):
    recordings = load(path)
    issued, audit = select(recordings)
    rows = [r for r in issued if "y" in r]
    primary = evaluate(rows)
    days = Counter(r["date"] for r in rows)
    largest = min(days, key=lambda d: (-days[d], d)) if days else None
    by_rec = defaultdict(list)
    for row in issued:
        by_rec[row["rec"]].append(row)
    movable = []
    for group in by_rec.values():
        if len(group) < 2:
            continue
        for i, row in enumerate(group):
            if "y" in row:
                movable.append({**row, "previous": group[i - 1]["cue"],
                                "following": group[(i + 1) % len(group)]["cue"]})
    summary = summarize(primary)
    gains = np.array([m["context"] - m["added"] for m in summary["dates"].values()])
    interval = []
    if len(gains):
        draws = np.random.default_rng(1464).choice(gains, size=(20000, len(gains)))
        interval = np.quantile(draws.mean(axis=1), [.025, .975]).tolist()
    return dict(primary=summary, interval=interval,
                counts=dict(Counter(row["reason"] for row in audit)),
                by_date_counts={d: dict(Counter(r["reason"] for r in audit if r["date"] == d))
                                for d in sorted(set(TAGS.values()))},
                largest=largest,
                omitted=summarize(evaluate([r for r in rows if r["date"] != largest])),
                movable={key: summarize(evaluate(movable, key))
                         for key in ("cue", "previous", "following")},
                half_second=summarize([r for r in primary if r["lag"] >= .5 - EPS]),
                no_intervening=summarize([r for r in primary if not r["intervening"]]),
                pre_cue=cue_contrast(rows, "baseline_repeat"),
                forward=cue_contrast(rows, "y")), dict(issued=issued, audit=audit,
                                                       predictions=primary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--details", type=Path, help="Private path for all cases and misses")
    args = parser.parse_args()
    summary, details = execute(args.input)
    print(json.dumps(summary, indent=2))
    if args.details:
        args.details.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
