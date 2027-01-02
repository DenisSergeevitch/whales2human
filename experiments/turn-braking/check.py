"""Independent nominal recount from the checked files, using quaternions and QR."""
import csv
import math
import sys
from bisect import bisect_left
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Frozen attachment limits after the 30 s buffer and 120 s guard.
LIMITS = {"14_106a": (9955, 30568), "15_085a": (120, 34123),
          "15_097a": (120, 23030), "15_100b": (120, 33887)}


def quaternion(m, j):
    p, r, h = [float(m[name][j]) / 2 for name in ("pitch", "roll", "head")]
    a, b, c = map(math.cos, (p, r, h))
    d, e, f = map(math.sin, (p, r, h))
    return (a*b*c - d*e*f, a*e*c + d*b*f, a*e*f - d*b*c, a*b*f + d*e*c)


def rebuild(root, tag, bounds):
    with (root / "S01/sperm-whale-dialogues.csv").open() as stream:
        calls = [(Fraction(r["TsTo"]), n, r) for n, r in enumerate(csv.DictReader(stream), 2)
                 if r["REC"].startswith("sw" + tag[3:])]
    marks = []
    for t, n, r in calls:
        marks.append((t, n))
        for j in range(1, min(int(r["nClicks"]), 29)):
            step = Fraction(r["ICI%d" % j])
            if step <= 0:
                break
            t += step
            marks.append((t, n))
    marks.sort()
    m = loadmat(root / "S06" / f"sw{tag}prh10.mat", squeeze_me=True,
                variable_names=["pitch", "roll", "head", "p"])
    last = -math.inf
    records = []
    for t, line, row in sorted(calls):
        if int(row["Whale"]) < 2 or t < last + 5:
            continue
        i = bisect_left(marks, (t - Fraction(1, 10), 0))
        if marks[i] != (t, line) or (i + 1 < len(marks) and marks[i + 1][0] == t):
            continue
        last = t
        pair = []
        for lag in (0, 12):
            x = t - lag
            k = (10 * x.numerator - 1) // x.denominator
            if k < bounds[0] * 10 + 50 or k >= bounds[1] * 10 - 40 or m["p"][k] < 2:
                break
            if any(not np.isfinite(m[key][k-50:k+(1 if key == "p" else 41)]).all()
                   for key in ("pitch", "roll", "head", "p")):
                break

            def rate(a, b):
                u, v = [quaternion(m, k + 10 * j) for j in (a, b)]
                dot = abs(sum(q * w for q, w in zip(u, v)))
                return math.log1p(math.degrees(2 * math.acos(min(1., dot))) / (b - a))

            speeds = [rate(-i, 1-i) for i in range(1, 6)]
            prior = [int(c["Whale"]) for s, _, c in calls if x - 5 <= s < x]
            before = rate(-2, 0)
            pair.append([1, before, sum(speeds) / 5, math.log1p(m["p"][k]),
                         (m["p"][k] - m["p"][k-50]) * .2, prior.count(1),
                         sum(v >= 2 for v in prior), speeds[0] - speeds[1],
                         rate(0, 1) - speeds[0], float(lag == 0), rate(2, 4) - before, line])
        if len(pair) == 2:
            records.extend(pair)
    return np.array(records)


def main(root):
    panels = {tag: rebuild(root, tag, bounds) for tag, bounds in LIMITS.items()}
    avg = []
    for tag, data in panels.items():
        fit = np.concatenate([panel for name, panel in panels.items() if name != tag])
        losses = []
        for extra in ([], [7], [8], [7, 9]):
            cols = list(range(7)) + extra
            q, r = np.linalg.qr(fit[:, cols])
            weights = np.linalg.solve(r, q.T @ fit[:, 10])
            losses.append(np.square(data[:, cols] @ weights - data[:, 10]))
        e = np.array(losses).T.reshape(-1, 2, 4)
        avg.append(e.mean(axis=0))
        delta = e[:, 0, 1] - e[:, 0, 0]
        print(tag, len(e), "misses", sum(delta >= 0), "worst", int(data[2*delta.argmax(), 11]))
    print("mark, sham (base, C, Z, C+mark)")
    mean = np.mean(avg, axis=0)
    print(mean)
    np.testing.assert_allclose(mean, [[.2013822, .2037483, .1958609, .2010761],
                                      [.1818496, .1897680, .1721724, .1915868]], atol=1e-7, rtol=0)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
