import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError('Expected the pinned S01 dialogue CSV')
tags = '106a 114b 119b 061b 078a 085a 090b'.split()
records = defaultdict(list)
t, role = {}, {}
with path.open() as stream:
    for i, row in enumerate(csv.DictReader(stream), 2):
        rec = row['REC']
        if rec[2:6] in tags:
            records[rec].append(i)
            t[i] = Decimal(row['TsTo'])
            role[i] = int(row['Whale'])
for seq in records.values():
    seq.sort(key=t.get)


def sign(ids):
    a, b, c = ids
    delta = (t[c]-t[b]) - (t[b]-t[a])
    return (delta > 0) - (delta < 0)


def joint(pair):
    x, y = map(sign, pair)
    return x if x == y else 0


blocks = defaultdict(list)
flow = Counter()
for rec, seq in records.items():
    multiplicity = Counter(t[i] for i in seq)
    for k, i in enumerate(seq):
        flow['starts'] += 1
        past = [j for j in seq[:k] if t[j] >= t[i]-30]
        if any(multiplicity[t[j]] > 1 for j in past+[i]):
            continue
        by_role = defaultdict(list)
        for j in past:
            by_role[role[j]].append(j)
        own = by_role.pop(role[i], [])
        if len(own) < 2:
            continue
        cue = sign(own[-2:]+[i])
        if not cue:
            continue
        flow['cues'] += 1
        others = sorted(by_role, key=lambda x: t[by_role[x][-1]], reverse=True)[:2]
        before = [by_role[x][-3:] for x in others]
        if sum(map(len, before)) < 6:
            continue
        flow['history'] += 1
        after = [[j for j in seq[k+1:] if role[j] == x and t[j] <= t[i]+30][:3]
                 for x in others]
        if sum(map(len, after)) < 6 or any(multiplicity[t[j]] > 1 for v in after for j in v):
            flow['unscored', cue] += 1
            continue
        row = cue, joint(before), joint(after)
        blocks[rec, role[i]].append(row)
        print('case', rec, i, *row, before, after)
print('flow', flow)


def report(label, subset):
    for col in (1, 2):
        excess = []
        values = []
        for s in (1, -1):
            n = hits = expected = 0
            for rows in subset:
                m = sum(r[0] == s for r in rows)
                n += m
                hits += sum(r[0] == r[col] == s for r in rows)
                expected += m*sum(r[col] == s for r in rows)/len(rows)
            rate = (hits-expected)/n if n else float('nan')
            excess.append(rate)
            values.extend((n, hits, round(expected, 5), round(rate, 5)))
        print(label, 'before' if col == 1 else 'after', *values, round(excess[0]-excess[1], 5))


print('blocks', len(blocks), 'mixed', sum(len(set(r[0] for r in rows)) > 1 for rows in blocks.values()))
report('all', blocks.values())
for tag in tags:
    report(tag, [rows for (rec, _), rows in blocks.items() if rec[2:6] == tag])
    report('drop '+tag, [rows for (rec, _), rows in blocks.items() if rec[2:6] != tag])
for omit in sorted(set(rec for rec, _ in blocks)):
    report('drop '+omit, [rows for (rec, _), rows in blocks.items() if rec != omit])
