import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean, median
from itertools import permutations
from math import exp, log

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError('Expected the pinned S01 dialogue CSV')
tags = '106a 114b 119b 061b 078a 085a 090b'.split()
records = defaultdict(list)
t, role, gaps = {}, {}, {}
with path.open() as stream:
    for i, row in enumerate(csv.DictReader(stream), 2):
        rec = row['REC']
        if rec[2:6] in tags:
            records[rec].append(i)
            t[i] = Decimal(row['TsTo'])
            role[i] = int(row['Whale'])
            gaps[i] = [Decimal(row[f'ICI{k}']) for k in range(1, int(row['nClicks']))]
for seq in records.values():
    seq.sort(key=t.get)


def probability(options, delays, centers, width):
    weights = {}
    for p in options:
        weights[p] = sum(-.5*(log(x / centers[r])/width)**2 - log(x)
                         for x, r in zip(delays[p], p))
    peak = max(weights.values())
    w = {p: exp(x-peak) for p, x in weights.items()}
    return w.get((0, 1, 2), 0)/sum(w.values())


events = []
counts = Counter()
for rec, seq in sorted(records.items()):
    freq = Counter(t[i] for i in seq)
    history = defaultdict(list)
    periods = {}
    free = 0
    for j, i in enumerate(seq):
        h = history[role[i]]
        if h and t[i]-t[h[-1]] <= 30 and freq[t[i]] == freq[t[h[-1]]] == 1:
            periods[i] = [t[i]-t[h[-1]]] + periods.get(h[-1], [])[:4]
        h.append(i)
        if j < 5:
            continue
        abc, returns = seq[j-5:j-2], seq[j-2:j+1]
        roles = [role[k] for k in abc]
        if (len(set(roles)) < 3 or set(roles) != {role[k] for k in returns}
                or t[abc[2]]-t[abc[0]] > 10 or t[i]-t[abc[2]] > 10
                or any(k not in periods for k in abc) or any(freq[t[k]] > 1 for k in returns)):
            counts['other'] += 1
            continue
        actual = tuple(roles.index(role[k]) for k in returns)
        last = [periods[k][0] for k in abc]
        centers = [median(periods[k]) for k in abc]
        delays = {p: [t[k]-t[abc[r]] for k, r in zip(returns, p)] for p in permutations(range(3))}
        signs = {p: {(x > last[r])-(x < last[r]) for r, x in zip(p, v)} for p, v in delays.items()}
        if signs[actual] not in ({1}, {-1}):
            counts['mixed'] += 1
            continue
        options = [p for p in delays if signs[p] == signs[actual]]
        abc_order = (0, 1, 2)
        values = [int(actual == abc_order), int(abc_order in options)/len(options)]
        values += [probability(options, delays, centers, s) for s in (.35, .15, .70)]
        values.append(probability(options, delays, [median(centers)]*3, .35))
        keep = j-5 >= free
        if keep:
            free = j+1
        events.append((rec, keep, values))
        print('case', rec, abc[0], actual, *values, keep)

print('excluded six-start windows', counts)
for name in ['all', 'disjoint'] + sorted(set(r for r, _, _ in events)):
    subset = [v for r, keep, v in events if name == 'all' or (keep if name == 'disjoint' else r != name)]
    print(name, len(subset), *map(sum, zip(*subset)))
