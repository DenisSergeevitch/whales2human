"""T-792. One recipient forecast per common 40 s block on 078."""
import argparse
import hashlib
import math
import random
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, combinations, pairwise
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
CS = dict(a=0, b=122422, c=246684, d=305339)
S = 10**9


class Case(NamedTuple):
    t: int
    b: str
    near: str
    far: str
    count: int
    opposite: bool
    errors: tuple
    subset: tuple


def read(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Check S429C file")
    bins = defaultdict(list)
    counts = Counter()
    with path.open("rb") as f:
        next(f)
        for line in f:
            if b'"sw15_078' not in line:
                continue
            i, t, tag, depth = line.split()
            k = tag.decode()[-2]
            stamp = round(Decimal(t.decode())*S)+CS[k]*10**7
            bins[stamp//(10*S), k].append((stamp, int(i[1:-1]),
                                            math.nan if depth == b"NA" else float(depth)))
            counts[k] += 1
    for v in bins.values():
        v.sort()
    print("clicks", dict(counts))
    return bins


def pace(bin_rows):
    gaps = [y[0]-x[0] for x, y in pairwise(bin_rows)]
    if len(gaps) >= 5 and min(gaps) >= S//4 and max(gaps) <= 3*S//2:
        return math.log(median(gaps)/S)


def collision(x, y):
    stamps = [r[0] for r in y]
    lag = []
    for a in x:
        t = a[0]
        lo = bisect_left(stamps, t-3*S)
        hi = bisect_right(stamps, t+3*S)
        lag.extend(t-u for u in stamps[lo:hi])
    lag.sort()
    size = min(len(x), len(y))

    def found(n):
        return any(q-p <= 4_000_000 for p, q in zip(lag, lag[n-1:]))

    return found(max(4, math.ceil(size/5))), found(max(3, math.ceil(size/10)))


def select(bins, tags, strict, details, audit=None):
    counts, stops = Counter(), Counter()
    for j in range(0, max(i for i, k in bins if k in tags)+1, 4):
        hist, logs, change, z = {}, {}, {}, {}
        for tag in tags:
            parts = [bins.get((j+i, tag), []) for i in range(3)]
            g = list(map(pace, parts))
            if None in g or not math.isfinite(parts[-1][-1][2]):
                continue
            hist[tag] = sum(parts, [])
            logs[tag] = g
            change[tag] = g[2]-g[1]
            z[tag] = hist[tag][-1][2]
        if len(hist) < 3:
            counts["short"] += 1
            continue
        if audit is not None:
            audit[j] = hist
        if any(collision(x, y)[strict] for x, y in combinations(hist.values(), 2)):
            counts["shared"] += 1
            continue
        counts[len(hist)] += 1
        for b in hist:
            others = sorted((abs(z[b]-z[k]), k) for k in hist if k != b)
            if len(set(dist for dist, _ in others)) != len(others):
                stops["tie"] += 1
                continue
            near, far = others[0][1], others[-1][1]
            group = mean(change[k] for _, k in others)
            pred = .75*logs[b][2]+.25*logs[b][1]
            updates = (0., change[near], change[far], group, change[near]-group)
            forecasts = [pred+.1*v for v in updates]
            target = pace(bins.get((j+3, b), []))
            if target is None:
                stops["continuation"] += 1
                continue
            opposite = change[near]*change[far] < 0
            errors = tuple((p-target)**2 for p in forecasts)
            stops["scored"] += 1
            if details:
                print("case", j*10, b, near, far, len(hist), int(opposite),
                      *(hist[k][-1][1] for k in (b, near, far)),
                      others[0][0], others[-1][0], *updates[1:4], target, *forecasts)
            subset = ()
            if len(others) == 3:
                loss = [(pred+.1*change[k]-target)**2 for _, k in others]
                subset = tuple(mean(v) for v in zip(*combinations(loss, 2)))
            yield Case(j*10, b, near, far, len(hist), opposite, errors, subset)
    print("blocks", dict(counts), "recipients", dict(stops))


