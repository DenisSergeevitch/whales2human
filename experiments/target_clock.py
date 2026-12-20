"""T02 #270. Keep the first B return fixed while moving the decision time."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate, groupby, pairwise
from pathlib import Path
from random import Random
from statistics import mean
from typing import NamedTuple

DAYS = "106a 114b 119b 061b 078a 085a 090b 103a".split()
HASHES = ("1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
          "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
EPS = D(".002")
HALF = D(".500")


class Call(NamedTuple):
    row: int
    b: bool
    start: D
    gaps: tuple


class Trial(NamedTuple):
    rec: str
    rows: tuple
    span: D
    lag: D
    later: int
    close: bool
    cell: tuple


def read(paths):
    groups, peers, bad = defaultdict(list), defaultdict(list), set()
    for source, path in enumerate(paths):
        if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[source]:
            raise ValueError("Unexpected version: " + path.name)
        with path.open(newline="") as stream:
            for j, r in enumerate(csv.DictReader(stream), 2):
                tag = r["REC"][2:6]
                if source:
                    if r["Tag"] != "sw103a":
                        continue
                    focal = D(r["Focal"]) == 1
                else:
                    if tag[:3] not in {day[:3] for day in DAYS[:-1]}:
                        continue
                    focal = r["Whale"] == "1"
                gaps = tuple(D(r[f"ICI{k}"]) for k in range(1, int(D(r["nClicks"]))))
                if any(not gap.is_finite() or gap <= 0 for gap in gaps):
                    raise ValueError((path.name, j))
                if focal and gaps and not source:
                    pool = peers[tag[:3], len(gaps)]
                    for other, row, prev in pool:
                        if tag != other and all(abs(x-y) <= EPS for x, y in zip(gaps, prev)):
                            bad.update((j, row))
                    pool.append((tag, j, gaps))
                if tag in (DAYS[-1:] if source else DAYS[:-1]):
                    groups[r["REC"]].append(Call(j, focal, D(r["TsTo"]), gaps))
    return groups, bad


def events(groups, bad, views=DAYS, broken=frozenset()):
    audit, counts = Counter(), Counter()
    for rec, calls in sorted(groups.items()):
        calls.sort(key=lambda c: (c.start, c.row))
        day = rec[2:6]
        starts = Counter(c.start for c in calls)
        marks = sorted((t, c.row) for c in calls for t in accumulate(c.gaps, initial=c.start))
        close = set()
        for (t, j), (s, k) in pairwise(marks):
            if j != k and s-t <= EPS:
                close.update((j, k))
        counts[day] += 1
        audit[day, "marks"] += len(marks)
        audit[day, "calls"] += len(calls)
        for i, b in enumerate(calls):
            if not b.b:
                continue
            audit[day, "B"] += 1
            if i+1 == len(calls) or calls[i+1].b:
                audit[day, "no_A"] += 1
                continue
            a = calls[i+1]
            if not 0 < a.start-b.start <= 8:
                audit[day, "age"] += 1
                continue
            # Fix the identities before using A5. Report missingness after
            # the prefix check, preserving the first replay's exclusion order.
            returns = [c for c in calls[i+2:] if c.b and c.start-a.start <= 8]
            if returns and broken.intersection((b.row, a.row, returns[0].row)):
                audit[day, "incomplete"] += 1
                continue
            span = sum(a.gaps[:4])
            if len(a.gaps) < 4 or span > 1:
                audit[day, "no_A5"] += 1
                continue
            if not returns:
                audit[day, "unknown"] += 1
                continue
            target = returns[0]
            trio = b, a, target
            if any(starts[c.start] != 1 for c in trio):
                audit[day, "tie"] += 1
                continue
            if day != "103a" and (b.row in bad or target.row in bad):
                audit[day, "credit"] += 1
                continue
            rows = tuple(c.row for c in trio)
            cell = (a.start-b.start < 2, sum(0 < a.start-c.start <= 8 for c in calls) < 3)
            later = next((c.row for c in returns if c.start > a.start+span), 0)
            if target.start-a.start <= span and later:
                alt = next(c for c in returns if c.row == later)
                if starts[alt.start] != 1 or (day in DAYS[:-1] and alt.row in bad):
                    audit[day, "ambiguous_alternate"] += 1
            audit[day, "kept"] += 1
            yield Trial(rec, rows, span, target.start-a.start, later,
                        bool(close.intersection(rows)), cell)
    for day in views:
        print(day, counts[day], {key: n for (d, key), n in audit.items() if d == day})


def summarize(days):
    for day, trials in days.items():
        for slow in (False, True):
            xs = [x for x in trials if (x.span >= HALF) == slow]
            losses = [x for x in xs if x.lag <= x.span]
            print(day, "slow" if slow else "fast", len(xs), len(losses),
                  sum(bool(x.later) for x in losses), sum(x.lag <= HALF for x in xs),
                  sum(x.lag <= 1 for x in xs), sum(x.close for x in xs))


def compare(days, block=None, draws=0, offset=D(0)):
    # Within any permutation the two day denominators are constant.
    # Average over all assigned spans at each target to get the exact null mean.
    obs, null, decks = {}, {}, []
    for day, trials in days.items():
        if day not in DAYS[:-1]:
            continue
        slow = sum(x.span >= HALF for x in trials)
        fast = len(trials)-slow
        if not slow or not fast:
            continue
        obs[day] = null[day] = 0.
        for _, group in groupby(trials, key=lambda x: x.rec):
            xs = list(group)
            width = block or len(xs)
            for i in range(0, len(xs), width):
                part = xs[i:i+width]
                weights = [[(1/slow if y.span >= HALF else -1/fast)
                            if x.lag <= y.span+offset else 0. for y in part] for x in part]
                obs[day] += sum(row[k] for k, row in enumerate(weights))
                null[day] += sum(map(sum, weights))/len(part)
                if len(part) > 1:
                    decks.append((weights, list(range(len(part)))))
    if not obs:
        print("No mixed dates")
        return
    delta = [obs[d]-null[d] for d in obs]
    print("block", block, "offset", offset, "date: D, expected, excess")
    for d in obs:
        print(d, round(obs[d], 6), round(null[d], 6), round(obs[d]-null[d], 6))
    print("means", mean(obs.values()), mean(null.values()), mean(delta))
    if len(delta) > 1:
        print("drop one excess", {d: (sum(delta)-v)/(len(delta)-1) for d, v in zip(obs, delta)})
    if draws:
        rng = Random(20261220)
        extreme = 0
        for _ in range(draws):
            diff = 0.
            for weights, order in decks:
                rng.shuffle(order)
                diff += sum(row[k]-row[j] for j, (row, k) in enumerate(zip(weights, order)))
            extreme += diff >= -1e-12
        print("upper", extreme, draws, (extreme+1)/(draws+1))


def may(folder):
    import xlrd
    groups = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if not name.startswith(("S04/sw140b", "S04/sw143a")) or not name.endswith(".xls"):
            continue
        rec = Path(name).stem
        data = (folder/Path(name).name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(name)
        sheet = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
        if (rec in ("sw140b_Coda_27", "sw143a_Coda_8")
                or not set(sheet.col_values(1)[1:]) <= {0, 1}):
            print("omit", rec, sheet.nrows-1)
            continue
        groups[rec] = []
        for j in range(1, sheet.nrows):
            values = sheet.row_values(j)[4:]
            times = [D(str(t)) for t in values if t != ""]
            if "" in values[:len(times)] or any(a >= b for a, b in pairwise(times)):
                raise ValueError((rec, j+1))
            groups[rec].append(Call(j+1, sheet.cell_value(j, 1) == 1, times[0],
                                    tuple(b-a for a, b in pairwise(times))))
    return groups


def forecasts(days, omit=None):
    dates = {d: [x for x in xs if x.lag > 1] for d, xs in days.items() if d != omit}
    pred = {}
    for day, xs in dates.items():
        train = [y for d, ys in dates.items() if d in DAYS[:-1] and d != day for y in ys]
        for x in xs:
            peers = [y for y in train if y.cell == x.cell]
            pred[x] = (1+sum(y.lag <= 3 for y in peers))/(2+len(peers))
    return pred


def loss(x, p, fast):
    q = min(1, max(0, p+(.10 if fast else -.10)))
    return (p-(x.lag <= 3))**2, (q-(x.lag <= 3))**2


def challenge(days):
    for omit in [None]+DAYS[:-1]:
        pred = forecasts(days, omit)
        scored = defaultdict(list)
        for x, p in pred.items():
            if x.rec[2:6] in DAYS[:-1]:
                scored[x.rec[2:6]].append(loss(x, p, x.span < HALF))
        per_day = [tuple(map(mean, zip(*pairs))) for pairs in scored.values()]
        print("omit and refit", omit, *map(mean, zip(*per_day)))
        if omit:
            continue
        print("pooled", *map(mean, zip(*(v for pairs in scored.values() for v in pairs))))
        gain = mean(a-b for a, b in per_day)
        for cells in (False, True):
            strata = defaultdict(list)
            for x in pred:
                if x.rec[2:6] in scored:
                    strata[x.rec, x.cell if cells else None].append(x)
            decks, movable = [], Counter()
            for (rec, _), group in strata.items():
                day = rec[2:6]
                n = len(scored[day])*len(scored)
                flags, weights = [], []
                for x in group:
                    flags.append(x.span < HALF)
                    weights.append([(a-b)/n for a, b in
                                    [loss(x, pred[x], False), loss(x, pred[x], True)]])
                if len(set(flags)) > 1:
                    movable[day] += len(flags)
                decks.append((flags, weights))
            rng = Random(20261220)
            gains = []
            for _ in range(9999):
                total = 0.
                for flags, weights in decks:
                    rng.shuffle(flags)
                    total += sum(w[f] for w, f in zip(weights, flags))
                gains.append(total)
            print("cells", cells, "movable", dict(movable))
            print("gain, shuffled, tail", gain, mean(gains),
                  (1+sum(g >= gain-1e-12 for g in gains))/10000)


def predict(days, verbose):
    pred = forecasts(days)
    scores = []
    for day, trials in days.items():
        losses = []
        for x in trials:
            p = q = None
            if x in pred:
                p = pred[x]
                q = min(1, max(0, p+(.10 if x.span < HALF else -.10)))
                losses.append(loss(x, p, x.span < HALF))
            if verbose:
                print("row", day, x.rec, *x.rows, x.span, x.lag, x.later,
                      x.close, x.cell, p, q, "lost" if x.lag <= x.span else "ahead",
                      (x.lag <= 3, *losses[-1]) if p is not None else "abstain")
        if losses:
            means = tuple(map(mean, zip(*losses)))
            print("brier", day, len(losses), sum(1 < x.lag <= 3 for x in trials),
                  *means, "fast", sum(x.span < HALF and x.lag > 1 for x in trials))
            if day in DAYS[:-1]:
                scores.append(means)
    if scores:
        print("development Brier", *map(mean, zip(*scores)))


def reannotate(path, original, days, verbose):
    """Separate membership reconstruction. Match only after selection."""
    groups, peers = defaultdict(list), defaultdict(list)
    bad, broken = set(), set()
    with path.open(newline="") as stream:
        for j, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            tag = rec[2:6]
            if tag[:3] not in {d[:3] for d in DAYS[:-1]}:
                continue
            gaps = tuple(D(r.get(f"ICI{k}", "0")) for k in range(1, int(D(r["nClicks"]))))
            focal = D(r["Focal"]) == 1
            if any(v <= 0 for v in gaps):
                broken.add(j)
                gaps = ()
            elif focal and gaps:
                pool = peers[tag[:3], len(gaps)]
                for other, row, prev in pool:
                    if tag != other and all(abs(x-y) <= EPS for x, y in zip(gaps, prev)):
                        bad.update((j, row))
                pool.append((tag, j, gaps))
            if tag in DAYS[:-1]:
                groups[rec].append(Call(j, focal, D(r["TsTo"]), gaps))
    print("alternate incomplete including other tags", sorted(broken))
    alt = {d: [] for d in DAYS[:-1]}
    for x in events(groups, bad, DAYS[:-1], broken):
        alt[x.rec[2:6]].append(x)
    summarize(alt)
    predict(alt, verbose)
    index = defaultdict(list)
    for rec, calls in groups.items():
        for c in calls:
            if c.row not in broken:
                index[rec[2:6], len(c.gaps)].append(c)
    links, degree = defaultdict(list), Counter()
    for rec, calls in original.items():
        for c in calls:
            for other in index[rec[2:6], len(c.gaps)]:
                if abs(c.start-other.start) > EPS:
                    continue
                ts = accumulate(c.gaps, initial=c.start)
                us = accumulate(other.gaps, initial=other.start)
                if all(abs(a-b) <= EPS for a, b in zip(ts, us)):
                    links[c.row].append(other.row)
                    degree[other.row] += 1
    mapping = {j: v[0] for j, v in links.items() if len(v) == degree[v[0]] == 1}
    counts = Counter()
    for d, ys in alt.items():
        lookup = {y.rows: y for y in ys}
        for x in days[d]:
            key = tuple(mapping.get(i) for i in x.rows)
            y = lookup.get(key)
            label = ("unmatched" if None in key else "changed triple" if not y
                     else "same loss status" if (x.lag <= x.span) == (y.lag <= y.span)
                     else "changed status")
            counts[x.lag <= x.span, label] += 1
            if verbose and label != "same loss status":
                print("crosswalk", d, x.rows, key, label)
        inverse = {tuple(mapping.get(i) for i in x.rows) for x in days[d]}
        if verbose:
            for key in sorted(lookup.keys() - inverse):
                print("alternate only", d, key)
    print("original lost, crosswalk", dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs=2, type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--may", type=Path)
    args = parser.parse_args()
    days = {d: [] for d in DAYS}
    original, bad = read(args.csv)
    for x in events(original, bad):
        days[x.rec[2:6]].append(x)
    if args.may:
        views = ["140b", "143a"]
        days.update({d: [] for d in views})
        for x in events(may(args.may), set(), views):
            days[x.rec[2:6]].append(x)
    print("view class eligible lost replacement by500ms by1s near_mark")
    summarize(days)
    dev = [x for d in DAYS[:-1] for x in days[d]]
    print("lost at fifth, lost at 500 ms", dict(Counter(
        (x.lag <= x.span, x.lag <= HALF) for x in dev)))
    compare(days, draws=9999)
    compare(days, 5, 9999)
    for offset in (-EPS, EPS):
        print("loss flips", offset, sum((x.lag <= x.span) != (x.lag <= x.span+offset)
                                       for x in dev))
        compare(days, offset=offset)
    predict(days, args.rows)
    challenge(days)
    print("mark guard")
    clean = {d: [x for x in xs if not x.close] for d, xs in days.items()}
    summarize(clean)
    compare(clean)
    predict(clean, args.rows)
    if args.may:
        print("May guard with all development training rows retained")
        for d in views:
            pred = forecasts(days)
            pairs = [loss(x, pred[x], x.span < HALF) for x in clean[d] if x in pred]
            print(d, len(pairs), *map(mean, zip(*pairs)))
    reannotate(args.csv[1], original, days, args.rows)
