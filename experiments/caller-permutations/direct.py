"""T-4410. Independent direct residual sums for any proposed assignment."""
from collections import defaultdict, Counter
from fractions import Fraction as F
from statistics import mean
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sample as s


def fit(rows, names, exclude=None):
    train = defaultdict(list)
    for i, row in enumerate(rows):
        if row.day != exclude:
            train[row.kind, names[i]].append(row)
    means = {}
    xx = xy = F(0)
    for group, values in train.items():
        n = len(values)
        ax = sum(r.x for r in values)
        ay = sum(r.y for r in values)
        if n >= 2:
            means[group] = F(ax, n), F(ay, n)
        x = [r.x*n-ax for r in values]
        y = [r.y*n-ay for r in values]
        xx += F(sum(a*a for a in x), n*n)
        xy += F(sum(a*b for a, b in zip(x, y)), n*n)
    return (xy/xx if xx > 10**12 else F(0)), means


def replay(rows, names):
    scores = {}
    for day in sorted({r.day for r in rows}):
        slope, means = fit(rows, names, day)
        for i, row in enumerate(rows):
            key = row.kind, names[i]
            if row.day != day or key not in means:
                continue
            x, y = means[key]
            forecast = y+slope*(row.x-x)
            scores[i] = (abs(row.y-y)-abs(row.y-forecast))/10**12
    return fit(rows, names)[0], scores


def average(rows, scores, use=None):
    held = defaultdict(list)
    for i, value in scores.items():
        if use is None or i in use:
            held[rows[i].day].append(value)
    return len(held), mean([mean(v) for v in held.values()])


def check(rows, names, typed):
    before = [r.name for r in rows]
    def quotas(labels):
        return Counter((r.day, r.kind if typed else 0, name)
                       for r, name in zip(rows, labels, strict=True))
    assert quotas(before) == quotas(names)
    point, ref = replay(rows, before)
    beta, new = replay(rows, names)
    d, overall = average(rows, new)
    prior = average(rows, ref)[1]
    direct_beta, daily, counts = s.score(rows, names)
    assert beta == direct_beta and overall == mean(daily.values())
    assert len(new) == sum(counts.values()) and len(daily) == d
    both = set(ref) & set(new)
    old_both = average(rows, ref, both)[1]
    new_both = average(rows, new, both)[1]
    largest = Counter(rows[i].day for i in ref)
    removed = min(largest, key=lambda a: (-largest[a], a))
    subset = [r for r in rows if r.day != removed]
    def smaller(labels):
        retained = [v for v, r in zip(labels, rows) if r.day != removed]
        return average(subset, replay(subset, retained)[1])[1]
    print("changed, rows, dates, common", sum(a != b for a, b in zip(before, names)),
          len(new), d, len(both))
    for label, x, y in (("slope", point, beta), ("gain", prior, overall),
                        ("on common rows", old_both, new_both),
                        ("largest date removed", smaller(before), smaller(names))):
        print(label, f"{float(x):+.9f}", f"{float(y):+.9f}")
    return overall
