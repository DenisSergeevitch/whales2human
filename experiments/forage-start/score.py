import csv
import hashlib
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path

import numpy as np
import rdata
from scipy.optimize import minimize
from scipy.special import expit

ROOT = Path(sys.argv[1])
ORIGIN = {"182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
SPAN = {"182": (62236, 108052), "186": (83333, 128792)}
FIELDS = "depth_first depth_mean pitch_mean fl_rate RC_prop nBUZZ".split()


def pinned(name, digest):
    path = ROOT / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    return path


def read():
    source = pinned("trains", "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d")
    minutes = pinned("minutes", "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")
    marks = {k: set() for k in ORIGIN}
    counts = Counter()
    with source.open() as stream:
        for row in csv.DictReader(stream):
            tag = row["ind"].removeprefix("sw17_")
            if tag not in marks:
                continue
            start = ORIGIN[tag]*1000 + round(float(row["sfromtot"])*1000)
            length = round(float(row["duration"])*1000)
            label = row["label"]
            assert length >= 0 and label in ("RC", "BUZZ")
            mark = start, start + length, label
            if not length:
                counts["empty"] += 1
            elif mark in marks[tag]:
                counts["duplicate"] += 1
            else:
                counts[label] += 1
                marks[tag].add(mark)
    print(dict(counts))
    table = rdata.read_rda(minutes)["mtab"]
    tags = {}
    for tag, events in marks.items():
        series = sorted(events)
        assert all(x[1] <= y[0] for x, y in zip(series, series[1:]))
        rows = table[table.Tag_ID == "sw17_" + tag]
        time = rows.Start_UTC.to_numpy(float)
        assert np.all(np.diff(time) == 60)
        clock = np.rint((time - time[0] + time[0] % 86400)*1000).astype(int)
        assert abs(clock[0]/1000 - rows.sfromtot.iloc[0] - ORIGIN[tag]) < .01
        values = rows[FIELDS].to_numpy(float, na_value=np.nan)
        tags[tag] = (series, [s for s, _, label in series if label == "BUZZ"],
                     clock, values)
    return tags


def regular(series, t):
    i = bisect_right(series, (t, float("inf"))) - 1
    if i >= 0 and series[i][1] > t and series[i][2] == "RC":
        return series[i]


def starts(events, left, right):
    return bisect_right(events, right) - bisect_right(events, left)


def cases(tags, day, shift):
    lo, hi = SPAN[day]
    rows = []
    drops = Counter()
    for b, a in [(day+"a", day+"b"), (day+"b", day+"a")]:
        B, target, _, _ = tags[b]
        A, donor, _, _ = tags[a]
        for t in range(((lo+19)//20)*20000, hi*1000, 20000):
            u = t - shift - 25000
            rb = regular(B, t-25000)
            ra = regular(A, u)
            if t-180000 < lo*1000:
                drops["history"] += 1
                continue
            if t+20000 > hi*1000:
                drops["follow"] += 1
                continue
            hist = []
            for k in (b, a):
                _, _, clock, values = tags[k]
                i = bisect_right(clock, t-180000)-1
                j = bisect_right(clock, t)-1
                h = bisect_right(clock, t+19999)-1
                if i < 0:
                    drops["history"] += 1
                    break
                if t+20000 > clock[-1]+60000:
                    drops["follow"] += 1
                    break
                if not np.isfinite(values[i:h+1, 4:]).all():
                    drops["coverage"] += 1
                    break
                pair = values[j-2:j]
                if not np.isfinite(pair).all() or pair[-1, 0] < 20:
                    drops["movement_or_shallow"] += 1
                    break
                hist.append(pair)
            if len(hist) < 2:
                continue
            if rb is None or rb[1] <= t:
                drops["B_search"] += 1
                continue
            if ra is None:
                drops["A_search"] += 1
                continue
            x = []
            for old, last in hist:
                x.extend([*last[1:4], last[1]-old[1]])
            x.extend([abs(x[0]-x[4]), *hist[0][:, 4:].flatten(),
                      np.log((t-rb[0])/1000), np.log(max(1, u-ra[0])/1000),
                      starts(donor, u-120000, u)])
            y = int(starts(target, t, t+20000) > 0)
            cues = [int(starts(donor, u-lag, u-lag+20000) > 0)
                    for lag in (0, 120000)]
            rows.append((b, t//1000, x, y, *cues))
    if not shift:
        print(day, dict(drops), "scored", len(rows))
    return rows


def predict(train, test):
    x = np.array([r[2] for r in train])
    y = np.array([r[3] for r in train])

    def design(rows):
        z = np.array([r[2] for r in rows])
        return np.column_stack((np.ones(len(z)), (z-x.mean(0))/np.maximum(x.std(0), 1e-10)))

    matrix = design(train)

    def loss(beta):
        eta = matrix @ beta
        penalty = beta.copy()
        penalty[0] = 0
        return (np.logaddexp(0, eta).sum()-y@eta + penalty@penalty/2,
                matrix.T@(expit(eta)-y)+penalty)

    fit = minimize(loss, np.zeros(matrix.shape[1]), jac=True, method="BFGS")
    assert fit.success, fit.message
    return design(test) @ fit.x


tags = read()
for shift in (0, -2000, 2000):
    groups = [cases(tags, day, shift) for day in SPAN]
    losses = []
    for test, train in (groups, groups[::-1]):
        eta = predict(train, test)
        y, cue, old = np.array([r[3:] for r in test]).T
        probabilities = expit(eta + np.log(1.5)*np.array([np.zeros(len(y)), cue, old]))
        errors = (probabilities-y)**2
        scores = errors.mean(1)
        losses.append(scores)
        print(shift, test[0][0][:3], len(y), y.sum(), cue.sum(), cue@y, old.sum(), old@y,
              "Brier", *scores.round(8), "gains", *(scores[0]-scores[1:]).round(8))
        if not shift and "--rows" in sys.argv:
            for row, p, e in zip(test, probabilities.T, errors.T):
                print("row", *row[:2], *row[3:], *p.round(8), *e.round(8))
    avg = np.mean(losses, axis=0)
    print("mean", *avg.round(8), "gains", *(avg[0]-avg[1:]).round(8))
