"""T02, PR #8. Conditional first-gap forecast. See quarter-step-plan.md."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from statistics import mean, median

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = dict(zip("106 114 119 061 078 085 090".split(),
                 "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
# Integer nanoseconds for comparisons. Convert opening gaps to ms for scoring.
NS = 1_000_000_000


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: str
    start: int
    gaps: tuple

    @property
    def second(self):
        return self.start + self.gaps[0] if self.gaps and self.gaps[0] > 0 else None

    @property
    def gap(self):
        return self.gaps[0] / 1_000_000


def groups(items, key):
    out = defaultdict(list)
    for x in items:
        out[key(x)].append(x)
    return out


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S01 release in SOURCES.md")
    calls = []
    with path.open(newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            if r["REC"][2:5] not in DATES:
                continue
            gaps = tuple(round(float(r[f"ICI{k}"]) * NS) for k in range(1, int(r["nClicks"])))
            calls.append(Call(i, r["REC"], r["Whale"], round(float(r["TsTo"]) * NS), gaps))
    return sorted(calls, key=lambda x: (x.start, x.row))


def similar(x, y):
    return len(x.gaps) == len(y.gaps) and all(
        abs(a - b) <= 2_000_000 for a, b in zip(x.gaps, y.gaps))


def quarter(x, y):
    return (3 * x + y) / 4


@dataclass
class Trial:
    date: str
    b: Call
    a: Call
    target: Call
    scene: float
    disputed: bool
    competing: bool

    @property
    def base(self):
        return quarter(self.b.gap, self.scene)

    def loss(self, prediction):
        return abs(self.target.gap - prediction)

    def gain(self):
        return self.loss(self.base) - self.loss(quarter(self.base, self.a.gap))


def select(calls):
    trials, counts = [], Counter()
    for day, daily in sorted(groups(calls, lambda c: DATES[c.rec[2:5]]).items()):
        tags = groups(daily, lambda c: c.rec[:6])
        tag = min(tags, key=lambda k: (-len(tags[k]), k))
        rivals = [c for c in daily if c.role == "1" and c.rec[:6] != tag]
        disputed = {c.row for c in tags[tag] if c.role == "1" and len(c.gaps) >= 4
                    and any(similar(c, x) for x in rivals)}
        print(day, tag, len(tags[tag]), "of", len(daily), "rows")
        for rec in groups(tags[tag], lambda c: c.rec).values():
            focal = [c for c in rec if c.role == "1"]
            others = [c for c in rec if c.role != "1"]
            for i, b in enumerate(focal):
                t = focal[i + 1] if i + 1 < len(focal) else None
                if b.second is None:
                    counts["no prior gap"] += 1
                    continue
                a = next((x for x in others if b.second < x.start <= b.second + 8 * NS), None)
                if a is None:
                    counts["no cue in window"] += 1
                elif t and t.start <= a.start:
                    counts["restarted by cue onset"] += 1
                elif a.second is None:
                    counts["no cue gap"] += 1
                elif t and t.start <= a.second:
                    counts["restarted during cue"] += 1
                elif not t or t.start > a.second + 8 * NS:
                    counts["no return in window"] += 1
                elif t.start <= a.second + 250_000_000:
                    counts["near return"] += 1
                elif t.second is None:
                    counts["no return gap"] += 1
                else:
                    history = [x.gap for x in others if a.start - 16 * NS <= x.start < a.start
                               and x.second is not None and x.second < a.start]
                    conflict = b.row in disputed or t.row in disputed
                    competing = any(a.start <= x.start < t.start and x.role != a.role for x in others)
                    trials.append(Trial(day, b, a, t, median(history) if history else b.gap,
                                        conflict, competing))
                    counts["disputed" if conflict else "scored"] += 1
    print("B starts", sum(counts.values()), dict(counts))
    return sorted(trials, key=lambda x: (x.date, x.b.rec, x.b.start, x.b.row))


def summary(label, trials):
    if not trials:
        print(label, "n=0")
        return []
    gains = [round(x.gain(), 9) for x in trials]
    wins, losses = sum(g > 0 for g in gains), sum(g < 0 for g in gains)
    errors = [mean(x.loss(p(x)) for x in trials) for p in (
        lambda x: x.b.gap, lambda x: x.base, lambda x: quarter(x.base, x.a.gap))]
    effects = [mean(x.gain() for x in rows) for rows in groups(trials, lambda x: x.date).values()]
    print(label, len(trials), f"{wins}/{losses}/{len(gains)-wins-losses}",
          *(f"{v:.4f}" for v in [*errors, mean(gains), mean(effects)]))
    return effects


def slope(x, origin):
    """Right derivative of |origin + w*(cue-origin) - target| at w=0."""
    step = x.a.gap - origin
    residual = round(origin - x.target.gap, 9)
    if residual == 0:
        return abs(step)
    return step if residual > 0 else -step


def ceiling(daily, f):
    """Minimize the date-weighted sum of absolute deviations by weighted median."""
    points = []
    for rows in daily.values():
        for x in rows:
            step = x.a.gap - f(x)
            if step:
                points.append(((x.target.gap - f(x)) / step, abs(step) / len(rows)))
    half = sum(mass for _, mass in points) / 2
    for weight, mass in sorted(points):
        half -= mass
        if half <= 0:
            w = max(0, weight)
            return mean(mean(x.loss(f(x)) - x.loss(f(x) + w * (x.a.gap - f(x)))
                             for x in rows) for rows in daily.values())
    return 0.0


def diagnostics(daily):
    print("date-weighted MAE: own, baseline, cue")
    for f in (lambda x: x.b.gap, lambda x: x.base, lambda x: quarter(x.base, x.a.gap)):
        print(round(mean(mean(x.loss(f(x)) for x in rows) for rows in daily.values()), 4))
    for label, f in (("base", lambda x: x.base), ("own", lambda x: x.b.gap)):
        rates = [mean(slope(x, f(x)) for x in rows) for rows in daily.values()]
        print(label, "in-sample gain ceiling", round(ceiling(daily, f), 6))
        print(label, "right slope", round(mean(rates), 4), "omit date",
              {d: round((sum(rates)-v)/(len(rates)-1), 4) for d, v in zip(daily, rates)})


def report(trials):
    clean = [x for x in trials if not x.disputed]
    daily = groups(clean, lambda x: x.date)
    diagnostics(daily)
    print("sample n W/L/T own base cue pooled_gain date_gain (ms)")
    for date, rows in daily.items():
        summary(date, rows)
    effects = summary("primary", clean)
    if len(effects) > 1:
        print("omit date", {d: round((sum(effects)-v)/(len(effects)-1), 4)
                            for d, v in zip(daily, effects)})
        tail = sum(sum(a*b for a, b in zip(effects, signs)) >= sum(effects) - 1e-9
                   for signs in product([-1, 1], repeat=len(effects)))
        print("sign tail", tail, "/", 2**len(effects))
    summary("unscreened", trials)
    summary("over 500 ms", [x for x in clean if x.target.start - x.a.second > NS // 2])
    summary("prior finished", [x for x in clean if x.b.start + sum(x.b.gaps) < x.a.start])
    summary("no copy", [x for x in clean if not similar(x.a, x.b) and not similar(x.a, x.target)])
    summary("no competitor", [x for x in clean if not x.competing])

    # Over every cyclic offset, each cue visits each position exactly once.
    movable = []
    null = {}
    for block in groups(clean, lambda x: (x.a.rec, x.a.role)).values():
        if len(block) > 1:
            movable.extend(block)
            for x in block:
                null[x.b.row] = mean(x.loss(quarter(x.base, y.a.gap)) for y in block)
    summary("rotatable", movable)
    if movable:
        print("rotatable date-weighted MAE: baseline, actual, rotated")
        blocks = groups(movable, lambda x: x.date)
        for loss in (lambda x: x.loss(x.base), lambda x: x.loss(quarter(x.base, x.a.gap)),
                     lambda x: null[x.b.row]):
            print(round(mean(mean(loss(x) for x in rows) for rows in blocks.values()), 4))

    print("opposing cues: n own toward_scene toward_A (ms) A_wins/losses/ties")
    opposed = [x for x in clean if (x.scene - x.b.gap) * (x.a.gap - x.b.gap) < 0]
    by_day = groups(opposed, lambda x: x.date)
    for date, rows in [*by_day.items(), ("pooled", opposed)]:
        if rows:
            own = [x.loss(x.b.gap) for x in rows]
            scene = [x.loss(x.base) for x in rows]
            cue = [x.loss(quarter(x.b.gap, x.a.gap)) for x in rows]
            diff = [round(a - b, 9) for a, b in zip(scene, cue)]
            print(date, len(rows), *(round(mean(v), 4) for v in (own, scene, cue)),
                  sum(d > 0 for d in diff), sum(d < 0 for d in diff), diff.count(0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    sample = select(read(args.dialogues))
    report(sample)
    if args.cases:
        print("date B A return disputed own scene incoming observed base_error cue_error gain_ms")
        for x in sample:
            print(x.date, x.b.row, x.a.row, x.target.row, int(x.disputed),
                  *(round(v, 9) for v in (x.b.gap, x.scene, x.a.gap, x.target.gap,
                    x.loss(x.base), x.loss(quarter(x.base, x.a.gap)), x.gain())))
