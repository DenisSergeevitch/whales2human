"""Bounds for any recovered subset of the issued fifth-click forecasts."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from functools import cache
from hashlib import sha256
from heapq import nsmallest
from itertools import accumulate, product
from math import exp, log, fsum
from pathlib import Path
from statistics import mean
import sys

raw = Path(sys.argv[1]).read_bytes()
assert sha256(raw).hexdigest() == '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
tags = '106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 115b 133b 134a'.split()
rows = defaultdict(list)
role, clock, tag, logs = {}, {}, {}, {}
cuts = Counter()
for i, r in enumerate(csv.DictReader(raw.decode().splitlines()), 2):
    day = r['REC'][2:6]
    if day not in tags:
        cuts['other tag'] += 1
        continue
    tag[i], role[i] = day, r['Whale']
    rows[r['REC']].append(i)
    intervals = []
    if i not in (52, 129, 3514):
        for j in range(1, min(5, int(r['nClicks']))):
            v = D(r['ICI'+str(j)])
            if not v.is_finite() or v < D('.015'):
                break
            intervals.append(v)
    clock[i] = list(accumulate([D(r['TsTo'])]+intervals))
    logs[i] = list(map(log, intervals))


@cache
def center(i):
    x, y, z = logs[i][:3]
    def distance(k):
        a, b, c = logs[k][:3]
        return (a-x)**2+(b-y)**2+(c-z)**2, k
    pool = (k for k in logs if tag[k] in tags[:7] and tag[k] != tag[i] and len(logs[k]) == 4)
    nn = nsmallest(24, pool, key=distance)
    assert len(nn) == 24
    v = sorted(logs[k][3] for k in nn)
    return (v[11]+v[12])/2


def residual(i):
    return logs[i][3]-center(i)


cases = defaultdict(list)
for ids in rows.values():
    start = {i: clock[i][0] for i in ids}
    freq = Counter(start.values())
    cuts['first'] += 1
    for b in ids:
        prior = [i for i in ids if (start[i], i) < (start[b], b)]
        if not prior:
            continue
        a = max(prior, key=lambda i: (start[i], i))
        if (freq[start[a]]+freq[start[b]] != 2 or start[b]-start[a] > 5
                or not role[a] or not role[b] or role[a] == role[b]):
            cuts['start'] += 1
            continue
        if len(clock[a]) < 5 or len(clock[b]) < 4:
            cuts['prefix'] += 1
            continue
        if clock[a][4]+D('.05') > clock[b][3]:
            cuts['lead'] += 1
            continue
        if any(abs(x-y) <= D('.002') for x in clock[a] for y in clock[b][:4]):
            cuts['conflict'] += 1
            continue
        hist = {role[k]: k for k in sorted(prior, key=lambda k: (clock[k][-1], k))
                if len(clock[k]) == 5 and clock[k][4] < start[a]}
        if role[a] not in hist or role[b] not in hist:
            cuts['history'] += 1
            continue
        base = center(b) + residual(hist[role[b]])/2
        own, live, stale = [1000*exp(base+u/2) for u in (0, residual(a), residual(hist[role[a]]))]
        sign = '+' if residual(a) >= 0 else '-'
        actual = float(clock[b][4]-clock[b][3])*1000 if len(clock[b]) == 5 else None
        cuts[('missing' if actual is None else 'scored')+sign] += 1
        cases[tag[b]].append((a, b, own, live, stale, actual))


def gain(y, ref, live):
    return abs(y-ref)-abs(y-live)


def best(fixed, optional):
    n, s = len(fixed), fsum(fixed)
    sums = accumulate(sorted(optional, reverse=True), initial=s)
    ans = max(total/(n+k) for k, total in enumerate(sums))
    # Independent root check. Each optional row can contribute or abstain.
    lo, hi = min(fixed+optional), max(fixed+optional)
    for _ in range(70):
        m = (lo+hi)/2
        if fsum(v-m for v in fixed)+fsum(max(0, v-m) for v in optional) > 0:
            lo = m
        else:
            hi = m
    assert abs(ans-lo) < 1e-8
    if len(optional) <= 12:
        brute = max((s+sum(part))/(n+len(part)) for mask in product((False, True), repeat=len(optional))
                    for part in [[v for v, use in zip(optional, mask) if use]])
        assert abs(ans-brute) < 1e-8
    return ans


def results(day, index):
    fixed, highest, lowest = [], [], []
    for row in cases[day]:
        a, b, own, live, stale, actual = row
        ref = row[index]
        if actual is None:
            highest.append(gain(max(15, live), ref, live))
            lowest.append(gain(max(15, ref), ref, live))
        else:
            fixed.append(gain(actual, ref, live))
    return (mean(fixed), mean(fixed+highest), -best([-v for v in fixed], [-v for v in lowest]),
            best(fixed, highest))


def fmt(numbers):
    return ' '.join(f'{v:.5f}' for v in numbers)


print(cuts)
assert [cuts[k] for k in ('scored+', 'scored-', 'missing+', 'missing-')] == [383,552,30,80]
for days, target in [(tags[:7], -2.3056), (tags[7:], -1.6778)]:
    obs = mean(results(d, 2)[0] for d in days)
    assert abs(obs-target) < .0001

for index in (2, 4):
    print('own' if index == 2 else 'stale', 'issued missing observed all-best lower upper')
    for days in (tags[:7], tags[7:]):
        table = []
        for d in days:
            table.append(results(d, index))
            print(d, len(cases[d]), sum(r[-1] is None for r in cases[d]), fmt(table[-1]))
        print('panel', fmt(map(mean, zip(*table))))
        upper = [r[-1] for r in table]
        drops = [mean(upper[:i]+upper[i+1:]) for i in range(len(days))]
        print('omission upper range', fmt([min(drops), max(drops)]))

if '--rows' in sys.argv:
    for d in tags:
        for a, b, own, live, stale, y in cases[d]:
            if y is None:
                print('max gain vs own/stale', d, a, b,
                      fmt(gain(max(15, live), v, live) for v in (own, stale)))
            else:
                print('absolute errors own/live/stale', d, a, b,
                      fmt(abs(y-v) for v in (own, live, stale)))
