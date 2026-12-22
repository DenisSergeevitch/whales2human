"""T-646. Predict log movement effort from a previous buzz on another tag."""
import argparse
import csv
import io
import math
import sys
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buzz_peaks as clocks

TRAIN = clocks.TRAIN
TEST = (clocks.JUL1, clocks.JUL5)
# Common spans in UTC seconds from T-236. Retain the deployment date overnight.
SPAN = {TRAIN: (53832, 94395), TEST[0]: (62236, 108052), TEST[1]: (83333, 128792)}


def ms(x):
    return round(1000 * float(x))


def bins(path, days):
    result = defaultdict(list)
    with zipfile.ZipFile(path) as z, z.open("IsojunnoMiller_2018_ltab.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f, newline="")):
            tag = r["ind"]
            if tag in days and ms(r["duration"]) == 500:
                zero = clocks.seconds(clocks.ON[days[tag]][tag]) + clocks.CORRECTION[tag]
                t = zero * 1000 + ms(r["sfromtot"])
                hz = math.nan if r["clickrate"] in {"NA", ""} else float(r["clickrate"])
                result[tag].append((t, hz))
    return result


def profile(a, series):
    lo, hi = ms(a.start), ms(a.end)
    full = sorted((t, v) for t, v in series if lo <= t <= hi - 500)
    if len(full) < 4 or full[0][0] - lo >= 1000 or hi - full[-1][0] - 500 >= 1000:
        return None
    if any(t != full[0][0] + 500 * i or not math.isfinite(v) or v < 0
           for i, (t, v) in enumerate(full)):
        return None
    total = sum(v for _, v in full)
    if total > 0:
        return (len(full), total / len(full),
                1 - total**2 / (len(full) * sum(v*v for _, v in full)))


@dataclass(frozen=True)
class Case(clocks.Case):
    count: int
    mean: float
    cue: float

    def x(self):
        def past(r, shift):
            return [math.log(r.effort), r.depth, r.depth**2, r.speed, r.pitch,
                    math.log(r.duration), r.rate, r.peaks, int(r.fine),
                    math.log((ms(self.b.start) - ms(r.end)) / 1000 - shift)]

        return past(self.p, 0) + past(self.a, self.shift) + [
            abs(self.p.depth - self.a.depth), self.mean, self.cue]


def select(day, marks, shapes, shift, rows):
    lo, hi = SPAN[day]
    previous, out, counts = {}, [], Counter()
    for b in sorted(marks, key=lambda x: (x.start, x.key)):
        p = previous.get(b.tag)
        previous[b.tag] = b
        candidates = [a for a in marks if a.tag != b.tag
                      and 30000 <= ms(b.start) - ms(a.end) - shift * 1000 <= 600000]
        last = max((ms(a.end) for a in candidates), default=None)
        donors = [a for a in candidates if ms(a.end) == last]
        if not ms(lo) <= ms(b.start) < ms(hi):
            reason = "outside"
        elif not p or not 0 < ms(b.start) - ms(p.end) <= 600000:
            reason = "history"
        elif len(donors) != 1:
            reason = "tie" if donors else "no_A"
        elif min(ms(p.start), ms(donors[0].start) + shift * 1000) < ms(lo):
            reason = "early_input"
        elif not all(x.included and x.valid() and x.effort > 0 for x in (p, donors[0])):
            reason = "input_quality"
        elif shapes[donors[0]] is None:
            reason = "bins"
        elif (ms(b.end) > ms(hi) or b.duration <= 0
              or not math.isfinite(b.effort) or b.effort <= 0):
            reason = "follow_up"
        else:
            out.append(Case(b, p, donors[0], shift, *shapes[donors[0]]))
            reason = "scored"
        counts[reason] += 1
        if rows and reason != "scored":
            print("skip", b.key, reason)
    print("inventory", day, shift, len(marks), dict(counts))
    return out


def design(cases):
    return np.array([c.x() for c in cases]), np.log([c.b.effort for c in cases])


def fit(cases, include):
    x, y = design(cases)
    keep = x.max(0) != x.min(0)
    keep[-1] &= include
    center = x.mean(0)
    z = (x[:, keep] - center[keep]) / x[:, keep].std(0)
    slope = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (y - y.mean()))
    beta = np.zeros(x.shape[1])
    beta[keep] = slope / x[:, keep].std(0)
    return y.mean() - center @ beta, beta


