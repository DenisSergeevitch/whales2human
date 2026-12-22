"""T-885 independent replay. Supply DominicaCodas.csv and Pacific v2, in order."""
import argparse
from collections import Counter, defaultdict
from csv import reader
from datetime import date
from hashlib import sha256
from math import isfinite, log, sqrt
from pathlib import Path
from statistics import fmean, median, pstdev

import numpy as np


def load(path, pacific, mode):
    digest = ("96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf" if pacific else
              "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected data version")
    days = Counter()
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        table = reader(f)
        next(table)
        for line, row in enumerate(table, 2):
            try:
                if int(row[10 if pacific else 2]) < 6:
                    continue
                if pacific:
                    day = date.fromisoformat(row[6].strip())
                    gaps = list(map(float, row[12:17]))
                else:
                    sep = "-" if mode != "legacy" and "-" in row[1] else "/"
                    d, m, y = map(int, row[1].split(sep))
                    day = date(y, m, d)
                    gaps = list(map(float, row[4:9]))
            except ValueError:
                continue
            if not all(isfinite(g) and g > 0 for g in gaps):
                continue
            if mode == "floor" and any(v < 1/100 for v in gaps):
                continue
            a, b, c, d, e = map(log, gaps)
            t = log(sum(gaps[:4]))
            # Column 5 is the additional predictor. Columns 6 to 8
            # give the three controls for absolute neighboring changes.
            inputs = (a, b, c, d, t, -abs(a-d), abs(b-a), abs(c-b), abs(d-c))
            days[day] += 1
            rows.append((line, day, inputs, e))
    return [row for row in rows if days[row[1]] >= 2]


def target(x, e):
    # The difference in magnitudes equals the smaller distance
    # to either signed version of the first difference.
    first, last = x[1]-x[0], e-x[3]
    return -min(abs(first-last), abs(first+last))


def forecasts(train, test):
    x = np.array([v for _, _, v, _ in train])
    z = np.array([v for _, _, v, _ in test])
    y = [target(v, e) for _, _, v, e in train]
    scales = [pstdev(col.tolist()) for col in x.T]
    assert min(scales) > 1e-12
    common = list(range(5))
    extended = common + [6, 7, 8]
    # Fit the intercept in original log units. The penalty for raw
    # slope j is ten times its square times the variance of input j.
    estimates = []
    for ids in (common, common+[5], extended, extended+[5]):
        design = np.column_stack((np.ones(len(x)), x[:, ids]))
        extra = np.diag([0.] + [sqrt(10)*scales[j] for j in ids])
        response = np.concatenate((y, np.zeros(len(extra))))
        beta = np.linalg.lstsq(np.vstack((design, extra)), response, rcond=None)[0]
        estimates.append(beta[0] + z[:, ids] @ beta[1:])
    return zip(*estimates), scales


def audit(label, train, test, detail):
    estimates, scales = forecasts(train, test)
    bank = np.array([x[3:5] for _, _, x, _ in train])
    lines = np.array([i for i, *_ in train])
    by_day = defaultdict(list)
    ties = 0
    for (line, day, x, e), preds in zip(test, estimates, strict=True):
        distance = ((bank[:, 0]-x[3])/scales[3])**2 + ((bank[:, 1]-x[4])/scales[4])**2
        # Sort the full training set for every query. The secondary
        # key is the original CSV line, including at the cutoff.
        order = np.lexsort((lines, distance))
        ties += int(distance[order[24]] == distance[order[25]])
        copies = [target(x, train[j][3]) for j in order[:25]]
        truth = target(x, e)
        errors = [abs(p-truth) for p in preds]
        errors.append(abs(median(copies)-truth))
        errors.extend(fmean(abs(p-v) for v in copies) for p in preds[2:])
        by_day[day].append(errors)
        if detail:
            print("donors", label, line, *lines[order[:25]])
    means = {k: list(map(fmean, zip(*rows))) for k, rows in sorted(by_day.items())}
    print(label, "calls", len(test), "dates", len(means), "ties across cutoff", ties)
    print("losses base, cue, strong, strong+cue, donor, surrogate strong, surrogate strong+cue")
    print(*(f"{fmean(c):.10f}" for c in zip(*means.values())))
    gains = {}
    for day, (a, b, c, d, e, f, g) in means.items():
        gains[day] = (a-b, c-d, e-d, f-g, (c-d)-(f-g))
    names = ("base", "strong", "donor", "surrogate", "real-minus-surrogate")
    print("gain mean, wins, omission minimum and maximum")
    for name, col in zip(names, zip(*gains.values())):
        omitted = [fmean(col[:i]+col[i+1:]) for i in range(len(col))]
        print(name, f"{fmean(col):+.10f}", sum(x > 0 for x in col),
              f"{min(omitted):+.10f}", f"{max(omitted):+.10f}")
    if detail:
        for day in gains:
            other = [v for d, v in gains.items() if day != d]
            print("omit", label, day, *map(fmean, zip(*other)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dominica", type=Path)
    parser.add_argument("pacific", type=Path)
    parser.add_argument("--detail", action="store_true", help="private donor lines and every omission")
    parser.add_argument("mode", nargs="?", default="full", choices=["full","floor","legacy"])
    args = parser.parse_args()
    dom, pac = load(args.dominica, False, args.mode), load(args.pacific, True, args.mode)
    audit("S01", pac, dom, args.detail)
    audit("S02", dom, pac, args.detail)
