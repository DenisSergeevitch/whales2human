"""Rebuild decisions from Decimal gaps and explicit sample weights."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from math import sqrt
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
rows, copies = {}, Counter()
with path.open(encoding='utf-8-sig') as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        if int(r['Date'][-4:]) > 2010 or r['nClicks'] != '7':
            continue
        x = tuple(Decimal(r[f'ICI{j}']) for j in range(1, 7))
        d, w = r['Date'], r['IDN']
        copies[d, x] += 1
        if (r['CodaType'] == '7i' and len(w) == 4 and w.isdigit() and 0 < int(w) < 9999
                and len(r['Unit']) == 1 and min(x) > 0 and Decimal(r['Duration']) > 0):
            rows[i] = w, d, x
days, counts = defaultdict(set), Counter()
for w, d, x in rows.values():
    if copies[d, x] == 1:
        days[w].add(d)
        counts[w, d] += 1
names = sorted(w for w in days if len(days[w]) > 1)
calls = {i: (w, d, tuple(v.ln() for v in x)) for i, (w, d, x) in rows.items()
         if w in names and copies[d, x] == 1}
expected = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith('case base '):
        fields = line.split()
        expected[int(fields[2])] = list(map(float, fields[5:-1]))
assert sorted(expected) == sorted(calls)


def transform(x):
    yield from (x[:4], x, x[2:], x[:2], x[-2:], (mean(x[2:]),), (x[1]-x[0],), (x[5]-x[4],))
    for z in (x[:4], x[2:]):
        yield [v-mean(z) for v in z]
    for v in x:
        yield [v]
    for j in range(4):
        yield [v for k, v in enumerate(x[2:]) if k != j]
    yield x[2:4]
    yield sorted(x[:4])
    yield sorted(x[2:])


def credit(i, features):
    w, d, _ = calls[i]
    scores = {}
    for name in names:
        templates = []
        for day in sorted(days[name]-{d}):
            samples = [features[j] for j, (a, b, _) in calls.items() if (a, b) == (name, day)]
            templates.append(list(map(mean, zip(*samples))))
        ref = map(mean, zip(*templates))
        scores[name] = sqrt(sum((a-b)**2 for a, b in zip(features[i], ref)))
    top = [a for a in names if scores[a]-min(scores.values()) <= 1e-10]
    return Fraction(int(w in top), len(top))


weights = {i: Fraction(1, len(names)*len(days[w])*counts[w, d]) for i, (w, d, _) in calls.items()}
assert sum(weights.values()) == 1
results = defaultdict(list)
for column in zip(*(transform(row[2]) for row in calls.values())):
    features = dict(zip(calls, column))
    for i in calls:
        results[i].append(credit(i, features))
for i, x in results.items():
    assert [round(float(v), 6) for v in x[:20]] == expected[i], i
    if x[0] != x[2]:
        print('change', i, calls[i][0], 'points', float(100*(x[2]-x[0])*weights[i]))
print('verified', len(calls), 'calls x 20 scores')
for k, tag in enumerate(('opening', 'closing', 'middle', 'sorted-opening', 'sorted-closing')):
    pos = (0, 2, 20, 21, 22)[k]
    correct = sum(v[pos] for v in results.values())
    weighted = sum(v[pos]*weights[i] for i, v in results.items())
    better = sum(v[pos] > v[2] for v in results.values())
    worse = sum(v[pos] < v[2] for v in results.values())
    print(tag, correct, float(weighted), 'vs closing', better, worse)
