"""Chronological S02 naming with raw and training-scaled nearest distances."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support


def spreads(train, x):
    groups = defaultdict(list)
    for i, row in enumerate(train):
        groups[row[2]].append(i)
    scales, pooled = {}, []
    for label, ix in groups.items():
        days = np.array([train[i][0].toordinal() for i in ix])
        distinct = len(set(days))
        if distinct < 2:
            continue
        d = cdist(x[ix], x[ix])
        d[days[:, None] == days] = np.inf
        nearest = d.min(axis=1)
        pooled.extend(nearest)
        if distinct >= 3:
            scales[label] = np.quantile(nearest, .9, method="linear")
    fallback = np.quantile(pooled, .9, method="linear") if pooled else 0
    return {k: scales.get(k) or fallback or 1.0 for k in groups}


def predict(train, cal, test):
    # First index wins ties. Scaling changes refusal only, never the winner.
    train = sorted(train, key=lambda row: row[2])
    x = np.log([r[1] for r in train])
    scale = spreads(train, x)
    cal = [r for r in cal if r[2] in scale]
    m = len(cal)
    assert m >= 10 and max(r[0] for r in train) < min(r[0] for r in cal)
    assert max(r[0] for r in cal) < min(r[0] for r in test)
    distances = cdist(np.log([r[1] for r in cal + test]), x)
    index = distances.argmin(axis=1)
    names = [train[i][2] for i in index]
    raw = distances[np.arange(len(index)), index]
    scores = np.column_stack((raw, raw / [scale[k] for k in names]))
    cutoff = np.sort(scores[:m], axis=0)[(4*m + 4)//5 - 1]
    return zip(names[m:], (scores[m:] <= cutoff).tolist(), strict=True)


def collect(panels, novel):
    events, familiar, ignored = [], [], 0
    for clan, n, train, cal, test, debuts in panels:
        known = {r[2] for r in train}
        groups = defaultdict(list)
        for (day, _, label, _), (name, take) in zip(test, predict(train, cal, test), strict=True):
            if label in known:
                familiar.append((day.year, clan, *take, take[0] and name == label,
                                 take[1] and name == label))
            elif debuts.get(label) == day:
                groups[label].append(take)
            else:
                ignored += 1
        assert groups.keys() == debuts.keys()
        for label, rows in groups.items():
            raw, scaled = map(sum, zip(*rows))
            events.append((debuts[label].year, clan, (clan, n, label) in novel,
                           n, label, len(rows), raw, scaled))
    assert sum(r[2] for r in events) == len(novel)
    assert len(familiar) + sum(r[5] for r in events) + ignored == sum(len(p[4]) for p in panels)
    print("Other test rows excluded", ignored)
    return events, familiar


def false_rates(events):
    # Compare exact event-weighted fractions, including in strict sign checks.
    return tuple(sum(Fraction(r[i], r[5]) for r in events)/len(events) for i in (6, 7))


def fmt(v):
    return f"{float(v):.6f}"


def report(events, familiar):
    print("Raw then scaled. False rates weight debuts equally. Familiar scores weight rows equally.")
    print("group events debut_rows false_R false_S familiar_rows accept_R accept_S correct_R correct_S")

    def line(key, e, f):
        rates = list(map(fmt, false_rates(e))) if e else ["-", "-"]
        counts = [sum(r[i] for r in f) for i in range(2, 6)]
        print(key, len(e), sum(r[5] for r in e), *rates, len(f), *counts)

    line("all", events, familiar)
    for i in (0, 1):
        for k in sorted({r[i] for r in events + familiar}):
            line(k, [r for r in events if r[i] == k], [r for r in familiar if r[i] == k])
    print("new_location events debut_rows false_R false_S")
    for flag in (False, True):
        group = [r for r in events if r[2] == flag]
        print(flag, len(group), sum(r[5] for r in group), *map(fmt, false_rates(group)))

    print("omit_year false_R false_S reduction_R_minus_S coverage_S_minus_R")
    omissions = []
    for year in sorted({r[0] for r in events + familiar}):
        a, b = false_rates([r for r in events if r[0] != year])
        f = [r for r in familiar if r[0] != year]
        gap = Fraction(sum(r[3]-r[2] for r in f), len(f))
        omissions.append((a, b, a-b, gap))
        print(year, *map(fmt, omissions[-1]))
    for fn in (min, max):
        print(fn.__name__, *(fmt(fn(c)) for c in zip(*omissions)))

    raw, scaled = false_rates(events)
    r, s, cr, cs = [Fraction(sum(row[i] for row in familiar), len(familiar)) for i in range(2, 6)]
    print("Familiar coverage and correct rates", *map(fmt, (r, s, cr, cs)))
    print("Relative reduction", fmt((raw-scaled)/raw) if raw else "undefined")
    print("Coverage change", fmt(s-r))
    checks = [raw > 0 and 5*scaled <= 4*raw, 50*(r-s) <= 1, all(x[2] > 0 for x in omissions)]
    print("Pass reduction, coverage, every omission", *checks)
    print("Decision", "pass" if all(checks) else "fail")
    print("First two changed events per direction by year, clan and count")
    print("year clan new_location clicks debut_type rows false_count_R false_count_S")
    for direction in (1, -1):
        for row in sorted(r for r in events if direction*(r[7]-r[6]) > 0)[:2]:
            print(*row)


def main(path):
    panels = list(support.panels(path))
    events = [(p[0], d.year) for p in panels for d in p[5].values()]
    if len(events) < 20 or len({y for _, y in events}) < 5 or len({k for k, _ in events}) < 3:
        raise SystemExit("Insufficient debut support")
    report(*collect(panels, support.new_locations(path)))


if __name__ == "__main__":
    main(sys.argv[1])
