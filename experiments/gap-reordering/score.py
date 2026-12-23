"""T02 conditional opening-change forecast. See plan.md."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations
from math import dist, log
from pathlib import Path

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
RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
    "sw119a": 33470, "sw119b": 31620,
}


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    gaps: tuple
    clicks: tuple

    @property
    def start(self):
        return self.clicks[0]

    @property
    def fifth(self):
        return self.clicks[4] if len(self.clicks) >= 5 else float("inf")

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def cut(self):
        return RELEASE.get(self.tag, float("inf")) - 30


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong S01 digest")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, fields in enumerate(csv.DictReader(stream), 2):
            rec = fields["REC"]
            if rec[:6] not in VIEWS:
                continue
            n = int(fields["nClicks"])
            start = float(fields["TsTo"])
            gaps = tuple(float(fields[f"ICI{i}"]) for i in range(1, n))
            if n < 1 or not np.isfinite(start) or any(
                g <= 0 or not np.isfinite(g) for g in gaps
            ):
                raise ValueError(f"Invalid source mark on row {row}")
            clicks = tuple(accumulate(gaps, initial=start))
            groups[rec].append(Call(row, rec, int(fields["Whale"]), gaps, clicks))
    return {rec: sorted(calls, key=lambda call: (call.start, call.row))
            for rec, calls in groups.items()}


def disputes(groups):
    strata = defaultdict(list)
    for calls in groups.values():
        for call in calls:
            if call.role == 1 and call.gaps:
                strata[VIEWS[call.tag], len(call.gaps)].append(call)
    flagged = set()
    for calls in strata.values():
        for a, b in combinations(calls, 2):
            if a.tag != b.tag and max(abs(x - y) for x, y in zip(a.gaps, b.gaps)) < .002:
                flagged.update((a.row, b.row))
    return flagged


def shape(call):
    values = [log(gap) for gap in call.gaps[:4]]
    return tuple(value - sum(values) / 4 for value in values)


def features(a, a0, b0, b1, recent):
    sa, sa0, sb0, sb1 = map(shape, (a, a0, b0, b1))
    ua, ua0 = sorted(sa), sorted(sa0)
    unordered = dist(ua, ua0) / 2
    own_change = dist(sb0, sb1) / 2
    excess = max(0., dist(sa, sa0) / 2 - unordered)
    context = (
        *(log(sum(c.gaps[:4])) for c in (a, a0, b0, b1)),
        *sa, *sb0, *sb1, *ua, *ua0,
        a.start - a0.start, a.start - b0.start, b0.start - b1.start,
        own_change, unordered, len(recent), sum(c.role == 1 for c in recent),
    )
    return context, excess, own_change


def conflict(call, calls, end):
    return any(
        abs(click - other_click) <= .002
        for other in calls if other.row != call.row and other.start <= end
        for click in call.clicks[:5]
        for other_click in other.clicks if other_click <= end
    )


def select(groups, flagged):
    counts, issued, exclusions = Counter(), [], []
    for rec, calls in sorted(groups.items()):
        tag = rec[:6]
        if tag not in TAGS:
            continue
        used = set()
        start_counts = Counter(c.start for c in calls)
        by_role = defaultdict(list)
        counts["recordings"] += 1
        counts["source marks"] += len(calls)
        for index, a in enumerate(calls):
            history_a = by_role[2]
            history_b = by_role[1]
            if a.role != 2:
                by_role[a.role].append(a)
                continue
            counts["role 2 cues"] += 1
            a0 = history_a[-1] if history_a else None
            history_a.append(a)
            decision = a.fifth
            reason = None
            if decision == float("inf") or decision >= a.cut:
                reason = "short or release cue"
            elif a0 is None or len(history_b) < 2:
                reason = "missing histories"
            else:
                b1, b0 = history_b[-2:]
                histories = (a0, b0, b1)
                if any(not a.start - 30 <= c.start < a.start or c.fifth >= a.start
                       for c in histories):
                    reason = "stale, tied or incomplete history"
                elif any(start_counts[c.start] > 1 for c in (*histories, a)):
                    reason = "tied history or cue start"
                elif any(c.row in flagged for c in (b0, b1)):
                    reason = "disputed history"
                elif any(c.start <= decision for c in calls[index + 1:]):
                    reason = "start before decision"
                    if any(c.role == 1 and c.start <= decision for c in calls[index + 1:]):
                        counts["B starts by A5"] += 1
                elif any(conflict(c, calls, c.fifth) for c in (a, *histories)):
                    reason = "competing prefix clicks"
                elif b0.row in used:
                    reason = "repeat issue"
            if reason:
                counts[reason] += 1
                exclusions.append((rec, a.row, None, reason))
                continue

            used.add(b0.row)
            recent = [c for c in calls[:index] if a.start - 30 <= c.start < a.start]
            context, cue, own = features(a, a0, b0, b1, recent)
            event = dict(day=TAGS[tag], rec=rec, a=a.row, a0=a0.row, b0=b0.row,
                         b1=b1.row, issue=decision, context=context, cue=cue, own=own)
            issued.append(event)
            future = calls[index + 1:]
            b = next((c for c in future if c.role == 1), None)
            if b is None or b.start - decision > 10:
                reason = "no marked B in horizon"
            elif b.start - decision < .25:
                reason = "B starts within guard"
            elif b.fifth == float("inf") or b.fifth >= b.cut:
                reason = "short or release target"
            elif start_counts[b.start] > 1 or b.row in flagged or conflict(b, calls, b.fifth):
                reason = "disputed or competing target"
            if reason:
                counts[reason] += 1
                exclusions.append((rec, a.row, b.row if b else None, reason))
                continue
            event.update(b=b.row, margin=b.start - decision,
                         intervening=any(c.start < b.start for c in future),
                         y=dist(shape(b), shape(b0)) / 2)
            counts["scored"] += 1
    counts["issued"] = len(issued)
    return issued, dict(counts), exclusions


def fit_score(turns, cue_key="cue"):
    dates = np.array([e["day"] for e in turns])
    days = sorted(set(dates))
    if len(days) < 2:
        return [], {}
    x = np.array([e["context"] for e in turns])
    extra = np.array([e[cue_key] for e in turns]).reshape(-1, 1)
    y = np.array([e["y"] for e in turns])
    rows, scores = [], {}
    for day in days:
        test = dates == day
        train = ~test
        train_counts = Counter(dates[train])
        weights = np.array([1 / (len(train_counts) * train_counts[d]) for d in dates[train]])
        order = np.argsort(y[train])
        median = y[train][order][np.searchsorted(np.cumsum(weights[order]), .5)]
        predictions = {"repeat": np.zeros(test.sum()), "median": np.full(test.sum(), median)}
        for label, design in (("context", x), ("added", np.column_stack((x, extra)))):
            center = weights @ design[train]
            variance = weights @ (design[train] - center)**2
            scale = np.where(variance > 1e-24, np.sqrt(variance), 1.)
            standardized = (design - center) / scale
            weighted = standardized[train] * weights[:, None]
            target_mean = weights @ y[train]
            coef = np.linalg.solve(
                weighted.T @ standardized[train] + .2 * np.eye(design.shape[1]),
                weighted.T @ (y[train] - target_mean),
            )
            predictions[label] = np.maximum(0., target_mean + standardized[test] @ coef)
        metric = {key: float(np.mean(abs(y[test] - p))) for key, p in predictions.items()}
        scores[day] = dict(n=int(test.sum()), **metric, slope=float(coef[-1]))
        for j, i in enumerate(np.flatnonzero(test)):
            rows.append({**turns[i], **{key: float(p[j]) for key, p in predictions.items()}})
    return rows, scores


def mean_scores(scores):
    if not scores:
        return {}
    return {key: float(np.mean([day[key] for day in scores.values()]))
            for key in ("repeat", "median", "context", "added")}


def report(issued):
    by_rec = defaultdict(list)
    for event in issued:
        by_rec[event["rec"]].append(event)
    for events in by_rec.values():
        if len(events) >= 2:
            for i, event in enumerate(events):
                event["prev_cue"] = events[i - 1]["cue"]
                event["next_cue"] = events[(i + 1) % len(events)]["cue"]
    turns = [event for event in issued if "y" in event]
    rows, scores = fit_score(turns)
    result = {"per_date": scores, "mean": mean_scores(scores)}
    if not scores:
        return rows, result
    largest = max(scores, key=lambda day: scores[day]["n"])
    result["largest_date"] = largest
    result["drop_largest_refit"] = mean_scores(fit_score(
        [event for event in turns if event["day"] != largest])[1])
    rec_counts = Counter(event["rec"] for event in turns)
    largest_rec = max(sorted(rec_counts), key=rec_counts.get)
    result["largest_rec"] = [largest_rec, rec_counts[largest_rec]]
    result["drop_largest_rec_refit"] = mean_scores(fit_score(
        [event for event in turns if event["rec"] != largest_rec])[1])
    diffs = np.array([day["context"] - day["added"] for day in scores.values()])
    rng = np.random.default_rng(20261222)
    bootstrap = rng.choice(diffs, size=(10000, len(diffs)), replace=True).mean(axis=1)
    result["fixed_date_bootstrap_95"] = np.quantile(bootstrap, [.025, .975]).tolist()
    moved = [event for event in turns if "prev_cue" in event]
    result["shift"] = dict(n=len(moved), dates=len({e["day"] for e in moved}))
    for label in ("cue", "prev_cue", "next_cue"):
        result["shift"][label] = mean_scores(fit_score(moved, label)[1])

    for label, cases in (
        ("strict_margin", [r for r in rows if r["margin"] >= .5]),
        ("no_intervening", [r for r in rows if not r["intervening"]]),
    ):
        by_date = defaultdict(list)
        for event in cases:
            by_date[event["day"]].append(event)
        result[label] = {
            "n": len(cases), "dates": len(by_date),
            "gain": float(np.mean([
                np.mean([abs(e["y"] - e["context"]) - abs(e["y"] - e["added"])
                         for e in events]) for events in by_date.values()
            ])) if cases else None,
        }
    result["raw_correlations"] = {}
    for day in scores:
        own = [event for event in turns if event["day"] == day]
        cue = np.array([e["cue"] for e in own])
        measures = {}
        for metric in ("y", "own"):
            values = np.array([e[metric] for e in own])
            measures[metric] = float(np.corrcoef(cue, values)[0, 1]) if (
                len(cue) > 1 and np.ptp(cue) > 1e-12 and np.ptp(values) > 1e-12
            ) else None
        result["raw_correlations"][day] = measures
    return rows, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("--details", type=Path, help="private output file")
    args = parser.parse_args()
    groups = load(args.s01)
    flagged = disputes(groups)
    issued, counts, excluded = select(groups, flagged)
    rows, result = report(issued)
    print(json.dumps(dict(counts=counts, disputed_rows=len(flagged), **result), indent=2))
    if args.details:
        with args.details.open("x", encoding="utf-8") as stream:
            json.dump(dict(issued=issued, rows=rows, excluded=excluded), stream, indent=2)


if __name__ == "__main__":
    main()
