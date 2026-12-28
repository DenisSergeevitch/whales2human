"""Per-rotation and equal-rotation contrasts on one recording."""
from collections import defaultdict
import csv
from fractions import Fraction
from statistics import mean
import sys
import numpy as np
from fit import after, ears

times, xyz, _ = after.load()
names = list(after.SEVERAL)
segments = defaultdict(list)
with open(sys.argv[1]) as stream:
    reader = csv.reader(stream)
    next(reader)
    for fit, track, minute, *row in reader:
        segments[fit, int(track), int(minute)].append(list(map(float, row)))


def excess(pred, arrivals):
    y = pred[:, None] + np.array([0, -2, -1, 1, 2])
    j = np.searchsorted(arrivals, y).clip(1, len(arrivals)-1)
    hits = (np.minimum(abs(arrivals[j]-y), abs(arrivals[j-1]-y)) <= .012).sum(axis=0)
    return Fraction(int(4*hits[0]-sum(hits[1:])), 4*len(pred))


support = sys.argv[2:] == ["--support"]
windows = outside = 0
groups = defaultdict(list)
sparse = defaultdict(int)
for (fit, track, minute), rows in sorted(segments.items()):
    a, b = [i for i, m in enumerate(names) if m not in fit]
    data = np.array(rows)
    pred = data[:, :1] + ears.ways(data[:, 1:], xyz[[a, b]], ears.Water())[:, :2]
    keep = ((pred >= 2) & (pred < 1196)).all(axis=1)
    pred = pred[keep]
    baseline = len(pred)
    if support and len(pred) >= 10:
        idx = [names.index(m) for m in fit]
        fitted = data[keep, :1] + ears.ways(data[keep, 1:], xyz[idx], ears.Water())[:, :3]
        baseline = mean(excess(t, times[i]) for t, i in zip(fitted.T, idx))
        # Count windows once per triple, before swapping selector and judge.
        for m, t in zip(fit, fitted.T):
            local = t[:, None] + after.SEVERAL[m][1] + np.array([0, -2, -1, 1, 2])
            windows += local.size
            outside += int(((local < .012) | (local >= 1200 - .012)).sum())
    for i, j, (u, v) in [(a, b, pred.T), (b, a, pred.T[::-1])]:
        key = fit + '/' + names[i] + names[j]
        group = groups[key]
        if len(u) < 10:
            sparse[key] += 1
            continue
        group.append((baseline, excess(u, times[i]), excess(u+.5, times[i]),
                      excess(v, times[j]), minute))

assert len(groups) == 20
if support:
    print("baseline mean excess on fitted channels")
    print("fitting windows outside, total", outside, windows)
scores = defaultdict(list)
clock = defaultdict(list)
parts = []
dropped = []
print('fit/select-judge eligible sparse kept common baseline fourth shifted gain (pp)')
for key, group in sorted(groups.items()):
    n = len(group)//2
    if not n:
        raise SystemExit('Insufficient segments: '+key)
    chosen = [sorted(range(len(group)), key=lambda r: -group[r][i])[:n] for i in range(3)]
    def avg(idx):
        return 100 * mean(group[r][3] for r in idx)
    base, vote, shift = map(avg, chosen)
    print(key, len(group), sparse[key], n, len(set(chosen[0]) & set(chosen[1])),
          *(f'{float(v):.4f}' for v in (base, vote, shift, vote-base)))
    scores[key[-1]].append((base, vote, shift, vote-base))
    same = (key[-2] in "ABC") == (key[-1] in "ABC")
    clock[same].append(vote-base)
    a, b = chosen[:2]
    contrib, omit = [], []
    for m in range(20):
        x, y = [[r for r in idx if group[r][4] != m] for idx in (a, b)]
        contrib.append(100*sum(group[r][3] for r in b if group[r][4] == m)/Fraction(n)
                       -100*sum(group[r][3] for r in a if group[r][4] == m)/Fraction(n))
        omit.append(avg(y)-avg(x) if x and y else None)
    assert sum(contrib) == vote-base
    parts.append(contrib)
    dropped.append(omit)

print('judge baseline fourth shifted gain (pp)')
for name, rows in sorted(scores.items()) + [('all', sum(scores.values(), []))]:
    print(name, *(f'{float(mean(col)):.5f}' for col in zip(*rows)))
print('minute contribution gain_without_minute (pp)')
for m, (part, omit) in enumerate(zip(zip(*parts), zip(*dropped))):
    print(m, f'{float(mean(part)):.5f}', 'NA' if None in omit else f'{float(mean(omit)):.5f}')
print("post hoc: same recorder, rotations, gain (pp)")
for same, gains in sorted(clock.items()):
    print(same, len(gains), f"{float(mean(gains)):.5f}")
