"""Rebuild nominal issues by sorting projected emission times, then check order."""
import math
import runpy
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

# Share only the pinned file readers and units. No upstream code runs.
inputs = runpy.run_path(str(Path(__file__).with_name('score.py')))['inputs']


def back(t, sensor, path, sign):
    u = t
    for _ in range(3):
        left = max((x for x in path if x[0] <= u), default=path[0])
        right = min((x for x in path if x[0] >= u), default=path[-1])
        ratio = (u-left[0]) / (right[0]-left[0]) if right != left else 0
        pos = [(1-ratio)*a + ratio*b for a, b in zip(left[1:], right[1:])]
        pos[2] *= sign
        distance = math.sqrt(sum((a-b)**2 for a, b in zip(sensor, pos)))
        u = t - distance / (1495 if sign == 1 else 1514)
    return u


def proposals(phones, peaks, tracks):
    by_triple = defaultdict(lambda: defaultdict(list))
    for label, path in tracks.items():
        for sign in (1, -1):
            times = []
            for m, location in phones.items():
                for tick in peaks[m]:
                    u = back(tick * .0001, location, path, sign)
                    if path[0][0] <= u <= path[-1][0]:
                        times.append((u, (tick, m)))
            times.sort()
            for i, (start, first) in enumerate(times):
                stop = i+1
                while stop < len(times) and times[stop][0]-start < .008:
                    stop += 1
                for (_, second), (last, third) in combinations(times[i+1:stop], 2):
                    marks = first, second, third
                    triple = ''.join(sorted({m for _, m in marks}))
                    if len(triple) == 3:
                        by_triple[triple][max(marks)].append((marks, sign*label, start, last))
    return by_triple


def accept(proposed):
    taken, streams = set(), defaultdict(list)
    for trigger in sorted(proposed):
        choices = [c for c in proposed[trigger] if taken.isdisjoint(c[0])]
        if len(choices) == 1:
            marks, label, lo, hi = choices[0]
            streams[label].append((trigger[0], lo, hi))
            taken.update(marks)
        elif choices:
            taken.add(trigger)
    return streams


def compatible(p, q, slack):
    return max(p[1], q[1]) <= min(p[2], q[2]) + slack


def check(day, expected):
    phones, peaks, tracks, end = inputs(day)
    audit = defaultdict(list)
    marks = 0
    for triple, candidates in proposals(phones, peaks, tracks).items():
        streams = accept(candidates)
        marks += sum(len(s) for s in streams.values())
        for a in tracks:
            for b in [-a] + [n for n in tracks if n != a]:
                past = []
                later = iter(streams[b])
                target = next(later, None)
                for i, cue in enumerate(streams[a]):
                    t = cue[0]
                    while target and target[0] < t:
                        past.append(target[0])
                        target = next(later, None)
                    if i < 2 or len(past) < 3 or not 0 <= t < end-20000:
                        continue
                    x, y, z = past[-3:]
                    p, q = streams[a][i-2:i]
                    gaps = z-y, y-x, t-q[0], q[0]-p[0]
                    if min(gaps) < 2500 or max(gaps) > 20000 or z < t-20000:
                        continue
                    lag = [past[-k]-streams[a][i-k][0] for k in (1, 2, 3)] if i >= 3 else [0]
                    veto = min(lag) > 0 and max(lag) <= 15000 and max(lag) <= min(lag)+200
                    twices = [4*z-2*y, 3*z-x, 2*(z+t-q[0]), 2*(z+q[0]-p[0])]
                    predictions = [max(2*t, min(v, 2*t+40000))/2 for v in twices]
                    observed = target[0] if target and t < target[0] <= t+20000 else None
                    hits = [int(observed is not None and v-200 <= observed <= v+200) for v in predictions]
                    key = (str(day), triple, str(a), str(t), str(b))
                    actual = [int(veto), *predictions, observed, *hits]
                    if actual != expected.pop(key):
                        raise ValueError((key, actual))
                    if observed is not None:
                        flags = [compatible(c, target, s) for s in (0, .008) for c in (cue, q)]
                        flags.extend(target[2]+s < t/10000 for s in (0, .006))
                        tag = 'surface' if b < 0 else 'distinct'
                        audit[tag, 'resolved'].append(flags)
                        if hits[2]:
                            audit[tag, 'hits'].append(flags)
    print(day, 'assigned', marks)
    for key, rows in sorted(audit.items()):
        print(day, *key, len(rows), 'overlap now/previous, +8ms now/previous, in flight +0/+6ms',
              *map(sum, zip(*rows)))


with open(sys.argv[1]) as f:
    next(f)
    expected = {}
    for line in f:
        day, shift, m, a, t, b, *fields = line.split()
        if shift == '0':
            key = day, m, a, t, b
            if key in expected:
                raise ValueError(key)
            expected[key] = [float(v) if v != 'None' else None for v in fields]
total = len(expected)
for day in (30, 25):
    check(day, expected)
if expected:
    raise ValueError(f'{len(expected)} unreproduced cases')
print(total, 'nominal decisions match including veto, four predictions, target and hits')
