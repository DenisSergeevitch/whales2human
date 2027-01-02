"""Recount pending A endings in decimal time. Compare with both --rows files."""
import csv
import hashlib
import sys
from bisect import bisect_right
from math import log
from statistics import mean
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

source, parent, audit = map(Path, sys.argv[1:])
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
data = {}
groups = defaultdict(list)
for i, row in enumerate(csv.DictReader(source.read_text(encoding='utf-8').splitlines()), 2):
    if row['Tag'][2:] not in '106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b'.split():
        continue
    if row['Focal'] not in ('1.0', '0.0'):
        continue
    n = int(float(row['nClicks']))
    gaps = [D(row[f'ICI{k}']) for k in range(1, min(n, 41))]
    start = D(row['TsTo'])
    span = sum(gaps) if len(gaps) == n-1 and min(gaps) > 0 else D(row['Duration'])
    group = row['Tag'], row['REC']
    groups[group].append((start, i, start+span, row['Focal'] == '1.0'))
    data[i] = group, n, gaps, start+sum(gaps[:4])

expected = []
margin = None
for line in parent.read_text().splitlines():
    fields = line.split()
    if ' Counter(' in line and line[0].isdigit():
        margin = fields[0]
    if fields[-1] in ('hit', 'miss'):
        expected.append([f'parent{margin}', *fields])
output = [line.split() for line in audit.read_text().splitlines()]
actual = [x for x in output if x[0].startswith('parent') and x[-1] in ('hit', 'miss')]
assert actual == expected and len(actual) == 189+149

stresses = {}
for label, day, b, a, *_ in expected:
    if label != 'parent0':
        continue
    group, _, _, cutoff = data[int(b)]
    _, count, gaps, _ = data[int(a)]
    if not 3 <= count <= 39 or min(gaps) <= 0:
        continue
    earlier = []
    left = D("Infinity")
    for start, i, end, focal in sorted(groups[group]):
        if i == int(b):
            break
        if focal:
            left = end
            earlier.clear()
        elif start > left:
            earlier.append((end, i))
    ranked = sorted((t, j) for t, j in earlier if t < start)
    assert ranked[-1][1] == int(a)
    for lag in ('0.3', '0.4', '0.5'):
        lead = ranked[-1][0] + D(lag) - cutoff
        if lead > 0:
            stresses[lag, b] = lead, str(ranked[-2][1]) if len(ranked) > 1 else '-'
assert stresses == {(x[1], x[2]): (D(x[5]), x[6]) for x in output if x[0] == 'extended'}
print(len(actual), 'parent predictions,', len(stresses), 'extensions checked')

# Reconstruct the local roster from dated marks, with no end or dispute fields.

local = {}
prefixes = {}
for group, calls in groups.items():
    marked = []
    for start, i, _, focal in sorted(calls):
        times = [start]
        for gap in data[i][2]:
            if gap <= 0:
                break
            times.append(times[-1]+gap)
        if focal:
            prefixes[i] = group[0], data[i][2][:4]
        marked.append((i, focal, times))
    prev = None
    for i, focal, times in marked:
        if not focal:
            continue
        p, prev = prev, times
        if not p or len(times) < 5:
            continue
        k = bisect_right(p, times[4])
        wait = times[0]-p[k-1]
        if not 0 < wait <= 30:
            continue
        options = []
        for j, is_b, clicks in marked:
            if not is_b and p[k-1] < clicks[0] < times[0]:
                m = bisect_right(clicks, times[4])
                if clicks[m-1] < times[0]:
                    options.append((clicks[m-1], j, m >= 6))
        if options:
            _, j, cue = max(options)
            features = list(map(log, data[i][2][:4]+[wait])) + [k >= 6, cue]
            local[i] = (group[0][:5], j, features, int(data[i][1] > 5))

for x in actual:
    if x[0] == 'parent0':
        tag, g = prefixes[int(x[2])]
        assert not any(len(h) == 4 and tag != u and tag[:5] == u[:5] and
                       max(abs(a-b) for a, b in zip(g, h)) < D('.002')
                       for u, h in prefixes.values())

observed = {int(x[2]): x for x in output if x[0] == 'local0' and x[-1] in ('hit', 'miss')}
assert local.keys() == observed.keys()
loss = defaultdict(list)
for i, (day, a, features, y) in local.items():
    x = observed[i]
    assert (a, int(features[-1]), y) == tuple(int(x[j]) for j in (3, 4, 6))
    errors = []
    for dim in (6, 7):
        distances = [(sum((features[k]-f[k])**2 for k in range(dim)), j, label)
                     for j, (d, _, f, label) in local.items() if d != day]
        p = sum(r[-1] for r in sorted(distances)[:15])/15
        assert p == float(x[dim+2])
        errors.append((p-y)**2)
    loss[day].append(errors[0]-errors[1])
print(len(local), 'local forecasts checked, gain', mean(map(mean, loss.values())))
