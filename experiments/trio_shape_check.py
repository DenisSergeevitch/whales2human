"""T-923 independent fraction-based reader, shape features and raw-coordinate QR."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from math import log, sqrt
from fractions import Fraction
from itertools import combinations_with_replacement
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
                g = list(map(Fraction, r[first:first+7]))
            except ValueError:
                continue
            if min(g) > 0 and (not floor or min(g) >= Fraction(1,100)):
                raw.append((day, i, g))
    counts = Counter(k for k, *_ in raw)
    days, lines, x = zip(*(v for v in raw if counts[v[0]] > 1))
    return days, lines, encode(x)


KEYS = ("turn", "compression", "threshold", "grid")


def measure(a, x, y, z):
    low, mid, high = sorted((x, y, z))
    total = x + y + z
    return [y < min(x, z) or y > max(x, z), -log(min(mid/low, high/mid)),
            0 < a-x < y, -max(abs(3*x-total), abs(3*z-total))/(3*total)]


def encode(rows):
    design, early, later = [], [], []
    for a, b, c, d, e, f, g in rows:
        design.append([1., log(a), log(b), log(c), log(d), log(a+b+c+d), abs(log(d/c))])
        early.append(measure(a, b, c, d))
        later.append(measure(a, e, f, g))
    return [np.asarray(v, dtype=float) for v in (design, early, later)]


def expand(matrix, centers):
    a = matrix[:,1:5] - centers
    return np.column_stack([matrix] + [a[:,i]*a[:,j] for i,j in combinations_with_replacement(range(4), 2)])


def fit(x, y):
    scale = np.array([0.] + [pstdev(v) for v in x.T[1:]])
    scale[1:][scale[1:] < 1e-12] = 1.
    q, r = np.linalg.qr(np.vstack((x, np.diag(sqrt(10)*scale))))
    coef = np.linalg.solve(r, q[:len(y)].T@y)
    return coef, coef[-1]*scale[-1]


def check(src, dst, source, test, stream):
    x0, a, y = source[2]
    dates, lines, (z0, c, truth) = test
    centers = [fmean(col) for col in x0.T[1:5]]
    x, z = expand(x0, centers), expand(z0, centers)
    blocks = defaultdict(list)
    for i, date_key in enumerate(dates):
        blocks[date_key].append(i)
    order = np.empty(len(lines), dtype=int)
    for rows in blocks.values():
        split = len(rows)//2
        order[rows] = rows[split:] + rows[:split]
    for k, key in enumerate(KEYS):
        given, target = y[:,k], truth[:,k]
        binary = k in (0,2)
        constant = fmean(given) if binary else median(given)
        history, _ = fit(x, given)
        cue, slope = fit(np.c_[x, a[:,k]], given)
        predicted = np.column_stack([z@history, np.c_[z,c[:,k]]@cue,
                                     np.full(len(z),constant), np.c_[z,c[order,k]]@cue])
        if binary:
            predicted = np.clip(predicted, 0, 1)
        old, _ = fit(x0, given)
        new, _ = fit(np.c_[x0,a[:,k]], given)
        plain = np.column_stack([z0@old, np.c_[z0,c[:,k]]@new])
        if binary:
            plain = np.clip(plain, 0, 1)
        delta = np.c_[target,predicted]
        maximum = 0.
        for i, line in enumerate(lines):
            origin, dest, name, row, *values = next(stream)
            assert (origin, dest, name, int(row)) == (src, dst, key, line)
            discrepancy = max(abs(v-float(w)) for v,w in zip(delta[i], values, strict=True))
            assert discrepancy < 1e-8, (src, dst, key, line, discrepancy)
            maximum = max(discrepancy, maximum)
        diff = np.c_[predicted,plain]-target[:,None]
        losses = diff**2 if binary else abs(diff)
        scores = np.asarray([np.mean(losses[rows],0) for rows in blocks.values()])
        gain = scores[:,[0,2,3]]-scores[:,[1]]
        worst = (gain.sum(0)-gain.max(0))/(len(scores)-1)
        print("checked",src,dst,key,len(lines),len(scores),int(target.sum()) if binary else "-",
              "max difference",maximum)
        print("slope and mean losses",slope,*scores.mean(0))
        print("minimum omissions",*worst)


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
