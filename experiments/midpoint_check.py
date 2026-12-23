"""Independent recount using integer nanoseconds and direct window counts."""
import csv
import hashlib
import statistics
import sys
from collections import defaultdict
from pathlib import Path

p = Path(sys.argv[1])/'S19A/retag.csv'
if hashlib.sha256(p.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
    raise ValueError('retag.csv')


def ns(x):
    return round(float(x)*1e9)


credits, marks = defaultdict(list), defaultdict(list)
with p.open() as f:
    for i, r in enumerate(csv.DictReader(f), 1):
        t = r['Tag'][2:]
        when = [ns(r['TsTo'])]
        for j in range(1, min(41, int(r['nClicks']))):
            dt = ns(r[f'ICI{j}'] or '0')
            if dt <= 0:
                break
            when.append(when[-1] + dt)
        if r['Focal'] == '0.0' and r['Whale'] != '1':
            marks[t].extend(when)
        elif r['Focal'] == '1.0' and len(when) == int(r['nClicks']) >= 5:
            gaps = [y-x for x, y in zip(when, when[1:])]
            credits[t[:3]].append((t, i, when, gaps, r['Whale']))

deltas = []
for date, calls in credits.items():
    group = {1: [], 2: []}
    for t, i, when, gaps, role in calls:
        if role != '1' or t not in '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split():
            continue
        if any(t != u and len(gaps) == len(z) and
               max(map(lambda a, b: abs(a-b), gaps, z)) <= 2000000
               for u, _, _, z, _ in calls):
            continue
        for j, (a, b, c) in enumerate(zip(gaps, gaps[1:], gaps[2:]), 1):
            if min(a, c) < 35000000 or max(a, c) > 300000000 or 5*max(a, c) > 6*min(a, c):
                continue
            for k in (1, 2):
                if abs(20*b - 10*k*(a+c)) > k*(a+c):
                    continue
                bits = [int(any(abs((m-when[j])*20-h*b) <= 40000000 for m in marks[t]))
                        for h in (7, 10, 13)]
                if k == 2 or sum(bits):
                    print('row', i, j+1, k, bits)
                group[k].append(bits[1] - (bits[0]+bits[2])/2)
            break
    if group[1] or group[2]:
        print(date, [(len(v), sum(v)) for v in group.values()])
    if group[1] and group[2]:
        deltas.append(statistics.mean(group[2]) - statistics.mean(group[1]))
print('paired dates', len(deltas), 'mean', statistics.mean(deltas) if deltas else '-')

# Diagnose exact-key failures without changing eligibility.
p = Path(sys.argv[1])/'S01/sperm-whale-dialogues.csv'
if hashlib.sha256(p.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError('S01')
with p.open() as f:
    other = list(csv.DictReader(f))
for t, i, when, gaps, role in credits['061']:
    if i in (486, 870):
        for r in other:
            if r['REC'].startswith('sw'+t) and ns(r['TsTo']) == when[0] and r['Whale'] == role:
                print('post hoc, row', i, r['REC'], 'same length/intervals',
                      len(gaps)+1 == int(r['nClicks']) and
                      all(ns(r[f'ICI{k}']) == a for k, a in enumerate(gaps, 1)))
