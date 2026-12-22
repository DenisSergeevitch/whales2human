"""Stress-test the 8i exception after observing the main results."""
import sys
from collections import defaultdict
from itertools import combinations
from math import dist, log
from pathlib import Path
from runpy import run_path
from statistics import fmean

original = run_path(str(Path(__file__).resolve().parents[1]/'caller-by-type'/'run.py'))
roster, mean, pick = (original[k] for k in ('roster','mean','pick'))
_, old, _ = original['read'](Path(sys.argv[1]))
target = old['8i', 8]
names = roster(target)
units = {c.name: c.unit for c in target}
assert len(names) == 5


def shape(c, positions):
    x = [log(c.gaps[j]) for j in positions]
    return tuple(v-fmean(x) for v in x)


def test(label, positions, source=target, omit=None, nearest=False, unit=False, source_pos=None):
    ids = (names & roster(source)) - {omit}
    bank = defaultdict(lambda: defaultdict(list))
    for c in source:
        if c.name in ids:
            bank[c.name][c.day].append(shape(c, source_pos or positions))
    credit = defaultdict(lambda: defaultdict(list))
    days, hits, n = set(), 0, 0
    for c in target:
        if c.name not in ids:
            continue
        z = shape(c, positions)
        costs = {}
        for w in sorted(ids):
            if unit and units[c.name] != units[w]:
                continue
            train = [v for d, v in bank[w].items() if d != c.day]
            if nearest:
                costs[w] = min(dist(z, x) for v in train for x in v)
            else:
                costs[w] = dist(z, mean(mean(v) for v in train))
        if len(costs) < 2:
            continue
        chosen = pick(costs)
        h = (c.name in chosen)/len(chosen)
        credit[c.name][c.day].append((h, 1/len(costs)))
        days.add(c.day)
        hits += h
        n += 1
        print('trial', label, c.line, c.day, c.name, ','.join(chosen))
    values = mean(mean(mean(v) for v in by.values()) for by in credit.values())
    print('score', label, n, len(credit), len(days), hits, *(round(x, 6) for x in values))


for nearest in [False, True]:
    for side, positions in [('start',range(4)), ('end',range(3,7))]:
        test(('near-' if nearest else 'mean-')+side, positions, nearest=nearest)
for omit in [None, *sorted(names)]:
    for side, positions in [('start',range(3)), ('end',range(4,7))]:
        test(f'triple-{side}-{omit}', positions, omit=omit)
for k in range(3,7):
    test('drop'+str(k+1), [j for j in range(3,7) if j != k])
for k in range(6):
    test(f'ratio{k+1}-{k+2}', [k,k+1])

for size in (6,7,9):
    source = old[str(size)+'i', size]
    eligible = roster(source) & names
    print('source', size, sorted(eligible))
    for unit in (False, True):
        test(f'from{size}-{unit}', range(3,7), source, unit=unit, source_pos=range(size-5,size-1))
        test(f'own{size}-{unit}', range(3,7), [c for c in target if c.name in eligible], unit=unit)

for side, positions in [('start',range(4)), ('end',range(3,7))]:
    profiles = defaultdict(lambda: defaultdict(list))
    for c in target:
        if c.name in names:
            profiles[c.name][c.day].append(shape(c, positions))
    for a,b in combinations(sorted(names),2):
        if units[a] != units[b]:
            continue
        dates = sorted(profiles[a].keys() & profiles[b].keys())
        print('common', side, a, b, dates)
        for d,e in combinations(dates,2):
            def delta(x,y):
                return dist(mean(profiles[a][x]), mean(profiles[b][y]))
            print('distance', side, a,b,d,e,(delta(d,d)+delta(e,e))/2,(delta(d,e)+delta(e,d))/2)