def score(label, rows):
    blocks = defaultdict(list)
    for r in rows:
        blocks[r.t].append(r.errors)
    within = [[mean(col) for col in zip(*v)] for v in blocks.values()]
    loss = [mean(col) for col in zip(*within)]
    print(label, len(rows), len(blocks), *loss)
    return loss


def surrogate(bins, audit, rows):
    rng = random.Random(792)
    flags = [[set() for _ in range(99)] for _ in range(2)]
    actual = [set(), set()]
    for j, hist in audit.items():
        observed = [collision(x, y) for x, y in combinations(hist.values(), 2)]
        for rule in (0, 1):
            if any(v[rule] for v in observed):
                actual[rule].add(j*10)
        for draw in range(99):
            trains = []
            for k in sorted(hist):
                train = []
                for i in range(j, j+3):
                    marks = bins[i, k]
                    gaps = [q[0]-p[0] for p, q in pairwise(marks)]
                    rng.shuffle(gaps)
                    train.extend((t,) for t in accumulate(gaps, initial=marks[0][0]))
                    assert train[-1][0] == marks[-1][0]
                trains.append(train)
            hits = [collision(x, y) for x, y in combinations(trains, 2)]
            for rule in (0, 1):
                if any(v[rule] for v in hits):
                    flags[rule][draw].add(j*10)
    for mode in (0, 1):
        for label, values in (("excluded", list(map(len, flags[mode]))),
                              ("overlap", [len(f & actual[mode]) for f in flags[mode]])):
            print("surrogate", mode, label, len(actual[mode]), min(values), median(values), max(values))
    changes = defaultdict(list)
    for r in rows:
        changes[r.t].append(r.errors[1]-r.errors[2])
    contrasts = [mean(mean(v) for t, v in changes.items() if t not in f) for f in flags[1]]
    print("surrogate near minus far", min(contrasts), median(contrasts), max(contrasts),
          "near wins", sum(c < 0 for c in contrasts))


def run(bins, details):
    print("corrected primary, whole blocks before the 078c break")
    early = {k: v for k, v in bins.items()
             if k[1] in "abc" and (k[0]//4+1)*4000-CS["c"] <= 1634600}
    measured = list(select(early, "abc", False, details))
    score("measured", measured)
    score("measured opposite", [r for r in measured if r.opposite])
    for tag in "abc":
        score("measured B "+tag, [r for r in measured if r.b == tag])
        score("measured omit B "+tag, [r for r in measured if r.b != tag])
    for h in sorted({r.t//3600 for r in measured}):
        score(f"measured omit hour {h}", [r for r in measured if r.t//3600 != h])
    score("measured strict", list(select(early, "abc", True, False)))
    print("original unsupported four-tag alignment")
    audit = {}
    rows = list(select(bins, "abcd", False, details, audit))
    score("all", rows)
    score("opposite", [r for r in rows if r.opposite])
    for n in (3, 4):
        score(f"tags {n}", [r for r in rows if r.count == n])
    for tag in CS:
        score("B "+tag, [r for r in rows if r.b == tag])
        score("omit B "+tag, [r for r in rows if r.b != tag])
    for h in sorted({r.t//3600 for r in rows}):
        score(f"omit hour {h}", [r for r in rows if r.t//3600 != h])
    score("without d", list(select(bins, "abc", False, False)))
    score("strict", list(select(bins, "abcd", True, False)))
    four = [r for r in rows if r.count == 4]
    score("two donors", [r._replace(errors=r.subset) for r in four])
    for k in CS:
        score("four B "+k, [r for r in four if r.b == k])
        score("four omit B "+k, [r for r in four if r.b != k])
    for h in sorted({r.t//3600 for r in four}):
        score(f"four hour {h}", [r for r in four if r.t//3600 == h])
    by_loss = sorted(rows, key=lambda r: r.errors[1]-r.errors[2])
    for r in (by_loss[0], by_loss[-1]):
        print("extreme", r.t, r.b, r.near, r.far, r.errors[1], r.errors[2])
    surrogate(bins, audit, rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(read(args.file), args.rows)
