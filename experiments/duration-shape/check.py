"""Rebuild contests from the catalogue using Decimal logs and explicit weights."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

src = Path(sys.argv[1])
assert hashlib.sha256(src.read_bytes()).hexdigest() == '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
copies, pool = Counter(), {}
with src.open(encoding='utf-8-sig') as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        if int(r['Date'][-4:]) > 2010:
            continue
        d = '-'.join(reversed(r['Date'].split('/')))
        gaps = tuple(Decimal(r['ICI'+str(k)]) for k in range(1, int(r['nClicks'])))
        copies[d, gaps] += 1
        w, t = r['IDN'], r['CodaType']
        if (t in ('5R1','6i','7i','8i','9i') and len(w) == 4 and w.isdigit()
                and 0 < int(w) < 9999 and len(r['Unit']) == 1 and min(gaps) > 0):
            pool[i] = w, d, t, gaps, r['Unit']


def vector(x):
    logs = [v.ln() for v in x]
    return logs, [sum(x).ln()], [a-mean(logs) for a in logs]


pairs = ['5560-5563', '5979-5987', '6035-6058']
groups = defaultdict(dict)
for i, (w, d, t, g, unit) in pool.items():
    if copies[d, g] != 1:
        continue
    if t == '5R1':
        for pair in pairs:
            if w in pair.split('-'):
                groups[pair][i] = w, d, vector(g), unit
    else:
        groups[t][i] = w, d, vector(g[:4])+vector(g[-4:]), unit

actual = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith('case '):
        _, tag, row, day, name, *pred = line.split()
        actual[tag, int(row)] = (day, name, pred)
rebuilt = {}
by_group = defaultdict(list)
for key, block in groups.items():
    dates = defaultdict(set)
    for w, d, _, _ in block.values():
        dates[w].add(d)
    names = sorted(w for w in dates if len(dates[w]) >= 2)
    common = set.intersection(*(dates[w] for w in names))
    for mode in (['day','paired','shared','year','past'] if key in pairs else ['day','unit']):
        scores = defaultdict(list)
        for i, (w, d, x, unit) in block.items():
            if w not in names or (mode == 'paired' and d not in common):
                continue
            refs = defaultdict(lambda: defaultdict(list))
            for u, day, features, group in block.values():
                if day == d or u not in names or (mode == 'unit' and group != unit):
                    continue
                if mode in ('paired','shared') and day not in common:
                    continue
                if (mode == 'year' and day[:4] == d[:4]) or (mode == 'past' and day >= d):
                    continue
                refs[u][day].append(features)
            if len(refs) < 2:
                continue
            predictions = []
            for j, z in enumerate(x):
                def loss(u):
                    total = Decimal(0)
                    for k, a in enumerate(z):
                        ref = mean(mean(y[j][k] for y in samples) for samples in refs[u].values())
                        total += (a-ref)**2
                    return total.sqrt()
                errors = {u: loss(u) for u in refs}
                best = min(errors.values())
                predictions.append(','.join(sorted(u for u in refs if errors[u]-best <= Decimal('1e-10'))))
            rebuilt[mode+'-'+key, i] = d, w, predictions
            scores[w, d].append([int(w in p.split(','))/len(p.split(',')) for p in predictions])
        ids = {w for w, _ in scores}
        if len(ids) < 2:
            continue
        weighted = []
        for (w, d), values in scores.items():
            weight = len(ids)*sum(u == w for u, _ in scores)
            weighted.append([mean(col)/weight for col in zip(*values)])
        by_group[mode, '5R1' if key in pairs else 'long'].append(list(map(sum, zip(*weighted))))
assert rebuilt == actual
print('verified', len(actual), 'rows including repeated comparisons')
for key, values in by_group.items():
    print(key, *(round(mean(v), 6) for v in zip(*values)))

# Compare reference restrictions on identical calls, retaining #1275 weights.
for mode in ('past', 'paired', 'shared'):
    rows = [(tag.split('-', 1)[1], i, day, name) for (tag, i), (day, name, _) in rebuilt.items()
            if tag.startswith(mode+'-')]
    for source in ('day', mode):
        by_id = defaultdict(lambda: defaultdict(list))
        for pair, i, day, name in rows:
            guess = rebuilt[source+'-'+pair, i][2][1].split(',')
            by_id[name][day].append(int(name in guess)/len(guess))
        result = mean(mean(map(mean, daily.values())) for daily in by_id.values())
        print(mode, len(rows), source, round(result, 6))
