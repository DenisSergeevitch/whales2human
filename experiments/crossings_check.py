"""Independent recount from four input files and the private crossings output."""
import csv
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from math import log, sqrt
from pathlib import Path
from statistics import fmean, median, pstdev
import sys

import numpy as np


DIGESTS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
)
NAMES = ("S01", "S02", "S782M", "S03")
TESTS = ("three-step-wave", "even-relay", "rank-hollow", "hinge-repeat", "horizon-step")


def parse(path, j, pacific_dates):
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
                if j < 3 and int(r[(2, 10, 4)[j]]) < 6:
                    continue
                first = (4, 12, 6, 13)[j]
                g = list(map(float, r[first:first+5]))
            except ValueError:
                continue
            if min(g) > 0 and np.isfinite(g).all():
                raw.append((day, i, [*map(log, g[:4]), log(sum(g[:4]))], log(g[4])))
    counts = Counter(k for k, *_ in raw)
    days, lines, x, gap = zip(*(v for v in raw if counts[v[0]] > 1))
    return days, np.array(lines), np.asarray(x), np.array(gap)


def outcomes(x, last):
    a, b, c, d, _ = x.T
    if last.ndim == 2:
        a, b, c, d = [z[:, None] for z in (a,b,c,d)]
    return (-np.abs(last-b), (last > a) & (last > c), -np.abs(2*last-b-c)/2,
            ((c > b) & (last > d)) | ((c < b) & (last < d)),
            (np.abs(2*last-c-d)-np.abs(2*last-a-b))/2)


def design(x, q):
    a, b, c, d, _ = x.T
    outer, inner = np.sort([a, d], axis=0), np.sort([b, c], axis=0)
    cue = (outer[0]-outer[1], d-b, outer[0]-inner[1],
           outer[1]-outer[0], inner[1]-outer[1])[q]
    return np.column_stack((np.ones(len(x)), x, np.abs(np.diff(x[:, :4])), cue))


def check(src, dst, source, test, stream):
    _, ids, x, future = source
    days, lines, z, observed = test
    scale = [pstdev(col) for col in x[:, :4].T]
    copied = []
    for line, point in zip(lines, z):
        a, b, i, label, *rows = next(stream)
        assert (a,b,int(i),label) == (src,dst,line,"donor")
        distances = sum(((x[:, j]-point[j])/scale[j])**2 for j in range(4))
        nearest = np.lexsort((ids, distances))[:25]
        assert np.array_equal(ids[nearest], list(map(int, rows)))
        copied.append(future[nearest])
    print(src, dst, "checked donor positions", 25*len(lines))
    synthetic = outcomes(z, np.array(copied))
    for q, key in enumerate(TESTS):
        y, truth = outcomes(x, future)[q], outcomes(z, observed)[q]
        a, b = design(x, q), design(z, q)
        penalties = np.diag([sqrt(10)*pstdev(v) for v in a.T])
        estimates = []
        for n in (6,9):
            for include in (False, True):
                keep = list(range(n)) + ([9] if include else [])
                m = np.vstack((a, penalties))[:, keep]
                rhs = np.r_[y, np.zeros(10)]
                coef = np.linalg.lstsq(m, rhs, rcond=None)[0]
                estimates.append(b[:, keep]@coef)
        binary = q in (1, 3)
        agg = fmean if binary else median
        estimates.extend(([agg(v.tolist()) for v in synthetic[q]], [agg(y.tolist())]*len(z)))
        values = np.column_stack(estimates)
        if binary:
            values = np.clip(values, 0, 1)
        saved = []
        for line in lines:
            left, right, i, name, *fields = next(stream)
            assert (left, right, int(i), name) == (src, dst, line, key)
            saved.append(list(map(float, fields)))
        diff = abs(np.column_stack((values, truth))-saved).max()
        assert diff < 1e-8, (src,dst,key,diff)
        by_day = defaultdict(list)
        for day, v, target in zip(days, values, truth):
            by_day[day].append(abs(v-target)**(2 if binary else 1))
        scores = np.array([list(map(fmean, zip(*r))) for r in by_day.values()])
        gain = scores[:, [2,4,5]]-scores[:, 3, None]
        print(key, len(scores), "max discrepancy", diff, "MAE/Brier", scores.mean(0),
              "worst omissions", (gain.sum(0)-gain.max(0))/(len(gain)-1))


if __name__ == "__main__":
    days = set()
    archive = {name: parse(Path(sys.argv[i+1]), i, days) for i, name in enumerate(NAMES)}
    with Path(sys.argv[5]).open() as f:
        stream = csv.reader(f, delimiter="\t")
        for src in NAMES[:2]:
            for dst in NAMES:
                if src != dst:
                    check(src, dst, archive[src], archive[dst], stream)
        assert next(stream, None) is None
