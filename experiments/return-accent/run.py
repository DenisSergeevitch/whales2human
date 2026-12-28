import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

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

shape, end = {}, {}
for i, v in gaps.items():
    if len(v) >= 3 and min(v[:3]) > 0:
        length = sum(v[:3])
        shape[i] = [x/length for x in v[:3]]
        end[i] = t[i]+length


def error(i, j):
    return sum(abs(a-b) for a, b in zip(shape[i], shape[j]))


def score(replies, labels, history, observed):
    prior = {}
    counts = Counter()
    for k, (i, label) in enumerate(zip(replies, labels)):
        old = prior.get(label)
        prior[label] = i
        if not k or labels[k-1] == label:
            continue
        counts['switch'] += 1
        if old is None:
            continue
        counts['return'] += 1
        last = replies[k-1]
        if t[i]-t[old] > 60 or max(end[old], end[last]) >= t[i]:
            continue
        latest = history[i]
        errors = [error(i, j) for j in (old, last, latest)]
        if observed:
            print('case', rec, role[i], i, old, last, latest, *map(float, errors))
        counts['n'] += 1
        counts['win'] += errors[0] < errors[1]
        counts['tie'] += errors[0] == errors[1]
        counts['recent'] += errors[1]-errors[0]
        counts['any'] += errors[2]-errors[0]
        counts['old'] += errors[0]
    return counts


days = defaultdict(Counter)
rotated = Counter()
for rec, seq in records.items():
    unique = Counter(t[i] for i in seq)
    contexts = defaultdict(list)
    history = {}
    day = days[rec[2:6]]
    day['rows'] += len(seq)
    for k, (x, i) in enumerate(zip(seq, seq[1:]), 1):
        if (role[x] == role[i] or max(unique[t[x]], unique[t[i]]) > 1
                or t[i]-t[x] > 5 or not gaps[x] or min(gaps[x]) <= 0
                or t[x]+sum(gaps[x]) >= t[i]):
            continue
        day['prompt'] += 1
        if i not in shape:
            continue
        day['eligible'] += 1
        contexts[role[i]].append((i, role[x]))
        history[i] = next((j for j in reversed(seq[:k]) if role[j] == role[i]
                           and j in end and t[i]-t[j] <= 60 and end[j] < t[i]), None)
    for events in contexts.values():
        replies, labels = zip(*events)
        for h in range(len(events)):
            result = score(replies, labels[h:]+labels[:h], history, h == 0)
            rotated.update(result)
            if not h:
                day.update(result)

total = Counter()
for tag, day in days.items():
    total.update(day)
    print(tag, {k: float(v) for k, v in day.items()})
print('total', {k: float(v) for k, v in total.items()})
for omit in [None, *days]:
    keep = [d for tag, d in days.items() if tag != omit and d['n']]
    if keep:
        print('omit', omit, *[float(mean(d[k]/d['n'] for d in keep)) for k in ('recent', 'any')])
print('rotation', rotated['n'], float(rotated['recent']/rotated['n']))
