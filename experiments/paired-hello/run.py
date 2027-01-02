import hashlib
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict, Counter
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from pathlib import Path

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != 'b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625':
    raise ValueError('Expected S05 supplement 1')
records = defaultdict(list)
gaps, t = {}, {}
with zipfile.ZipFile(path) as book:
    strings = [''.join(x.itertext()) for x in ET.fromstring(book.read('xl/sharedStrings.xml'))]
    sheet = ET.fromstring(book.read('xl/worksheets/sheet1.xml'))
    for row in sheet.findall('.//{*}row'):
        i = int(row.get('r'))
        if i < 3:
            continue
        cells = {}
        for cell in row.findall('{*}c'):
            value = cell.findtext('{*}v')
            if value is not None:
                cells[cell.get('r').rstrip('0123456789')] = strings[int(value)] if cell.get('t') == 's' else value
        records[cells['A']].append(i)
        t[i] = Decimal(cells['D'])
        columns = 'E F G H I J K L M N O P Q R S T U V W X Y Z AA AB AC AD AE AF AG AH AI AJ AK AL AM AN AO AP AQ'.split()
        gaps[i] = [x for col in columns if (x := Decimal(cells.get(col, '0'))) > 0]


def split(seq):
    runs = []
    for i in sorted(seq, key=t.get):
        if not runs or t[i]-t[runs[-1][-1]] > 60:
            runs.append([])
        runs[-1].append(i)
    return runs


def match(a, b):
    return len(gaps[a]) == len(gaps[b]) and all(
        100*max(x, y) <= 115*min(x, y) for x, y in zip(gaps[a], gaps[b]))


def pair(p, q):
    return match(p[0], q[0]) and match(p[1], q[1])


runs = []
for rec, seq in records.items():
    parts = split(seq)[1:]
    print('record', rec, len(seq), 'internal runs', len(parts))
    for group in parts:
        if len(group) >= 6:
            runs.append((rec, group))
            print('start', rec, group[:2], len(group), [len(gaps[i])+1 for i in group[:2]])

results = []
for (r, x), (s, y) in combinations(runs, 2):
    count = all(len(gaps[a]) == len(gaps[b]) for a, b in zip(x[:2], y[:2]))
    hit = pair(x, y)
    reverse = pair(x, y[1::-1])
    inner = sum(pair((a, b), (c, d)) for a, b in zip(x[2:], x[3:])
                for c, d in zip(y[2:], y[3:]))
    expected = Fraction(inner, (len(x)-3)*(len(y)-3))
    values = (hit, count, reverse, pair(x[2:], y[2:]), float(expected))
    print('compare', x[0], y[0], *values)
    results.append(({r, s}, values))
for omit in [None]+sorted({r for r, _ in runs}):
    rows = [v for labels, v in results if omit not in labels]
    print('omit', omit, len(rows), *map(sum, zip(*rows)))


def types(rows):
    return Counter((len(gaps[a]), len(gaps[b])) for a, b in zip(rows[2:], rows[3:]))


count_expected = 0
distances = []
for (_, x), (_, y) in combinations(runs, 2):
    cx, cy = types(x), types(y)
    count_expected += sum(v*cy[k] for k, v in cx.items())/((len(x)-3)*(len(y)-3))
    if all(len(gaps[a]) == len(gaps[b]) for a, b in zip(x[:2], y[:2])):
        distances.append((max(max(u, v)/min(u, v) for a, b in zip(x[:2], y[:2])
                              for u, v in zip(gaps[a], gaps[b])), x[0], y[0]))
print('count expected', count_expected, 'closest', min(distances))