def evaluate(cases, models, rows=False):
    x, y = design(cases)
    pred = np.column_stack([x[:, 0]] + [b + x @ w for b, w in models])
    losses = (pred - y[:, None])**2
    if rows:
        print("columns B P A age_s bins concentration log_effort repeat context cue SE_repeat SE_context SE_cue")
        for c, v, f, e in zip(cases, y, pred, losses):
            print("case", c.b.key, c.p.key, c.a.key, round(c.b.start - c.a.end, 3),
                  c.count, *[f"{u:.12f}" for u in (c.cue, v, *f, *e)])
    return losses, pred[:, -1] - y


def report(label, cases, loss, keep=lambda c: True):
    index = [i for i, c in enumerate(cases) if keep(c)]
    if not index:
        print(label, 0)
        return
    a = {cases[i].a: cases[i].count for i in index}
    sub = loss[index]
    print(label, len(index), "unique_A", len(a), "bins", sum(a.values()),
        "repeat context cue", *(f"{v:.9f}" for v in sub.mean(0)),
        "better", int(sum(sub[:, 2] < sub[:, 1])))


def challenge(cases, losses):
    first = {}
    for c in cases:
        first.setdefault(c.a, c.b)
    for tag in sorted({c.b.tag for c in cases}):
        report(tag, cases, losses, lambda c, tag=tag: c.b.tag == tag)
    report("no_run", cases, losses, Case.clean)
    report("first", cases, losses, lambda c: first[c.a] == c.b)
    report("before_P", cases, losses, lambda c: c.a.end < c.p.start)
    report("after_P", cases, losses, lambda c: c.a.end > c.p.end)
    # Post hoc. Keeping one use per A still lets a buzz fill other roles.
    for order in (1, -1):
        used, chosen = set(), set()
        for c in cases[::order]:
            if used.isdisjoint((c.b, c.p, c.a)):
                chosen.add(c)
                used.update((c.b, c.p, c.a))
        report(f"disjoint {order}", cases, losses, chosen.__contains__)
    gain = losses[:, 1] - losses[:, 2]
    hours = np.array([ms(c.b.start) // 3600000 for c in cases])
    omit = [gain[hours != h].mean() for h in np.unique(hours)]
    print("omit_hour", len(omit), min(omit), max(omit))


def rotations(cases, residual, slope, rng):
    # Shift the distinct donor sequence, so copies always move as one.
    diff = np.zeros((999, len(cases)))
    for tag in sorted({c.a.tag for c in cases}):
        cues = {c.a: c.cue for c in cases if c.a.tag == tag}
        order = sorted(cues, key=lambda a: a.end)
        values = np.array([cues[a] for a in order])
        shifts = rng.integers(len(order), size=999)
        for i, c in enumerate(cases):
            if c.a.tag == tag:
                diff[:, i] = values[(order.index(c.a) - shifts) % len(order)] - c.cue
    return ((residual + slope * diff)**2 - residual**2).mean(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--train-only", action="store_true")
    args = parser.parse_args()
    marks = clocks.read(args.archive, not args.train_only)  # checks ZIP before either CSV
    series = bins(args.archive, {r.tag: d for d in marks for r in marks[d]})
    shapes = {r: profile(r, series[r.tag]) for day in marks.values() for r in day}
    train = select(TRAIN, marks[TRAIN], shapes, 0, args.rows)
    models = [fit(train, include) for include in (False, True)]
    slope = models[1][1][-1]
    print("concentration coefficient", slope)
    report("fit", train, evaluate(train, models, args.rows)[0])
    if args.train_only:
        return
    rng = np.random.default_rng(101)
    deltas = []
    for day in TEST:
        for shift in (0, -10, 10):
            rows = args.rows and shift == 0
            cases = select(day, marks[day], shapes, shift, rows)
            losses, residual = evaluate(cases, models, rows)
            report(f"{day} {shift}", cases, losses)
            if shift == 0:
                challenge(cases, losses)
                deltas.append(rotations(cases, residual, slope, rng))
    print("rotations at least as good", int(sum(np.mean(deltas, axis=0) <= 0)), "/ 999")


if __name__ == "__main__":
    main()
