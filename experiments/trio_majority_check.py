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
                if j < 3 and int(r[(2, 10, 4)[j]]) < 8:
                    continue
                first = (4, 12, 6, 13)[j]
                g = list(map(float, r[first:first+7]))
            except ValueError:
                continue
            if min(g) > 0 and np.isfinite(g).all() and (not floor or min(g) >= .010):
                raw.append((day, i, g))
    counts = Counter(k for k, *_ in raw)
    days, lines, x = zip(*(v for v in raw if counts[v[0]] > 1))
    return days, np.array(lines), np.asarray(x)


def donors(source, future):
    dates, ids, raw = source
    # First retain the best candidate in each date, then compare dates.
    order = np.argsort(dates, kind="stable")
    blocks = np.cumsum([0, *Counter(np.asarray(dates)[order]).values()])[:-1]
    x = np.asarray([[log(u) for u in row[1:4]] for row in raw])
    scale = [pstdev(col) for col in x.T]
    result = []
    for row in future:
        distance = sum(((x[:, j]-log(row[j+1]))/scale[j])**2 for j in range(3))
        minima = np.minimum.reduceat(distance[order], blocks)
        matches = distance[order] == np.repeat(minima, np.diff(np.r_[blocks,len(order)]))
        index = np.minimum.reduceat(np.where(matches, order, len(order)), blocks)
        result.append(index[np.lexsort((ids[index], minima))[:25]])
    return result


def terms(raw):
    x, y, levels = [], [], []
    for a,b,c,d,e,f,g in raw:
        flags = [b>a, c>a, d>a]
        n = sum(flags)
        x.append([1., log(a), log(b), log(c), log(d), log(a+b+c+d), abs(log(d/c)),
                  *flags, log(median([b,c,d])/a), n >= 2])
        levels.append(n)
        y.append(sum(u>a for u in (e,f,g)) >= 2)
    return np.array(x), np.array(y, dtype=float), levels


def check(src, dst, source, test, stream):
    train_days, ids, raw = source
    days, lines, future = test
    neighbors = donors(source, future)
    x, y, counts = terms(raw)
    z, actual, test_counts = terms(future)
    sd = np.array([pstdev(v) for v in x.T])
    estimates = []
    for keep in (list(range(7)), [*range(7),11], list(range(11)), list(range(12))):
        m = np.vstack((x, np.diag(sqrt(10)*sd)))[:, keep]
        q, r = np.linalg.qr(m)
        beta = np.linalg.solve(r, q.T@np.r_[y, np.zeros(len(sd))])
        estimates.append(z[:, keep]@beta)
    fixed = {}
    for n in range(4):
        examples = [v for level,v in zip(counts,y) if level == n]
        fixed[n] = (sum(examples)+1)/(len(examples)+2)
    maximum = 0.
    groups = defaultdict(list)
    for i, line in enumerate(lines):
        origin, dest, row, *fields = next(stream)
        assert (origin, dest, int(row)) == (src, dst, line)
        chosen = neighbors[i]
        assert np.array_equal(ids[chosen], list(map(int, fields[:25])))
        assert len({train_days[j] for j in chosen}) == 25
        fake = [sum(u>future[i,0] for u in raw[j,4:]) >= 2 for j in chosen]
        pred = [max(0.,min(1.,v[i])) for v in estimates]+[fixed[test_counts[i]], fmean(fake)]
        maximum = max(maximum, max(abs(a-float(b)) for a,b in
                                   zip([actual[i], *pred], fields[25:], strict=True)))
        vals = [(v-actual[i])**2 for v in pred]
        vals.extend(fmean((v-f)**2 for f in fake) for v in pred[2:4])
        groups[days[i]].append(vals)
    assert maximum < 1e-8
    means = [list(map(fmean, zip(*rows))) for rows in groups.values()]
    gains = []
    for _,_,base,cue,count,match,subbase,subcue in means:
        gains.append([base-cue,count-cue,match-cue,base-cue-subbase+subcue])
    print(src,dst,len(lines),int(actual.sum()),len(groups),"max difference",maximum)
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
