"""Independent check by ratios from raw durations and an unscaled QR fit."""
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


def terms(raw):
    a, b, c, d, e, f = raw.T
    u, v, w = np.log(b/a), np.log(d/c), np.log(f/e)
    matrix = np.column_stack((np.ones(len(a)), np.log(raw[:, :4]), np.log(a+b+c+d),
                              abs(v), abs(u), -abs(np.log((a*d)/(b*c))),
                              -abs(np.log((a*c)/(b*d)))))
    return matrix, u, w


def check(src, dst, source, test, stream):
    _, ids, raw = source
    days, lines, future = test
    x, u, w = terms(raw)
    z, ref, actual = terms(future)
    y = -abs(w-u)
    sd = np.array([pstdev(v) for v in x.T])
    # Last columns are the absolute opening ratio and the two
    # alternatives for matching signed ratios.
    estimates = []
    for extra in ([], [8], [7], [7,8], [7,9]):
        keep = list(range(7))+extra
        m = np.vstack((x, np.diag(sqrt(10)*sd)))[:, keep]
        q, r = np.linalg.qr(m)
        beta = np.linalg.solve(r, q.T@np.r_[y, np.zeros(len(sd))])
        estimates.append(z[:, keep]@beta)
    maximum = 0.
    groups = defaultdict(list)
    for i, line in enumerate(lines):
        origin, name, row, *fields = next(stream)
        assert (origin, name, int(row)) == (src, dst, line)
        distance = sum(((x[:, j]-z[i, j])/sd[j])**2 for j in (1,2,3,4))
        chosen = np.lexsort((ids, distance))[:25]
        assert np.array_equal(ids[chosen], list(map(int, fields[:25])))
        truth = -abs(actual[i]-ref[i])
        alternatives = [-abs(w[j]-ref[i]) for j in chosen]
        pred = [v[i] for v in estimates]+[-abs(ref[i]), median(alternatives)]
        maximum = max(maximum, max(abs(a-float(b)) for a,b in
                                   zip([truth, *pred], fields[25:], strict=True)))
        vals = [abs(v-truth) for v in pred]
        vals.extend(fmean(abs(v-r) for r in alternatives) for v in pred[2:4])
        groups[days[i]].append(vals)
    assert maximum < 1e-8
    means = [list(map(fmean, zip(*rows))) for rows in groups.values()]
    gains = []
    for _, _, base, cue, mirror, zero, donor, fakebase, fakecue in means:
        gains.append([v-cue for v in (base, mirror, zero, donor)]+[base-cue-fakebase+fakecue])
    print(src, dst, len(lines), len(groups), "max difference", maximum)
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
