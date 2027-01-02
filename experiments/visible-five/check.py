"""T-3883. Compare switches within sections. Only standard library required."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path

FLAGS = dict(sw106a=30655, sw114b=23390, sw119a=33470, sw061b=26830,
             sw078a=35600, sw085a=34260, sw090b=32485)
raw = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(raw).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
    raise ValueError("Expected S19A retag.csv")
names = defaultdict(set)
if '--restore' in sys.argv:
    source = Path(sys.argv[sys.argv.index('--restore') + 1]).read_bytes()
    if hashlib.sha256(source).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
        raise ValueError("Expected S01 dialogues.csv")
    for r in csv.DictReader(source.decode('utf-8-sig').splitlines()):
        if r['REC'].startswith('sw061b'):
            names[Decimal(r['TsTo'])].add(r['REC'])

sections = defaultdict(list)
stats = Counter()
for line, row in enumerate(csv.DictReader(raw.decode().splitlines()), 2):
    if row['Tag'] not in FLAGS or row['Focal'] not in ('0.0', '1.0'):
        stats['outside'] += 1
        continue
    n = int(float(row['nClicks']))
    times = [float(row['TsTo'])]
    for k in range(1, min(n, 41)):
        gap = float(row[f'ICI{k}'] or 0)
        if not gap > 0:
            break
        times.append(times[-1] + gap)
    stats['B' if row['Focal'] == '1.0' else 'A'] += 1
    if '--restore' in sys.argv and row['REC'] == 'sw061b00':
        row['REC'], = names[Decimal(row['TsTo'])]
        stats['restored'] += 1
    sections[row['Tag'], row['REC']].append((times[0], line, row['Focal'], times, n))

groups = defaultdict(list)
for (tag, rec), calls in sections.items():
    previous = None
    others = []
    for t, line, role, marks, n in sorted(calls):
        if role == '0.0':
            others.append((line, marks))
            continue
        p, previous = previous, (line, marks)
        if t >= FLAGS[tag] - 30:
            stats['late'] += 1
            continue
        prior = [x for x in p[1] if x < t] if p else []
        if not prior or t - prior[-1] > 30:
            stats['no recent P'] += 1
            continue
        if len(prior) == 5:
            stats['P five'] += 1
            continue
        choices = [(x, i, k) for i, xs in others
                   for k, x in enumerate(xs, 1) if prior[-1] < x < t]
        if not choices:
            stats['no A'] += 1
            continue
        _, a, k = max(choices)
        if k < 3:
            stats['short'] += 1
            continue
        stats['used'] += 1
        groups[tag, rec, len(prior)].append((t, k == 5, n == 5))
        if '--cases' in sys.argv:
            print(tag, rec, 'P A Q lines', p[0], a, line, 'counts', len(prior), k, n)

print(stats, 'sections', len(sections), 'groups', len(groups))
print('tag, five hits/total, other hits/total, wins losses ties, nearby W L T')
def report(label, tags):
    totals, pairs, close = Counter(), Counter(), Counter()
    matched = 0
    for (tag, rec, prior), rows in groups.items():
        if tag not in tags:
            continue
        yes = [(t, q) for t, a, q in rows if a]
        no = [(t, q) for t, a, q in rows if not a]
        totals.update((a, q) for t, a, q in rows)
        if yes and no:
            matched += len(rows)
        for (s, y), (t, z) in product(yes, no):
            pairs[y-z] += 1
            if abs(s-t) <= 60:
                close[y-z] += 1
    print(label, *(f'{totals[a,True]}/{totals[a,True]+totals[a,False]}' for a in (True, False)),
          *(c[i] for c in (pairs, close) for i in (1,-1,0)), 'matched', matched)

for tag in FLAGS:
    report(tag, [tag])
report('all', FLAGS)
for tag in FLAGS:
    report('omit '+tag, FLAGS.keys() - {tag})
