"""Independent check with source units, per-date search and QR."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from math import log, sqrt
from pathlib import Path
from statistics import fmean, median, pstdev

import numpy as np


DIGESTS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
)
NAMES = ("S01", "S02", "S782M", "S03")


def parse(path, j, pacific_dates, floor):
    assert sha256(path.read_bytes()).hexdigest() == DIGESTS[j]
    raw = []
    with path.open(encoding="utf-8-sig") as f:
        table = csv.reader(f)
        next(table)
        for i, r in enumerate(table, 2):
            try:
                if j == 0:
                    day = date(*reversed(list(map(int, r[1].replace("-", "/").split("/")))))
                elif j == 1:
                    day = date.fromisoformat(r[6])
                    pacific_dates.add(day)
                elif j == 2:
                    day = date(*map(int, r[15:18]))
                else:
                    day = date(int(r[12][:4]), int(r[12][4:6]), int(r[12][6:]))
                    if day in pacific_dates:
                        continue
                if j < 3 and int(r[(2, 10, 4)[j]]) < 7:
                    continue
                first = (4, 12, 6, 13)[j]
                g = list(map(float, r[first:first+6]))
            except ValueError:
                continue
            if min(g) > 0 and np.isfinite(g).all() and (not floor or min(g) >= .010):
                raw.append((day, i, g))
    counts = Counter(k for k, *_ in raw)
    days, lines, x = zip(*(v for v in raw if counts[v[0]] > 1))
    return days, np.array(lines), np.asarray(x)


def inside(x, u, v):
    return (x-u)*(x-v) < 0


def terms(raw, key):
    a, b, c, d = raw[:, :4].T
    ctrl = np.log(c+d) if key == 0 else abs(np.log(c/d))
    base = np.column_stack((np.ones(len(a)), np.log(raw[:, :4]), np.log(a+b+c+d), ctrl))
    spread = np.log(raw[:, :4].max(axis=1)/raw[:, :4].min(axis=1))
    extras = np.column_stack((abs(np.log(b/a)), abs(np.log(c/b)), spread))
    cue = [-abs(np.log((a+b)/(c+d))), inside(c,a,b) != inside(d,a,b),
           np.log(b/np.maximum(a,c)), abs(np.log(a*c/b**2))-abs(np.log(b*d/c**2))][key]
    return np.c_[base, extras, cue]


def target(a, b, c, d, e, f, key):
    if key == 0:
        return -abs(np.log((e+f)/np.sqrt((a+b)*(c+d))))
    if key == 1:
        return (inside(e,c,d) != inside(f,c,d)).astype(float)
    if key == 2:
        return np.log(e/np.maximum(d,f))
    return -abs(np.log(f*c**2/d**3))


def donors(source, future):
    dates, ids, raw = source
    # First retain the best candidate in each date, then compare dates.
    order = np.argsort(dates, kind="stable")
    blocks = np.cumsum([0, *Counter(np.asarray(dates)[order]).values()])[:-1]
    x = np.asarray([[log(u) for u in row[:4]] for row in raw])
    scale = [pstdev(col) for col in x.T]
    result = []
    for row in future:
        distance = sum(((x[:, j]-log(row[j]))/scale[j])**2 for j in range(4))
        minima = np.minimum.reduceat(distance[order], blocks)
        matches = distance[order] == np.repeat(minima, np.diff(np.r_[blocks,len(order)]))
        index = np.minimum.reduceat(np.where(matches, order, len(order)), blocks)
        result.append(index[np.lexsort((ids[index], minima))[:25]])
    return result


def check(src, dst, source, test, stream):
    train_days, ids, raw = source
    days, lines, future = test
    neighbors = donors(source, future)
    for key, name in enumerate(("paired-balance", "interlace", "future-crest", "second-difference")):
        x, z = terms(raw, key), terms(future, key)
        y, actual = target(*raw.T, key), target(*future.T, key)
        sd = np.array([pstdev(v) for v in x.T])
        estimates = []
        for extra in ([], [10], [7,8,9], [7,8,9,10]):
            keep = list(range(7))+extra
            m = np.vstack((x, np.diag(sqrt(10)*sd)))[:, keep]
            q, r = np.linalg.qr(m)
            beta = np.linalg.solve(r, q.T@np.r_[y, np.zeros(len(sd))])
            estimates.append(z[:, keep]@beta)
        maximum = 0.
        groups = defaultdict(list)
        pool = np.mean if key == 1 else np.median
        fixed = pool(y)
        for i, line in enumerate(lines):
            origin, dest, question, row, *fields = next(stream)
            assert (origin, dest, question, int(row)) == (src, dst, name, line)
            chosen = neighbors[i]
            assert np.array_equal(ids[chosen], list(map(int, fields[:25])))
            assert len({train_days[j] for j in chosen}) == 25
            alternatives = target(*future[i,:4], raw[:,4], raw[:,5], key)
            pred = [v[i] for v in estimates]+[fixed, pool(alternatives), pool(alternatives[chosen])]
            if key == 1:
                pred = [max(0., min(1., v)) for v in pred]
            maximum = max(maximum, max(abs(a-float(b)) for a,b in
                                       zip([actual[i], *pred], fields[25:], strict=True)))
            groups[days[i]].append([abs(v-actual[i])**(2 if key == 1 else 1) for v in pred])
        assert maximum < 1e-8
        means = [list(map(fmean, zip(*rows))) for rows in groups.values()]
        gains = [[v-row[3] for v in [row[2], *row[4:]]] for row in means]
        print(src, dst, name, len(lines), len(groups), "max difference", maximum)
        print("scores", *map(fmean, zip(*means)))
        print("minimum omissions", *[min(fmean(col[:i]+col[i+1:]) for i in range(len(col)))
                                    for col in zip(*gains)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs=4, type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument("--floor", action="store_true")
    args = parser.parse_args()
    days = set()
    archive = {name: parse(path, i, days, args.floor)
               for i, (name, path) in enumerate(zip(NAMES, args.inputs))}
    with args.private.open() as f:
        stream = csv.reader(f, delimiter="\t")
        for src in NAMES[:2]:
            for dst in NAMES:
                if src != dst:
                    check(src, dst, archive[src], archive[dst], stream)
        assert next(stream, None) is None
