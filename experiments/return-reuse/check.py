"""Separate arithmetic check from the two pinned public rosters after audit.py."""
import csv
import sys
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parents[2]


def table(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def us(s):
    return round(Decimal(s or '0') * 1000000)


def form(i):
    return data[i]['guy_coda_type'].strip(), int(data[i]['nClicks'])


def stream(i):
    row = data[i]
    epoch = int(us(row['TsTo']) >= 15000000000) + int(us(row['TsTo']) >= 24000000000)
    return row['Tag'], row['REC'], row['Bout'], epoch if row['Tag'] == 'sw061b' else 0


def earlier(i, v):
    if i in bad or stream(i) != stream(v):
        return False
    s = us(data[i]['TsTo'])
    name, n = form(i)
    gaps = [us(data[i][f'ICI{k}']) for k in range(1, min(n, 41))]
    lo, hi = limits[data[i]['Tag'][-4:]]
    return (name and 'noise' not in name.lower() and 2 <= n <= 41
            and min(gaps) >= 15000 and max(gaps) <= 600000
            and lo <= s and s + sum(gaps) <= hi and s + sum(gaps) < us(data[v]['TsTo']))


def differences(q, u, w, v, x):
    freq = Counter(form(i) for i in data if earlier(i, v))
    # Integer masses with common denominator 6N. U gets 2N and Q gets N.
    n = freq.total()
    mass = Counter({k: 3*m for k, m in freq.items()})
    mass.update({form(u): 2*n})
    mass.update({form(q): n})
    norm = F(sum(m*m for m in mass.values()), (6*n)**2)
    a, b, y = [F(mass[form(i)], 6*n) for i in (w, v, x)]
    hit, last = int(form(w) == form(x)), int(form(v) == form(x))
    # Expand ||H||² - ||.9H + .1W||² and the target cross term.
    return ((19*norm - 18*a - 1 + 20*(hit-y))/100,
            (9*(b-a) - F(1, 2) + 10*(hit-last))/100)


data = dict(enumerate(table(sys.argv[1]), 2))
bad = set()
for p in table(root/'tools/coda-pairs.csv'):
    if p['table'] == 'S19A':
        pair = int(p['line']), int(p['other_line'])
        if all(data[i]['Focal'] == '1.0' for i in pair):
            bad.update(pair)
limits = {r['tag'][-4:]: (us(r['on_whale_s']), us(r['off_whale_s']))
          for r in table(root/'experiments/behaviour-labels/deployments.csv')}
first = {int(f[5]): f[1:5] for f in map(str.split, Path(sys.argv[2]).read_text().splitlines())
         if f and f[0] == 'case' and f[-1] in ('keep', 'third', 'copy')}
second = {}
for row in Path(sys.argv[3]).read_text().splitlines()[1:]:
    if row.startswith('first exclusions'):
        break
    fields = row.split()
    if fields[7] == 'scored':
        x = int(fields[5])
        assert x not in second and first.get(x, fields[1:5]) == fields[1:5]
        second[x] = differences(*map(int, fields[1:6]))


def day(i):
    return data[i]['Tag']


def result(ids):
    dates = set(map(day, ids))
    return [mean(mean(second[i][k] for i in ids if day(i) == d) for d in dates)
            for k in (0, 1)]


same = first.keys() & second.keys()
within = {i for i in second if day(i) in set(map(day, same))}
print('first second same distinct', len(first), len(second), len(same), len(first.keys() | second.keys()))
for keys in (same, within, second.keys(), second.keys()-same, same-{3161}):
    print(len(keys), *(f'{float(v):+.6f}' for v in result(keys)))
print('pivotal', sorted(i for i in same if result(same-{i})[0] <= 0))
print('outside first dates', sorted(i for i in second if day(i) not in set(map(day, first))))
