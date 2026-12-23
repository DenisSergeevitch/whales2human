"""T-91. Conditional next-click forecasts. See midpoint-plan.md for the frozen rule."""

import argparse
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, pairwise, product
from pathlib import Path
from statistics import mean, median

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = dict(zip("106 114 119 061 078 085 090".split(),
                 "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    gaps: tuple
    clicks: tuple

    @property
    def day(self):
        return DATES[self.rec[2:5]]

    @property
    def tag(self):
        return self.rec[:6]


def read_calls(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        sys.exit("Expected the original S01 dialogue file. Check its SHA-256.")

    def us(value):
        return round(Decimal(value) * 1_000_000)

    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            if r["REC"][2:5] not in DATES:
                continue
            gaps = []
            for i in range(1, int(r["nClicks"])):
                gap = us(r[f"ICI{i}"] or "0")
                if gap <= 0:
                    break
                gaps.append(gap)
            clicks = tuple(accumulate(gaps, initial=us(r["TsTo"])))
            yield Call(row, r["REC"], int(r["Whale"]), tuple(gaps), clicks)


def similar(left, right):
    return len(left) == len(right) and all(abs(x-y) < 2000 for x, y in zip(left, right))


def groups(items, key):
    result = defaultdict(list)
    for item in items:
        result[key(item)].append(item)
    return result


@dataclass(frozen=True)
class Gap:
    b: Call
    k: int
    activity: int
    p: int
    previous: int
    y: int | None
    a: Call | None
    x: int | None
    single: bool

    @property
    def cutoff(self):
        return self.b.clicks[self.k-1] + 0.75 * self.p

    def bound(self, forecast):
        return min(500_000, max(0.75 * self.p + 1, forecast))


def opportunities(calls):
    """Pick one view, keep the other views only to veto ambiguous credits."""
    training, targets = defaultdict(list), []
    counts = Counter()
    for date, day in sorted(groups(calls, lambda c: c.day).items()):
        tags = Counter(c.tag for c in day if c.role == 1)
        tag = min(tags, key=lambda t: (-tags[t], t))
        others = [c for c in day if c.tag != tag]
        chosen = [c for c in day if c.tag == tag]
        excluded = {b.row for b in chosen if b.role == 1 and
                    any(similar(b.gaps, c.gaps) for c in others)}
        print(date, tag, "all rows", len(day), "selected", len(chosen),
              "role1", tags[tag], "cross-tag veto", len(excluded))
        for rec in groups(chosen, lambda c: c.rec).values():
            starts = sorted(c.clicks[0] for c in rec)
            marks = sorted((t, c.row, c) for c in rec for t in c.clicks)
            times = [m[0] for m in marks]
            for b in rec:
                if b.role != 1 or b.row in excluded:
                    continue
                counts["B calls"] += 1
                used = False
                for k, p in enumerate(b.gaps, 2):
                    if not 80_000 <= p <= 400_000:
                        counts["pace outside range"] += 1
                        continue
                    t = b.clicks[k-1]
                    stop = t + 0.75*p
                    lo, hi = bisect_left(times, t-2000), bisect_right(times, stop)
                    window = [(s-t, c) for s, _, c in marks[lo:hi] if s != t or c != b]
                    if any(c == b for _, c in window):
                        counts["B already returned"] += 1
                        continue
                    if any((x >= 0 and c.role == 1) or (abs(x) <= 2000 and c.role != 1)
                           for x, c in window):
                        counts["conflict"] += 1
                        continue
                    incoming = [(x, c) for x, c in window if x > 0 and c.role > 1]
                    x, a = incoming[0] if len(incoming) == 1 else (None, None)
                    activity = bisect_left(starts, t) - bisect_left(starts, t-2_000_000)
                    activity -= int(b.clicks[0] >= t-2_000_000)
                    # Outcomes are attached for training and scoring only.
                    y = b.gaps[k-1] if k <= len(b.gaps) else None
                    g = Gap(b, k, min(5, activity), p, b.gaps[k-3] if k > 2 else 0,
                            y, a, x, not others)
                    if y is not None and y <= 500_000:
                        training[k].append(g)
                    if x is None:
                        counts["multiple incoming" if incoming else "no incoming"] += 1
                    elif x < p/4:
                        counts["too early"] += 1
                    elif used:
                        counts["later opportunity"] += 1
                    else:
                        targets.append(g)
                        used = True
    print("B clicks after first, after exclusions", sum(counts.values()) - counts["B calls"] + len(targets))
    print(dict(counts), "eligible", len(targets), "training pool", sum(map(len, training.values())))
    return targets, training


def predict(g, pool):
    def distance(h):
        return (abs(g.p-h.p) + 0.5*abs(g.previous-h.previous)
                + 10_000*abs(g.activity-h.activity), h.b.row)

    near = sorted((h for h in pool if h.b.day != g.b.day), key=distance)[:15]
    if len(near) >= 5:
        return g.bound(median(h.y for h in near))


def adjust(g, base, phase, direction=1):
    return g.bound(base + direction * (2*phase*g.p - base)/4)


def echo(g):
    return any(similar(a, b) for a in pairwise(g.a.gaps) for b in pairwise(g.b.gaps))


def sensitivity(scores, forecasts):
    """Exploratory checks specified in midpoint-checks.md after primary scoring."""
    daily, bounds = [], []
    for day in groups(scores, lambda g: g.b.day).values():
        daily.append(mean(abs(g.y - adjust(g, g.p, g.x/g.p)) for g in day))
    for day in groups(forecasts, lambda g: g.b.day).values():
        observed = radius = 0
        for g in day:
            base, moved = forecasts[g]["history"], forecasts[g]["midpoint"]
            if g.y is None or g.y > 500_000:
                radius += abs(base - moved)
            else:
                observed += abs(base - g.y) - abs(moved - g.y)
        bounds.append(((observed - radius)/len(day), (observed + radius)/len(day)))
    print("adjusted repetition MAE, ms", f"{mean(daily)/1000:.4f}")
    print("gain bounds if all forecastable calls continued, ms", len(forecasts),
          *(f"{mean(column)/1000:.4f}" for column in zip(*bounds)))


def evaluate(targets, training, cases):
    scores, forecasts = [], {}
    status = Counter()
    for g in targets:
        base = predict(g, training[g.k])
        reason = ("missing" if g.y is None else "late" if g.y > 500_000 else
                  "too few controls" if base is None else "scored")
        status[reason] += 1
        if base is not None:
            forecasts[g] = dict(history=base, midpoint=adjust(g, base, g.x/g.p),
                                reverse=adjust(g, base, g.x/g.p, -1), repeat=g.p)
        if reason == "scored":
            scores.append(g)
    print(dict(status), "scored REC groups", len({g.b.rec for g in scores}),
          "distinct scored A calls", len({g.a.row for g in scores}))

    rotating = []
    for block in groups(scores, lambda g: g.b.rec).values():
        if len(block) > 1:
            block.sort(key=lambda g: (g.cutoff, g.b.row))
            for g, h in zip(block, block[1:] + block[:1]):
                forecasts[g]["rotated"] = adjust(g, forecasts[g]["history"], h.x/h.p)
                rotating.append(g)

    def error(g, model):
        return abs(forecasts[g][model] - g.y)/1000

    def summarize(label, subset, extra=()):
        days = groups(subset, lambda g: g.b.day)
        if not days:
            print(label, "no cases")
            return
        models = ("history", "midpoint", "reverse", "repeat") + extra
        mae = [mean(mean(error(g, m) for g in day) for day in days.values()) for m in models]
        print(label, len(subset), len(days), *(f"{e:.4f}" for e in mae),
              "gain", f"{mae[0]-mae[1]:.4f}")
        return mae[0]-mae[1]

    print("group n dates history midpoint reverse repeat [rotated] in ms")
    gains = [summarize(d, s) for d, s in sorted(groups(scores, lambda g: g.b.day).items())]
    summarize("all", scores)
    summarize("single-tag", [g for g in scores if g.single])
    summarize("50ms-lead", [g for g in scores if 0.75*g.p - g.x >= 50_000])
    summarize("echo-screen", [g for g in scores if not echo(g)])
    summarize("rotation", rotating, ("rotated",))
    wins = sum(error(g, "midpoint") < error(g, "history") for g in scores)
    ties = sum(error(g, "midpoint") == error(g, "history") for g in scores)
    print("better/tie/worse", wins, ties, len(scores)-wins-ties)
    if len(gains) > 1:
        print("omit each date", *(f"{(sum(gains)-d)/(len(gains)-1):.4f}" for d in gains))
    flips = sum(sum(s*d for s, d in zip(signs, gains)) >= sum(gains)-1e-10
                for signs in product((-1, 1), repeat=len(gains)))
    print("sign flips at least observed", flips, "of", 2**len(gains))
    sensitivity(scores, forecasts)
    if cases:
        out = csv.writer(sys.stdout, lineterminator="\n")
        models = ["history", "midpoint", "reverse", "repeat", "rotated"]
        out.writerow(["date", "B", "A", "k", "p_us", "x_us", "y_us", *models,
                      "history_miss_us", "midpoint_miss_us", "possible_echo"])
        for g in targets:
            pred = forecasts.get(g, {})
            # A missing mark and a lack of controls can coincide. Leave both blank.
            misses = [round(error(g, m)*1000, 3) if g in scores else None for m in models[:2]]
            out.writerow([g.b.day, g.b.row, g.a.row, g.k, g.p, g.x, g.y,
                          *(pred.get(m) for m in models), *misses, int(echo(g))])
    return scores, forecasts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--cases", action="store_true", help="append every opportunity in microseconds")
    args = parser.parse_args()
    evaluate(*opportunities(list(read_calls(args.dialogues))), args.cases)
