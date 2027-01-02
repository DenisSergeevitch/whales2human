"""Rebuild unguarded calls independently, then score paired run boundaries."""
import csv
from collections import defaultdict
from decimal import Decimal as D
from fractions import Fraction as Q
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import re
import sys

data = Path(sys.argv[1])


def read(name, pin):
    content = (data / name).read_bytes()
    if sha256(content).hexdigest() != pin:
        raise ValueError(name)
    return content


# Match exactly the four blocks of literal bytes in this pinned release.
raw = read('rhythms.p', 'cd204bef55e7c296ac7f035babfc71b0e34ee8f81ad286c3e430186bc9f2238b')
if not re.fullmatch(rb'\x80\x04\x95.{8}\]\x94(?:\((?:K.)+e){4}\.', raw, re.S):
    raise ValueError('unknown encoding')
flags = [v[0] for v in re.findall(rb'K(.)', raw[13:], re.S)]
table = read('dialogues.csv', '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
dt = list(csv.reader(table.decode().splitlines()))[1:]
assert len(flags) == len(dt) == 3840
times = [D(r[-1]) for r in dt]
files = defaultdict(list)
for i, r in enumerate(dt):
    files[r[0]].append(i)

other = read('S19A.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
tags = defaultdict(list)
for v in csv.DictReader(other.decode().splitlines()):
    tags[v['Tag']].append((D(v['TsTo']), v['Whale'], v['Bout']))
bout = {}
for i, r in enumerate(dt):
    t = times[i] - (D('7446.3355') if r[0].startswith('sw133a') else 0)
    choices = [(abs(u-t), w != r[-2], b) for u,w,b in tags[r[0][:6]] if abs(u-t) < D('.06')]
    if choices:
        bout[i] = min(choices, key=lambda v:(v[1],v[0]))[2]
for i, r in enumerate(dt):
    if i not in bout:
        src = [j for j in files[r[0]] if j in bout]
        bout[i] = bout[min(src, key=lambda j: abs(times[i]-times[j]))] if src else 'only'

# Score switches at the two ends of every run of a single role, not
# by looking up the next/previous role separately at each long call.
begins, ends, left, right = set(), set(), {}, {}
for ids in files.values():
    ids.sort(key=times.__getitem__)
    left.update(zip(ids[1:], ids))
    right.update(zip(ids, ids[1:]))
    for role, rows in groupby(ids, key=lambda j: dt[j][-2]):
        run = list(rows)
        begins.add(run[0])
        ends.add(run[-1])
two = sorted((D(dt[i][2]),i) for i in right if flags[i] == 2)
index, part = divmod((len(two)-1)*3,4)
threshold = ((4-part) * two[index][0] + part * two[index+1][0]) / 4
span = []
for duration, i in two:
    if duration >= threshold:
        gaps = list(map(D,dt[i][3:int(dt[i][1])+2]))
        span.append((sum(gaps[:2])/sum(gaps), i))
assert len(span) == 563
cut = sorted(span)[281][0]
for level in [True, False]:
    ids = [i for share,i in span if (share>=cut)==level]
    print('high' if level else 'low', len(ids), 'last in run', sum(i in ends for i in ids))

for strict in [False, True]:
    matches = defaultdict(lambda: [[],[]])
    for share,i in span:
        if i not in left:
            continue
        a, b = left[i], right[i]
        if len({bout[a],bout[b],bout[i]}) != 1 or times[a] >= times[i] or times[i] >= times[b]:
            continue
        if strict and (times[i]-times[a] <= D(dt[a][2]) or times[b]-times[i] <= D(dt[i][2])):
            continue
        matches[dt[i][0],dt[i][-2],bout[i]][int(share>=cut)].append(i)
    totals = defaultdict(lambda:[Q(),Q(),Q()])
    for (record,_,_), (low,high) in matches.items():
        for h,l in product(high,low):
            v = totals[record[2:5]]
            amount = Q(1,len(low)+len(high))
            v[0] += amount
            v[1] += amount*((h in ends)-(l in ends))
            v[2] += amount*((h in begins)-(l in begins))
    print('primary' if strict else 'available', 'weight, F, P, F-P')
    for drop in ['none'] + sorted(totals):
        w, f, p = map(sum, zip(*(v for day,v in totals.items() if day != drop)))
        print('omit',drop,*(f'{float(k):+.4f}' for k in (w,100*f/w,100*p/w,100*(f-p)/w)))
