"""Rebuild primary H2.2 at every 0.1 ms phase tick. No span-pair sweep."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path


def ticks(s):
    t = D(s)*10000
    assert t == int(t)
    return int(t)


raw = Path(__file__).resolve().parents[1].joinpath('hawaii-codas.csv').read_bytes()
if sha256(raw).hexdigest() != '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0':
    raise ValueError('input')
marks = []
for i,r in enumerate(csv.DictReader(raw.decode().splitlines()), 2):
    if D(r['sharp_db']) < 12 or any(f in r['flags'].split() for f in ['echo','double','endfire']):
        continue
    t = ticks(r['start'])
    if ticks(r['end']) >= t + 10000:
        marks.append((r['encounter'], t, i, D(r['delay_ms'])))
frequency = Counter()
labels = defaultdict(set)
seen_grid = set()
grid = Counter()
for phi in range(10000):
    bins = defaultdict(list)
    for key,t,i,d in marks:
        bins[key,(t+phi)//10000].append((i,d))
    y = [0,0,0]
    for batch in bins.values():
        for (i,x),(j,z) in combinations(batch,2):
            k = 2
            if abs(x-z) >= 1:
                k = 0
            if abs(x-z) <= D('.40'):
                k = 1
            labels[k].add((i,j))
            y[k] += 1
            if phi%100 == 0:
                seen_grid.add((i,j))
    frequency[tuple(y)] += 1
    if phi%100 == 0:
        grid.update(dict(enumerate(y)))
print('unique',*[len(labels[i]) for i in range(3)])
print('grid',*[grid[i] for i in range(3)])
print('missed by grid',sorted(set.union(*labels.values()) - seen_grid))
print('separated close unresolved ticks')
for key,n in sorted(frequency.items()):
    print(*key,n)
valid = [(Q(x,x+y),n) for (x,y,_),n in frequency.items() if x+y]
print('passing ticks',sum(n for r,n in valid if 20*r >= 19))
print('failing ticks',sum(n for r,n in valid if 20*r < 19))
print('empty ticks',10000-sum(n for r,n in valid))
if valid:
    print('minimum, maximum',min(r for r,n in valid),max(r for r,n in valid))
