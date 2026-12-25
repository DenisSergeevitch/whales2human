"""Independent S01 checks and the post-score challenges at the end of plan.md."""
import csv
import hashlib
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from random import Random
from statistics import fmean, median

root = Path(sys.argv[1])


def load(name, digest):
    path = root/name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as file:
        yield from csv.DictReader(file)


def average(rows):
    return tuple(map(fmean, zip(*rows)))


def report(label, days):
    if days:
        print(label, sum(map(len, days.values())), len(days),
              *(round(x, 6) for x in average(map(average, days.values()))))


tracks = defaultdict(list)
for i, r in enumerate(load('dialogues.csv',
        '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'), 2):
    if r['REC'][2:6] in '106a 114b 119b 061b 078a 085a 090a'.split():
        t = Decimal(r['TsTo'])*1000
        stop = t+sum(Decimal(r[f'ICI{k}'])*1000 for k in range(1, int(r['nClicks'])))
        tracks[r['REC'], r['Whale']].append((t, stop, i))

paths, all_times = [], defaultdict(list)
for (rec, role), rows in tracks.items():
    day = rec[2:5]
    path = []
    rows.sort()
    for (s, end, i), (t, _, j) in pairwise(rows):
        if (1500 <= t-s <= 8000 and end < t and
                sum(z == t for z, _, _ in rows) == 1 and
                all(e < s for z, e, k in rows if z <= s and k != i)):
            path.append((i, j, t-s))
            all_times[day].append(t-s)
        else:
            paths.append((day, path))
            path = []
    paths.append((day, path))

out, cases = defaultdict(lambda: defaultdict(list)), set()
for d, path in paths:
    if len(path) < 3:
        continue
    c = median(median(seq) for date, seq in all_times.items() if date != d)
    for k, ((i, j, x), (_, h, y)) in enumerate(pairwise(path)):
        if abs(x-c) < c/5:
            continue
        cases.add((i, j, h))
        for change in (False, True):
            if change and (not k or abs(path[k-1][2]-c) >= abs(x-c)):
                continue
            candidates = [p for l, (_, _, p) in enumerate(path)
                          if l != k and not (change and l == k-1)]
            rates = (int(abs(y-c) < abs(x-c)), fmean(abs(z-c) < abs(x-c) for z in candidates),
                     abs(y-x), abs(y-c), abs(y-(x+c)/2))
            out['outward' if change else 'primary'][d].append(rates)
            if change:
                out['accelerating' if x < c else 'slowing'][d].append(rates)
for label, dates in out.items():
    report(label, dates)

families = {'F': '5703 5727 5722 5560 5561 5130 5563'.split(),
            'J': '5978 5987 5979 5981'.split(), 'U': '6035 6058 5151 5562'.split(),
            'A': '5586 5720 5712'.split()}
by_gaps, cells = defaultdict(list), defaultdict(list)
for r in load('DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'):
    d = datetime.strptime(r['Date'].replace('-', '/'), '%d/%m/%Y').date()
    if 2005 <= d.year <= 2010 and r['CodaType'] in ('5R1', '1+1+3') and r['nClicks'] == '5':
        gaps = tuple(Decimal(r[f'ICI{i}']) for i in range(1, 5))
        if min(gaps) > 0:
            by_gaps[d, gaps].append((r['Unit'], r['IDN'].strip(), r['CodaType'], r['Clan']))
for (d, gaps), records in by_gaps.items():
    if len(records) == 1:
        u, w, typ, clan = records[0]
        if w in families.get(u, []):
            assert clan == 'EC1'
            cells[d, u, w, typ].append(float(sum(gaps)*250))
actual = {k: median(v) for k, v in cells.items()}
blocks = defaultdict(list)
for d, u, w, typ in sorted(actual):
    blocks[d, u, typ].append((d, u, w, typ))

outputs = defaultdict(lambda: defaultdict(list))
used = set()
for (d, u, w, typ), target in actual.items():
    donors = defaultdict(lambda: defaultdict(dict))
    for (dt, unit, whale, form), value in actual.items():
        if d != dt and typ == form:
            donors[unit][whale][dt] = value
    own = donors[u].pop(w, {})
    peers = donors.pop(u)
    if not peers:
        continue

    def level(group):
        return median(median(values.values()) for values in group.values())

    def single(group):
        return fmean(fmean(abs(x-target) for x in values.values()) for values in group.values())

    if donors:
        outputs['unit'][d].append((abs(target-median(map(level, donors.values()))), abs(target-level(peers))))
        outputs['single unit'][d].append((fmean(map(single, donors.values())), single(peers)))
    if not own:
        continue
    used.add((d, u, w, typ))
    outputs['personal'][d].append((abs(target-level(peers)), abs(target-median(own.values()))))
    outputs['single personal'][d].append((single(peers), single({w: own})))
    for mode in ['matched', 'earlier', 'years', 'no F', 'no J', 'no U']:
        if mode == 'no '+u:
            continue
        pairs = [(abs(values[t]-target), abs(value-target))
                 for t, value in own.items() for values in peers.values() if t in values
                 and (mode != 'earlier' or t < d) and (mode != 'years' or t.year != d.year)]
        if pairs:
            outputs[mode][d].append(average(pairs))

for label, dates in outputs.items():
    report(label, dates)
with open(sys.argv[2]) as f:
    assert cases == {tuple(map(int, line.split()[3:6])) for line in f if line.startswith('next sw')
                     and line.split()[1][2:6] in '106a 114b 119b 061b 078a 085a 090a'.split()}
print('exact S01 forecast keys', len(cases))
rng, gains = Random(1267), []
for _ in range(999):
    perm = {}
    for keys in blocks.values():
        values = [actual[k] for k in keys]
        rng.shuffle(values)
        perm.update(zip(keys, values))
    results = defaultdict(list)
    for d, u, w, typ in sorted(used):
        refs = defaultdict(list)
        for (dt, unit, who, form), value in perm.items():
            if d != dt and unit == u and typ == form:
                refs[who].append(value)
        target = actual[d, u, w, typ]
        own = median(refs.pop(w))
        other = median(map(median, refs.values()))
        results[d].append(abs(target-other)-abs(target-own))
    gains.append(fmean(map(fmean, results.values())))
print('swappable', sum(len(b) for b in blocks.values() if len(b)>1), 'of', len(actual),
      'median gain and range', median(gains), min(gains), max(gains))
