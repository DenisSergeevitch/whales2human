"""Predict a third local role after two starts. See thirdvoice-plan.md."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
import math
from pathlib import Path
from statistics import fmean

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = dict(sw106a="2014-04-16", sw114a="2014-04-24", sw119a="2014-04-29",
             sw061b="2015-03-02", sw078a="2015-03-19", sw085a="2015-03-26",
             sw090a="2015-03-31")
MS = 1_000_000  # integer nanoseconds
S = 1000 * MS


@dataclass
class Call:
    row: int  # CSV header is line 1
    role: int
    start: int
    gaps: tuple
    clicks: tuple


@dataclass
class Case:
    rec: str
    rows: tuple
    features: tuple
    close: int
    outside: int
    clear: int  # time from latest previous ending to C
    seen: bool  # C's role in pre-A history
    crossing: bool  # earlier outside click during pair

    @property
    def day(self):
        return self.rec[:6]


def ns(value):
    x = Decimal(value) * S
    if not x.is_finite() or x != int(x):
        raise ValueError(value)
    return int(x)


def load(path):
    if sha256(path.read_bytes()).hexdigest() != S01:
        raise SystemExit("Expected the S01 dialogue CSV listed in SOURCES.md")
    segments = defaultdict(list)
    with path.open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            if rec[:6] not in DATES:
                continue
            n, role, t = int(r["nClicks"]), int(r["Whale"]), ns(r["TsTo"])
            gaps = tuple(ns(r[f"ICI{k}"]) for k in range(1, n))
            if n < 1 or role < 1 or any(g <= 0 for g in gaps):
                raise ValueError(f"Invalid data on line {i}")
            segments[rec].append(Call(i, role, t, gaps, tuple(accumulate(gaps, initial=t))))
    for calls in segments.values():
        calls.sort(key=lambda x: (x.start, x.row))
    return segments


def features(a, b, history, outside, deadline):
    ah = [x for x in history if x.role == a.role]
    bh = [x for x in history if x.role == b.role]
    recent = [x.start for x in outside if x.role == outside[-1].role]

    def age(group):
        return (a.start - group[-1].start) / S if group else 30

    return (len(ah), len(bh), len(outside), len({x.role for x in outside}),
            age(ah), age(bh), age(outside),
            (recent[-1] - recent[-2]) / S if len(recent) > 1 else 30,
            int(history[-1] is outside[-1]), bisect_right(a.clicks, deadline),
            bisect_right(b.clicks, deadline), (b.start - a.start) / S)


def scan(rec, calls, counts, details):
    starts = [x.start for x in calls]
    freq = Counter(starts)
    marks = sorted((t, x.row) for x in calls for t in x.clicks)
    times = [m[0] for m in marks]

    def contested(x, until):
        lo = bisect_left(times, x.start - 2 * MS)
        hi = bisect_right(times, min(x.start + 2 * MS, until))
        return any(i != x.row for _, i in marks[lo:hi])

    for j, b in enumerate(calls[1:], 1):
        a = calls[j - 1]
        lag = b.start - a.start
        close = int(lag <= 250 * MS)
        c = calls[j + 1] if j + 1 < len(calls) else None
        decision = b.start + S
        pair = {a.role, b.role}
        history = calls[bisect_left(starts, a.start - 30 * S):j - 1]
        outside = [x for x in history if x.role not in pair]

        if freq[a.start] > 1 or freq[b.start] > 1:
            reason = "tie"
        elif a.role == b.role:
            reason = "same"
        elif lag > 1500 * MS:
            reason = "wide"
        elif not outside:
            reason = "no-history"
        elif c and c.start <= decision:
            reason = "already"
        elif contested(a, decision) or contested(b, decision):
            reason = "contested"
        elif (all(len(x.clicks) >= 5 and x.clicks[4] <= decision for x in (a, b))
              and all(abs(u - v) <= 2 * MS for u, v in zip(a.gaps[:4], b.gaps[:4]))):
            reason = "copy"
        else:
            # No outcome-dependent filtering before this point.
            x = features(a, b, history, outside, decision)
            if not c or c.start > b.start + 5 * S:
                reason = "missing"
            elif contested(c, c.start + 2 * MS):
                reason = "ambiguous-C"
            elif c.start <= (last := max(z.clicks[-1] for z in calls[:j + 1])):
                reason = "occupied"
            else:
                reason = "scored"
                crossing = any(a.start <= t <= decision for z in calls[:j - 1]
                               if z.role not in pair for t in z.clicks)
                yield Case(rec, (a.row, b.row, c.row), x, close, int(c.role not in pair),
                           c.start - last, any(z.role == c.role for z in history), crossing)

        counts[reason, close] += 1
        if details and reason != "scored":
            print("skip", rec, a.row, b.row, c.row if c else "-", close, reason)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sigmoid(x):
    return (1 + math.tanh(x / 2)) / 2


def solve(matrix, rhs):
    # Eliminate and back-substitute. The penalized Hessian is positive definite.
    n = len(rhs)
    for i in range(n):
        row = matrix[i]
        for j in range(i + 1, n):
            factor = matrix[j][i] / row[i]
            rhs[j] -= factor * rhs[i]
            for k in range(i, n):
                matrix[j][k] -= factor * row[k]
    out = [0.] * n
    for i in reversed(range(n)):
        out[i] = (rhs[i] - dot(matrix[i], out)) / matrix[i][i]
    return out


def fit_predict(train, test, features_by_row):
    columns = list(zip(*(features_by_row[r.rows] for r in train)))
    means = [fmean(c) for c in columns]
    scales = [math.sqrt(fmean((x - m)**2 for x in c)) or 1
              for c, m in zip(columns, means)]

    def vector(r):
        return [1.] + [(v - m) / s for v, m, s in zip(features_by_row[r.rows], means, scales)]

    X = [vector(r) for r in train]
    n = len(means) + 1
    beta = [0.] * n
    for _ in range(50):
        hess = [[0.] * n for _ in range(n)]
        grad = [0.] + [10 * b for b in beta[1:]]
        for i in range(1, n):
            hess[i][i] = 10
        for x, r in zip(X, train):
            p = sigmoid(dot(x, beta))
            for i, v in enumerate(x):
                grad[i] += (p - r.outside) * v
                w = v * p * (1 - p)
                for j in range(i + 1):
                    hess[i][j] += w * x[j]
        for i in range(n):
            for j in range(i):
                hess[j][i] = hess[i][j]
        step = solve(hess, grad)
        beta = [b - s for b, s in zip(beta, step)]
        if max(map(abs, step)) < 1e-9:
            return [sigmoid(dot(vector(r), beta)) for r in test], beta[-1]
    raise RuntimeError("Newton iteration failed to converge")


def evaluate(cases, label, shift=0, details=False):
    groups = defaultdict(list)
    base, extra = {}, {}
    for r in cases:
        groups[r.rec].append(r)
        base[r.rows] = r.features
    for block in groups.values():
        for i, r in enumerate(block):
            extra[r.rows] = r.features + (block[(i - shift) % len(block)].close,)
    results, scored = [], []
    for day in DATES:
        test = [r for r in cases if r.day == day]
        train = [r for r in cases if r.day != day]
        if not test:
            continue
        if len({r.outside for r in train}) < 2:
            print(label, day, "untrainable")
            continue
        p, _ = fit_predict(train, test, base)
        q, slope = fit_predict(train, test, extra)

        def brier(pred):
            return fmean((r.outside - f)**2 for r, f in zip(test, pred))

        scores = brier(p), brier(q), slope
        results.append(scores)
        scored.extend(test)
        if label in {"primary", "no-outside-crossing"}:
            print("fold", DATES[day], rates(test), "brier, slope", *fmt(scores))
            if details:
                for r, u, v in zip(test, p, q):
                    print("case", r.rec, *r.rows, r.close, r.outside, int(r.seen),
                          r.clear / MS, *fmt([u, v, (u - r.outside)**2, (v - r.outside)**2]),
                          int(r.crossing))
    if not results:
        print(label, "no scores")
        return math.nan, [], []
    a, b = [fmean(col) for col in list(zip(*results))[:2]]
    print(label, len(results), "dates", rates(scored), "base, step, gain", *fmt([a, b, a-b]))
    return a - b, scored, [s for _, _, s in results]


def fmt(values):
    return [f"{v:.9f}" for v in values]


def rates(cases):
    def rate(k):
        selected = [r for r in cases if r.close == k]
        return f"{sum(r.outside for r in selected)}/{len(selected)}"
    return f"close {rate(1)} other {rate(0)}"


def challenge(cases, label, details=False):
    gain, scored, slopes = evaluate(cases, label, details=details)
    days = sorted({r.day for r in scored})
    mixed = sum(len({r.close for r in scored if r.day == d}) == 2 for d in days)
    checks = [evaluate([r for r in cases if r.day != d], "drop-" + d)[0] for d in days]
    decoys = [evaluate(cases, f"shift-{k}", shift=k)[0] for k in range(1, 21)]
    print("mixed dates", mixed, "decoys >= gain", sum(x >= gain for x in decoys))
    support = (mixed >= 4 and all(sum(r.close == k for r in scored) >= 30 and
                                 sum(r.outside == k for r in scored) >= 20 for k in (0, 1)))
    return gain, support, checks + slopes, decoys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    segments = load(args.csv)
    cases, pooled = [], set()
    total = Counter()
    if args.details:
        print("skip REC A B next-line-or-none close reason")
        print("case REC A B C close outside C-seen clearance-ms p-base p-step loss-base loss-step crossing")
    for day, date in DATES.items():
        counts = Counter()
        subset = {k: v for k, v in segments.items() if k.startswith(day)}
        for rec, calls in subset.items():
            last = {}
            for x in calls:
                if x.role in last and last[x.role].clicks[-1] >= x.start:
                    print("same-label overlap", rec, last[x.role].row, x.row)
                    pooled.add(rec)
                last[x.role] = x
            cases.extend(scan(rec, calls, counts, args.details))
        rows = [x for calls in subset.values() for x in calls]
        print(date, day, len(subset), "REC", len(rows), "rows",
              sum(len(x.clicks) for x in rows), "clicks", sum(counts.values()), "adjacent")
        print("close / other", {k: (counts[k, 1], counts[k, 0])
                                 for k in sorted({k for k, _ in counts})})
        total.update(counts)
    print("total close / other", {k: (total[k, 1], total[k, 0])
                                  for k in sorted({k for k, _ in total})})
    for rec in sorted({r.rec for r in cases}):
        print(rec, rates([r for r in cases if r.rec == rec]))
    print("outside outcomes by (close, C seen)", Counter((r.close, r.seen) for r in cases if r.outside))
    gain, support, checks, decoys = challenge(cases, "primary", args.details)
    largest = max(segments, key=lambda k: len(segments[k]))
    checks.append(evaluate([r for r in cases if r.rec != largest], "drop-" + largest)[0])
    checks.append(evaluate([r for r in cases if r.clear >= 250 * MS], "clear-250")[0])
    checks.append(evaluate([r for r in cases if r.rec not in pooled], "no-self-overlap")[0])
    if not support:
        print("Inconclusive: insufficient support")
    elif gain <= 0:
        print("Retire the step forecast here")
    elif gain >= .005 and all(x > 0 for x in checks) and all(gain > x for x in decoys):
        print("Exploratory candidate")
    else:
        print("Inconclusive: magnitude or robustness")

    print("Post hoc diagnostic only")
    challenge([r for r in cases if not r.crossing], "no-outside-crossing")


if __name__ == "__main__":
    main()
