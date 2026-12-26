"""Exact conditional comparisons for #270. Run from the root as in plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby
from math import comb
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import mean
from typing import NamedTuple

PARENT = Path(__file__).resolve().parents[1] / "target_clock.py"
PARENT_SHA = "c4603a7b3532fb6b10a7c3464c7b8723981f832809f2a39018a7eef6d5e33724"
SPLIT = ("sw061b002", "sw061b003", "sw061b004")


def conversations(groups, path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        marks = [(Decimal(r["TsTo"]), int(Decimal(r["Bout"])))
                 for r in csv.DictReader(f) if r["Tag"].lower() == "sw061b"]
    labels, distant, files = {}, set(), []
    for rec in SPLIT:
        calls = sorted(groups[rec], key=lambda c: (c.start, c.row))
        tied = []
        for c in calls:
            gap = min(abs(t - c.start) for t, _ in marks)
            nearest = {b for t, b in marks if abs(t - c.start) == gap}
            labels[c.row] = min(nearest)
            if len(nearest) > 1:
                tied.append(c.row)
            if gap > Decimal(".002"):
                distant.add(c.row)
        runs = [len(list(g)) for _, g in groupby(calls, lambda c: labels[c.row])]
        files.append(([c.row for c in calls], runs))
        print(rec, len(calls), "calls,", len(runs), "runs, cross-Bout ties", tied)
    print("S01 rows over 2 ms from S19A:", sorted(distant))
    return labels, distant, files


def risk_set(parent, groups, bad, labels):
    split = defaultdict(list)
    for rec, calls in groups.items():
        for c in calls:
            split[rec, labels.get(c.row)].append(c)
    trials = []
    # Preserve REC in the output. Separate lists implement the changed boundaries.
    for (rec, _), calls in sorted(split.items()):
        trials.extend(parent["events"]({rec: calls}, bad, views=()))
    print("triples, lost at A5, 500 ms, both:", len(trials),
          sum(x.lag <= x.span for x in trials), sum(x.lag <= Decimal(".5") for x in trials),
          sum(x.lag <= min(x.span, Decimal(".5")) for x in trials))
    return trials


class Forecast(NamedTuple):
    rec: str
    cell: tuple
    row: int
    fast: bool
    early: bool
    loss: F
    gain: F
    step: F


def fit(trials, omit=None):
    cases = [x for x in trials if x.lag > 1 and x.rec[2:6] != omit]
    out = []
    for x in cases:
        peers = [y for y in cases if y.rec[2:6] != x.rec[2:6] and y.cell == x.cell]
        p = F(1 + sum(y.lag <= 3 for y in peers), 2 + len(peers))
        lo, hi = max(0, p - F(1, 10)), min(1, p + F(1, 10))
        fast, early = x.span < Decimal(".5"), x.lag <= 3
        loss = (p - early) ** 2
        gain = loss - ((hi if fast else lo) - early) ** 2
        out.append(Forecast(x.rec, x.cell, x.rows[1], fast, early, loss, gain, 2 * (hi - lo)))
    return out


def overlap_counts(rows, rotate):
    """Multiplicity of each number of fast openings paired with early returns."""
    n = len(rows)
    if rotate:
        return Counter(sum(x.early and rows[(i + s) % n].fast for i, x in enumerate(rows))
                       for s in range(n))
    f, e = sum(x.fast for x in rows), sum(x.early for x in rows)
    return {k: comb(e, k) * comb(n - e, f - k)
            for k in range(max(0, f + e - n), min(f, e) + 1)}


def exact(cases, labels, rotate=False, detail=False):
    """Distribution of change from observed equal-date gain, with ties exact."""
    sizes = Counter(x.rec[2:6] for x in cases)
    groups = defaultdict(list)
    for x in cases:
        groups[x.rec, x.cell, labels.get(x.row)].append(x)
    dist = {F(0): 1}
    movable = informative = 0
    for key, rows in groups.items():
        if len({x.fast for x in rows}) < 2:
            continue
        movable += len(rows)
        multiplicity = overlap_counts(rows, rotate)
        observed = sum(x.fast and x.early for x in rows)
        if detail:
            print(" ", key, "n, fast, early, both:", len(rows), sum(x.fast for x in rows),
                  sum(x.early for x in rows), observed, "A rows:", [x.row for x in rows])
        if len(multiplicity) == 1:
            continue
        informative += len(rows)
        step = rows[0].step / (sizes[key[0][2:6]] * len(sizes))
        updated = Counter()
        for k, count in multiplicity.items():
            for delta, ways in dist.items():
                updated[delta + (k - observed) * step] += ways * count
        dist = updated
    total = sum(dist.values())
    tail = F(sum(n for d, n in dist.items() if d >= 0), total)
    floor = F(dist[max(dist)], total)
    shift = sum(d * n for d, n in dist.items()) / total
    return tail, floor, shift, movable, informative


def report(name, cases, labels, **options):
    tail, floor, shift, movable, informative = exact(cases, labels, **options)
    days = defaultdict(list)
    for x in cases:
        days[x.rec[2:6]].append(x)
    gain = mean(mean(x.gain for x in day) for day in days.values())
    loss = mean(mean(x.loss for x in day) for day in days.values())
    scores = " ".join(f"{float(v):+.7f}" for v in (loss, loss - gain, gain, gain + shift))
    print(name, len(cases), sum(x.early for x in cases), movable, informative, scores,
          tail, f"({float(tail):.7f})", floor)
    return tail


def cut_check(files, cases, real_tail):
    rng = Random(20261226)
    tails = []
    for _ in range(999):
        fake = {}
        for rows, runs in files:
            lengths = runs.copy()
            rng.shuffle(lengths)
            ids = (i for i, length in enumerate(lengths) for _ in range(length))
            fake.update(zip(rows, ids, strict=True))
        tails.append(exact(cases, fake)[0])
    print("reordered lengths, tails >= real:", sum(t >= real_tail for t in tails),
          "of 999, ties:", tails.count(real_tail), "range:", min(tails), max(tails))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--rows", action="store_true", help="show each triple and its losses")
    args = parser.parse_args()
    if sha256(PARENT.read_bytes()).hexdigest() != PARENT_SHA:
        raise SystemExit("Unexpected target_clock.py version")
    parent = run_path(str(PARENT))
    if sha256(args.s19a.read_bytes()).hexdigest() != parent["HASHES"][1]:
        raise SystemExit("Unexpected S19A version")
    groups, bad = parent["read"]([args.s01])  # checks S01 before parsing
    labels, distant, files = conversations(groups, args.s19a)
    trials = risk_set(parent, groups, bad, {})
    cases = fit(trials)
    if args.rows:
        by_row = {x.row: x for x in cases}
        print("REC, B/A/B rows, split Bout, cell, fast, early, history loss, tempo loss")
        for t in trials:
            a = t.rows[1]
            x = by_row.get(a)
            print(t.rec, t.rows, labels.get(a), t.cell, t.span < Decimal(".5"),
                  (x.early, float(x.loss), float(x.loss - x.gain)) if x else "already started")
    print("scope n early movable informative history updated gain mean_shuffle tail (decimal) min_tail")
    report("REC", cases, {}, detail=True)
    tail = report("Bout", cases, labels, detail=True)
    print("distant scored A rows:", sorted(distant.intersection(x.row for x in cases)))
    report("singletons", cases, labels | {j: ("fixed", j) for j in distant})
    report("rotation", cases, labels, rotate=True)
    for day in parent["DAYS"][:-1]:
        part = [x for x in cases if x.rec[2:6] == day]
        if part:
            report(day + "-REC", part, {})
            report(day + "-Bout", part, labels)
            report("omit-" + day, fit(trials, day), labels)
        else:
            print(day, "no forecasts")
    cut_check(files, cases, tail)
    rebuilt = risk_set(parent, groups, bad, labels)
    a, b = ({x.rows: x.cell for x in sample} for sample in (trials, rebuilt))
    print("lost", sorted(a.keys() - b.keys()), "added", sorted(b.keys() - a.keys()))
    print("changed cells", [(r, a[r], b[r]) for r in sorted(a.keys() & b.keys()) if a[r] != b[r]])
    report("rebuilt", fit(rebuilt), labels)


if __name__ == "__main__":
    main()
